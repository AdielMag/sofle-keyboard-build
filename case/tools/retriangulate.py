"""Clean up CAD-export STL triangulation without visibly changing the shape.

CAD STL exports fan every flat face from a few corner vertices, which leaves
thousands of long sliver triangles (e.g. 40 mm long, 0.05 mm tall). This tool:

1. Loads the STL (trimesh welds equal vertices); the input must be a clean
   solid (watertight, consistent winding), else it is skipped.
2. Grows flat patches: neighbouring faces that face the same way (--max-angle)
   and stay within --plane-tol of the patch plane. Every other triangle (real
   curves, folds, sub-micron slivers) is its own region.
3. Subdivides every patch-border edge longer than --max-edge into equal
   pieces (points lie exactly on the original edge, shared by both sides).
4. Re-triangulates each patch with a quality constrained Delaunay
   triangulation (Shewchuk's Triangle: min angle, no extra border points);
   new interior points lie on the patch plane.
5. Checks the result as the STL will store it (float32): watertight, no
   non-manifold or flipped edges. A patch that breaks this at some tiny
   feature gives up only the faces at that spot and is re-meshed again.

The surface moves at most about --plane-tol (default 0.01 mm); original
border vertices never move. The output is written only if, welded in float32
as the STL stores it, it is watertight with consistent winding.

--smooth-walls first runs smooth_walls.py (stepped barrel walls -> smooth
curve, moves the wall by ~0.01-0.03 mm).

Usage: python retriangulate.py in.stl out.stl [--max-edge 2.0] [--min-angle 28]
       [--plane-tol 0.01] [--max-angle 5] [--smooth-walls [--wall-step 0.25]]

Check the result with compare_meshes.py (surface deviation, both directions).
Set RETRI_DEBUG=1 to print every problem spot.
"""
import argparse
import os
import sys

import numpy as np
import trimesh
import triangle as tr


def quality(m):
    t = m.triangles
    e = np.stack([np.linalg.norm(t[:, (i + 1) % 3] - t[:, i], axis=1) for i in range(3)], 1)
    L = e.max(1)
    h = 2 * m.area_faces / np.maximum(L, 1e-12)
    r = L / np.maximum(h, 1e-12)
    return dict(faces=len(m.faces), long_slivers=int(((L > 2) & (h < 0.1)).sum()),
                aspect_gt20=int((r > 20).sum()), aspect_gt100=int((r > 100).sum()))


def plane_basis(n):
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n, a)
    u /= np.linalg.norm(u)
    return u, np.cross(n, u)


def area2(t):
    a = t[:, 1] - t[:, 0]
    b = t[:, 2] - t[:, 0]
    return 0.5 * np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])


def hole_seeds(t, S):
    """Points inside every part of the CDT t that lies outside the polygon
    with segments S. Exact: flood fill across non-segment edges; crossing a
    segment flips inside/outside; a hull edge that is no segment is outside.
    Returns (seeds, None) or (None, vertex ids near the contradiction)."""
    T = t['triangles']
    P = t['vertices']
    seg = {tuple(sorted(e)) for e in S.tolist()}
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    owner = np.concatenate([np.arange(len(T))] * 3)
    by_edge = {}
    for e, f in zip(map(tuple, E.tolist()), owner.tolist()):
        by_edge.setdefault(e, []).append(f)
    comp = np.full(len(T), -1)
    nc = 0
    links = []  # triangle pairs across a segment
    hull = {}   # comp -> sides forced by its hull edges
    for s0 in range(len(T)):
        if comp[s0] >= 0:
            continue
        comp[s0] = nc
        stack = [s0]
        while stack:
            f = stack.pop()
            for k in range(3):
                e = tuple(sorted((int(T[f, k]), int(T[f, (k + 1) % 3]))))
                other = [g for g in by_edge[e] if g != f]
                if not other:
                    hull.setdefault(nc, {})[1 if e in seg else 0] = f
                    continue
                g = other[0]
                if e in seg:
                    links.append((f, g))
                elif comp[g] < 0:
                    comp[g] = nc
                    stack.append(g)
        nc += 1
    side = np.full(nc, -1)
    for c, v in hull.items():
        if len(v) > 1:
            return None, np.concatenate([T[f] for f in v.values()])
        side[c] = next(iter(v))
    nb = [[] for _ in range(nc)]
    for f, g in links:
        nb[comp[f]].append(comp[g])
    stack = [c for c in range(nc) if side[c] >= 0]
    while stack:
        c = stack.pop()
        for d in nb[c]:
            if side[d] < 0:
                side[d] = 1 - side[c]
                stack.append(d)
            elif side[d] == side[c]:
                return None, np.concatenate([T[f] for f, g in links if comp[f] == c and comp[g] == d])
    if (side < 0).any():
        return None, np.array([], int)
    tri = P[T]
    area = area2(tri)
    seeds = []
    for c in np.where(side == 0)[0]:
        fs = np.where(comp == c)[0]
        seeds.append(tri[fs[np.argmax(area[fs])]].mean(0))
    return np.array(seeds).reshape(-1, 2), None


def check(T, Pv, P2, S, orig2):
    """Output must keep every input point, cover the same area, and have
    exactly the input segments as its boundary (no T-junctions).
    Returns '' when fine, else the reason."""
    if len(T) == 0:
        return 'no triangles'
    if len(Pv) < len(P2) or not np.array_equal(Pv[:len(P2)], P2):
        return 'input points lost or moved'
    # signed: zero-area caps folded into the patch may project 'backwards'
    o1, o2 = orig2[:, 1] - orig2[:, 0], orig2[:, 2] - orig2[:, 0]
    a_old = abs(0.5 * (o1[:, 0] * o2[:, 1] - o1[:, 1] * o2[:, 0]).sum())
    a_new = area2(Pv[T]).sum()
    if abs(a_new - a_old) > 1e-6 * max(a_old, 1):
        return f'area {a_new:.4f} vs {a_old:.4f}'
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    uq, cnt = np.unique(E, axis=0, return_counts=True)
    if (cnt > 2).any():
        return 'edge used 3+ times'
    b = {tuple(e) for e in uq[cnt == 1]}
    want = {tuple(sorted(e)) for e in S.tolist()}
    if b != want:
        return f'boundary differs: {len(b - want)} extra, {len(want - b)} missing'
    return ''


def orient_like(T, faces, Vt, Vo):
    """Give the new triangles T the winding of the original faces they
    replace (flat region: compare summed area vectors, robust to slivers)."""
    def avec(f, P):
        t = P[f]
        return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0)
    ref = avec(faces, Vo)
    nv = np.cross(Vt[T][:, 1] - Vt[T][:, 0], Vt[T][:, 2] - Vt[T][:, 0])
    flip = (nv @ ref) < 0
    big = np.linalg.norm(nv, axis=1) > 1e-9 * max(np.linalg.norm(ref), 1e-12)
    # Triangle emits one consistent winding per region: follow the majority
    if (flip & big).sum() * 2 > big.sum():
        T = T[:, ::-1]
    return T


def per_face(faces, chain, Vall, u, w):
    """Triangulate each original triangle with its subdivided edges, no new
    interior points. Returns (global-id triangles, ok)."""
    out = []
    for f in faces:
        ring = []
        for i in range(3):
            a, b = int(f[i]), int(f[(i + 1) % 3])
            mids = chain.get((a, b)) if a < b else (chain.get((b, a)) or [])[::-1]
            ring += [a] + list(mids or [])
        ring = np.array(ring)
        if len(ring) == 3:
            out.append(ring[None])
            continue
        P2 = np.stack([Vall[ring] @ u, Vall[ring] @ w], 1)
        S = np.stack([np.arange(len(ring)), np.roll(np.arange(len(ring)), -1)], 1)
        try:
            t = tr.triangulate(dict(vertices=P2, segments=S), 'pQ')
            T = t['triangles']
            if len(t['vertices']) != len(P2):
                return None, False
        except Exception:
            return None, False
        out.append(ring[T])
    return np.vstack(out), True


def run(src, dst, max_edge=2.0, min_angle=28, plane_tol=0.01, max_angle=5.0, smooth=False, wall_step=0.25):
    m = trimesh.load(src)
    groups = None
    print(f'{src}: input {quality(m)}, volume {m.volume:.4f} mm3')
    if smooth:
        try:
            from smooth_walls import smooth_walls
        except ImportError:
            from .smooth_walls import smooth_walls
        m, groups = smooth_walls(m, step=wall_step)
    out = retriangulate(m, max_edge, min_angle, plane_tol, max_angle, label=src, groups=groups)
    if out is None:
        return False
    out.export(dst)
    return True


def retriangulate(m, max_edge=2.0, min_angle=28, plane_tol=0.01, max_angle=5.0, label='mesh', groups=None):
    """m: welded trimesh in mm. Returns the new trimesh, or None if the input
    or the result is not a clean solid. groups: optional id per face; a
    patch only takes faces with its seed's id (keeps smoothed wall rows)."""
    debug = bool(os.environ.get('RETRI_DEBUG'))
    before = quality(m)
    vol0 = m.volume
    if not (m.is_watertight and m.is_winding_consistent):
        print(f'{label}: input is not a clean solid (watertight + consistent winding), skipped')
        return None
    V = m.vertices.copy()
    F = m.faces.copy()
    nF, nV = len(F), len(V)
    nrm = m.face_normals
    adj = m.face_adjacency
    nbrs = [[] for _ in range(nF)]
    for x, y in adj.tolist():
        nbrs[x].append(y)
        nbrs[y].append(x)

    # faces at or next to a fold (two faces back to back) are never merged
    # into a patch
    fold = adj[(nrm[adj[:, 0]] * nrm[adj[:, 1]]).sum(1) < -0.999]
    risky = np.zeros(nF, bool)
    risky[fold.ravel()] = True
    near = adj[risky[adj[:, 0]] | risky[adj[:, 1]]]
    risky[near.ravel()] = True
    tri = V[F]
    lmax = np.max([np.linalg.norm(tri[:, (i + 1) % 3] - tri[:, i], axis=1) for i in range(3)], axis=0)
    height = 2 * m.area_faces / np.maximum(lmax, 1e-12)
    # sub-micron caps (a corner sits on the opposite edge): their normal means
    # nothing, so they may join any patch whose plane holds all three corners;
    # the patch then re-meshes across them and the cap disappears
    cap = height < 1e-3

    # ---- flat patches, grown from the biggest faces outward
    label_of = np.full(nF, -1)
    regions = {}  # id -> dict(faces=array of face ids, n, d0)
    cos_tol = np.cos(np.radians(max_angle))
    for seed in np.argsort(-m.area_faces):
        if label_of[seed] >= 0 or risky[seed] or cap[seed]:
            continue
        n0 = nrm[seed]
        d0 = float(V[F[seed]].mean(0) @ n0)
        rid = len(regions)
        members = [seed]
        label_of[seed] = rid
        stack = [seed]
        while stack:
            f = stack.pop()
            for g in nbrs[f]:
                if label_of[g] >= 0 or risky[g] or (not cap[g] and nrm[g] @ n0 < cos_tol):
                    continue
                if groups is not None and groups[g] != groups[seed]:
                    continue
                if np.abs(V[F[g]] @ n0 - d0).max() > plane_tol:
                    continue
                label_of[g] = rid
                members.append(g)
                stack.append(g)
        regions[rid] = dict(faces=np.array(members), n=n0, d0=d0)
    for f in np.where(label_of < 0)[0]:
        rid = len(regions)
        label_of[f] = rid
        regions[rid] = dict(faces=np.array([f]), n=None, d0=None)

    # ---- split long patch-border edges at equal steps (exact points on the edge)
    thin = F[cap]  # sub-micron caps left alone: never split their edges
    nosplit = {tuple(e) for e in
               np.sort(np.concatenate([thin[:, [0, 1]], thin[:, [1, 2]], thin[:, [2, 0]]]), axis=1).tolist()}
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    Er = np.concatenate([label_of, label_of, label_of])
    key = E[:, 0].astype(np.int64) * (nV + 1) + E[:, 1]
    order = np.argsort(key, kind='stable')
    ks, rs = key[order], Er[order]
    chain, newV = {}, []
    feature = set()  # every (sub)edge on a patch border
    for s in range(len(ks) - 1):
        if ks[s] == ks[s + 1] and rs[s] != rs[s + 1]:
            a, b = divmod(int(ks[s]), nV + 1)
            k = 1 if (a, b) in nosplit else int(np.ceil(np.linalg.norm(V[b] - V[a]) / max_edge))
            if k > 1:
                ids = list(range(nV + len(newV), nV + len(newV) + k - 1))
                newV += [V[a] + (V[b] - V[a]) * (j / k) for j in range(1, k)]
                chain[(a, b)] = ids
                pts = [a] + ids + [b]
                feature.update((min(p, q), max(p, q)) for p, q in zip(pts[:-1], pts[1:]))
            else:
                feature.add((a, b))
    Vall = np.vstack([V, np.array(newV).reshape(-1, 3)])

    def face_normal(fid):
        t = V[F[fid]]
        n = np.cross(t[1] - t[0], t[2] - t[0])
        L = np.linalg.norm(n)
        return n / L if L > 1e-12 else None

    def plain(fids, n):
        """Original faces, or (if an edge was split) each face split on its own."""
        faces = F[fids]
        if not any((min(a, b), max(a, b)) in chain for f in faces.tolist() for a, b in zip(f, f[1:] + f[:1])):
            return ('keep', faces)
        n = n if n is not None else face_normal(fids[0])
        if n is None:
            raise RuntimeError(f'{label}: zero-area face with a split edge')
        u, w = plane_basis(n)
        T, ok = per_face(faces, chain, Vall, u, w)
        if not ok:
            raise RuntimeError(f'{label}: could not split faces {fids[:5]}')
        return ('plain', T)

    def mesh_region(reg):
        """('mesh', vid, steiner3d, T) or a plain result, plus the 3D points
        where the patch went wrong (None if unknown)."""
        fids, n, d0 = reg['faces'], reg['n'], reg['d0']
        if n is None or len(fids) < 2:
            return plain(fids, n), None
        faces = F[fids]
        Ef = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
        uq, cnt = np.unique(Ef, axis=0, return_counts=True)
        segs = []
        for a, b in uq[cnt == 1].tolist():
            pts = [a] + chain.get((a, b), []) + [b]
            segs += list(zip(pts[:-1], pts[1:]))
        segs = np.array(segs)
        vid = np.unique(segs)
        loc = np.full(len(Vall), -1)
        loc[vid] = np.arange(len(vid))
        u, w = plane_basis(n)
        P2 = np.stack([Vall[vid] @ u, Vall[vid] @ w], 1)
        S = loc[segs]
        bad = None
        X = np.array(reg.get('extra', [])).reshape(-1, 3)
        X2 = np.stack([X @ u, X @ w], 1)
        # two border points on (almost) the same 2D spot crash Triangle:
        # treat them as a problem spot instead
        _, first, cnt2 = np.unique(np.round(np.vstack([P2, X2]) / 1e-6), axis=0, return_index=True, return_counts=True)
        if (cnt2 > 1).any():
            q = np.round(np.vstack([P2, X2]) / 1e-6)
            dup = np.where((q[:, None, :] == q[first[cnt2 > 1]][None]).all(2).any(1))[0]
            dup = dup[dup < len(vid)]
            if debug and len(fids) > 20:
                print(f'    patch of {len(fids)} faces not re-meshed: {len(dup)} border points coincide in 2D')
            return plain(fids, n), (Vall[vid[dup]] if len(dup) else None)
        try:
            t1 = tr.triangulate(dict(vertices=P2, segments=S), 'pQ')  # output segments include split pieces
            seeds, where = hole_seeds(t1, t1['segments'])
            if seeds is None:
                ids = where[where < len(vid)]
                bad = Vall[vid[ids]] if len(ids) else None
                raise ValueError('inside/outside unclear')
            A = dict(vertices=np.vstack([P2, X2]), segments=S)
            if len(seeds):
                A['holes'] = seeds
            t2 = tr.triangulate(A, f'pq{min_angle}YQ')
            T, Pv = t2['triangles'], t2['vertices']
            why = check(T, Pv, P2, S, np.stack([V[faces] @ u, V[faces] @ w], 2))
            if why.startswith('boundary') or why.startswith('edge used'):
                E2 = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
                uq2, c2 = np.unique(E2, axis=0, return_counts=True)
                got = {tuple(e) for e in uq2[c2 == 1].tolist()}
                want = {tuple(sorted(e)) for e in S.tolist()}
                odd = (got ^ want) | {tuple(e) for e in uq2[c2 > 2].tolist()}
                ids = sorted({x for e in odd for x in e if x < len(vid)})
                bad = Vall[vid[ids]] if ids else None
        except Exception as ex:
            why = f'triangle error {ex!r}'
        if not why:
            # a new edge between two border points must not copy an edge of
            # another region (non-manifold edge at pinched micro-features)
            nb = len(vid)
            Ti = T[(T < nb).all(1)]
            segset = {tuple(sorted(e)) for e in S.tolist()}
            dup = [(x, y) for x, y in np.sort(np.concatenate([Ti[:, [0, 1]], Ti[:, [1, 2]], Ti[:, [2, 0]]]), axis=1).tolist()
                   if (x, y) not in segset and (min(vid[x], vid[y]), max(vid[x], vid[y])) in feature]
            if dup:
                why = 'copies a feature edge'
                bad = Vall[vid[np.unique(dup)]]
        if why:
            if debug and len(fids) > 20:
                where = V[F[fids[0]]].mean(0) if bad is None else bad[0]
                print(f'    patch of {len(fids)} faces not re-meshed: {why}, near {np.round(where, 3).tolist()}')
            return plain(fids, n), bad
        s2 = Pv[len(vid):]
        s3 = s2[:, :1] * u + s2[:, 1:2] * w
        s3 += n * (d0 - s3 @ n)[:, None]
        return ('mesh', vid, s3, T), None

    def give_up(rid, P):
        """Take the faces of patch rid within 0.05 mm of points P (else the
        nearest face; from the second time on plus one ring) out of the
        patch; each becomes its own region (kept, or split along split
        edges). Returns how many."""
        reg = regions[rid]
        reg.pop('extra', None)  # may now sit on the new border; re-added if needed
        tries[rid] = tries.get(rid, 0) + 1
        fids = reg['faces']
        tri3 = V[F[fids]]
        d = np.min([np.linalg.norm(trimesh.triangles.closest_point(tri3, np.repeat(p[None], len(tri3), 0)) - p, axis=1)
                    for p in P], axis=0)
        drop = set(fids[d < 0.05].tolist()) or {int(fids[np.argmin(d)])}
        fset = set(fids.tolist())
        if tries[rid] > 1:
            for f in list(drop):
                drop.update(g for g in nbrs[f] if g in fset)
        keep = np.array([f for f in fids if f not in drop])
        if not drop or len(keep) < 2:
            return 0
        # faces leaving the patch border it with unsplit edges: both sides
        # see the same edge, so the mesh stays closed
        reg['faces'] = keep
        for f in drop:
            nid = max(regions) + 1
            regions[nid] = dict(faces=np.array([f]), n=None, d0=None)
            res[nid] = plain(regions[nid]['faces'], None)
        return len(drop)

    stats = dict(given_up=0)
    tries = {}

    def solve(rid):
        for _ in range(8):
            r, bad = mesh_region(regions[rid])
            if r[0] == 'mesh' or bad is None:
                break
            k = give_up(rid, bad)
            if not k:
                break
            stats['given_up'] += k
        res[rid] = r

    res = {}
    for rid in list(regions):
        if rid not in res:
            solve(rid)

    def assemble():
        Vs, parts = [Vall], []
        nxt = len(Vall)
        for rid, r in res.items():
            if r[0] == 'mesh':
                _, vid, s3, T = r
                gid = np.concatenate([vid, nxt + np.arange(len(s3))])
                nxt += len(s3)
                Vs.append(s3)
                parts.append((rid, gid[T]))
            else:
                parts.append((rid, r[1]))
        Vfin = np.vstack(Vs)
        Fs, tags = [], []
        for rid, f in parts:
            if res[rid][0] != 'keep':
                f = orient_like(f, F[regions[rid]['faces']], Vfin, V)
            Fs.append(f)
            tags.append(np.full(len(f), rid))
        return Vfin, np.vstack(Fs), np.concatenate(tags)

    def topo(Vfin, Fa):
        """Topology as the STL stores it (float32, equal points welded)."""
        Vu, q = np.unique(Vfin.astype(np.float32), axis=0, return_inverse=True)
        Fq = q.ravel()[Fa]
        Ed = np.concatenate([Fq[:, [0, 1]], Fq[:, [1, 2]], Fq[:, [2, 0]]])
        sgn = np.where(Ed[:, 0] < Ed[:, 1], 1, -1)
        uq, inv, cnt = np.unique(np.sort(Ed, axis=1), axis=0, return_inverse=True, return_counts=True)
        inv = inv.ravel()
        wind = np.bincount(inv, weights=sgn, minlength=len(uq))
        bad_e = np.where((cnt[inv] != 2) | (wind[inv] != 0))[0]
        degen = np.where((Fq[:, 0] == Fq[:, 1]) | (Fq[:, 1] == Fq[:, 2]) | (Fq[:, 0] == Fq[:, 2]))[0]
        return Vu, Fq, inv, cnt, wind, bad_e, degen

    # ---- check as float32 (what the STL stores); a patch with a problem
    # gives up the faces around the spot and is re-meshed
    for _ in range(40):
        Vfin, Fa, tag = assemble()
        Vu, Fq, inv, cnt, wind, bad_e, degen = topo(Vfin, Fa)
        T3 = np.concatenate([tag, tag, tag])
        Fa3 = np.concatenate([Fa[:, [0, 1]], Fa[:, [1, 2]], Fa[:, [2, 0]]])
        bad_pts = {}
        # an edge clash between patches: first every patch but the smallest
        # gets a point at the chord's middle; if that was tried already (or
        # the other side is a kept face) the smallest patch gives up faces
        users = {}
        for e in bad_e:
            users.setdefault(int(inv[e]), []).append(e)
        remesh = set()
        for es in users.values():
            tags_ = {int(T3[e]) for e in es if res[int(T3[e])][0] == 'mesh'}
            if not tags_:
                continue
            clash = len({int(T3[e]) for e in es}) > 1 and cnt[inv[es[0]]] > 2 and wind[inv[es[0]]] == 0
            if clash:
                # the same short chord drawn inside two patches (pinch at a
                # micro-notch): one more point at its middle makes every
                # patch but the smallest route around it
                mid = Vfin[Fa3[es[0]]].mean(0)
                keep_one = min(tags_, key=lambda r: len(regions[r]['faces']))
                added = False
                for r in tags_ - {keep_one}:
                    ex = regions[r].setdefault('extra', [])
                    if any(np.linalg.norm(np.array(q) - mid) < 1e-9 for q in ex):
                        continue
                    ex.append(mid.tolist())
                    remesh.add(r)
                    added = True
                if added:
                    continue  # else (tried before / clash with a kept face): give up
            who = min(tags_, key=lambda r: len(regions[r]['faces']))
            for e in es:
                bad_pts.setdefault(who, []).extend(Fa3[e].tolist())
        for fi in degen:
            bad_pts.setdefault(int(tag[fi]), []).extend(Fa[fi].tolist())
        culprits = [rid for rid in bad_pts if res[rid][0] == 'mesh' and rid not in remesh]
        for rid in remesh:
            solve(rid)
        if not culprits and not remesh:
            break
        for rid in culprits:
            P = Vfin[np.unique(bad_pts[rid])]
            k = give_up(rid, P)
            if debug:
                print(f'    patch {rid}: problem near {np.round(P[0], 3).tolist()}, gave up {k} faces')
            stats['given_up'] += k
            if k:
                solve(rid)
            else:
                res[rid] = plain(regions[rid]['faces'], regions[rid]['n'])
    else:
        print(f'{label}: FAILED, problem spots did not settle in 40 rounds, not written')
        return None
    given_up = stats['given_up']

    # the mesh exactly as the STL will store it
    out = trimesh.Trimesh(Vu.astype(np.float64), Fq, process=False)
    out.remove_unreferenced_vertices()
    after = quality(out)
    dv = out.volume - vol0
    kinds = [r[0] for r in res.values()]
    print(f'{label}\n  patches re-meshed {kinds.count("mesh")}, split-only {kinds.count("plain")}, '
          f'kept {kinds.count("keep")}, faces given up at problem spots {given_up}')
    print(f'  before {before}  (after wall smoothing, if any)\n  after  {after}')
    print(f'  watertight {out.is_watertight} winding {out.is_winding_consistent} '
          f'volume delta {dv:.5f} mm3 ({dv / vol0 * 100:.5f}%) bounds {np.round(out.bounds, 4).tolist()}')
    if len(bad_e) or len(degen) or not (out.is_watertight and out.is_winding_consistent):
        print(f'  FAILED: output (float32) not a clean solid ({len(bad_e)} bad edges, {len(degen)} collapsed faces), not written')
        return None
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--max-edge', type=float, default=2.0)
    ap.add_argument('--min-angle', type=float, default=28)
    ap.add_argument('--plane-tol', type=float, default=0.01,
                    help='max distance (mm) of a face corner from its patch plane, about the max surface change')
    ap.add_argument('--max-angle', type=float, default=5.0,
                    help='max angle (deg) between a face and its patch plane')
    ap.add_argument('--smooth-walls', action='store_true',
                    help='first smooth stepped barrel walls (see smooth_walls.py); changes the surface by ~0.01-0.03 mm')
    ap.add_argument('--wall-step', type=float, default=0.25, help='row height (mm) for --smooth-walls')
    a = ap.parse_args()
    if a.max_edge <= 0 or not 0 < a.min_angle <= 33:
        ap.error('--max-edge must be > 0 and --min-angle in (0, 33]')
    try:
        ok = run(a.src, a.dst, a.max_edge, a.min_angle, a.plane_tol, a.max_angle, a.smooth_walls, a.wall_step)
    except RuntimeError as ex:
        print(f'{a.src}: FAILED: {ex}')
        ok = False
    sys.exit(0 if ok else 1)
