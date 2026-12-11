"""Smooth stepped ("barrel") outer walls of CAD-export STLs.

The Sofle case's outer wall is a barrel profile built from straight 2 mm tall
bands (z 8, 10, 12, ... 20, 20.71) with a 3-4 degree kink at every band edge. Flat
shading (and a glossy print) shows each band as a stripe.

1. Finds the profile: a stack of tilted near-vertical bands [z0,z1], [z1,z2],
   ... each with one slope (the same on every wall), from the faces that span
   exactly one band.
2. Builds a smooth C1 curve through the same band corners (cubic Hermite;
   tangent at an inner corner = weighted mean of the slopes above and below,
   at the bottom it meets the straight wall below, at the top it keeps the
   band's own slope). The correction delta(z) to the straight band is zero at
   every corner and at most about H * kink / 13 (0.01-0.03 mm here).
3. Every barrel face (near vertical, inside one band, tilted like that band)
   is cut by horizontal planes every <= `step` mm. Cut points are shared by
   both faces of an edge, so the mesh stays closed. Faces bordering the
   barrel get the points of the shared edge, which stay on that edge (the
   curve is pinned there), so those faces stay flat.
4. Row points between two sliced barrel faces are pushed sideways
   (horizontal wall normal) by delta(z); original vertices never move.

Returns the new mesh and a row id per face (-1 = not a barrel row) so
retriangulate.py keeps the rows apart.
"""
import numpy as np
import trimesh
import triangle as tr


def _h10(t):
    return t ** 3 - 2 * t ** 2 + t


def _h11(t):
    return t ** 3 - t ** 2


def find_profile(m, max_span=3.0, min_area=50.0, verbose=True):
    """Return (knots, slopes, bottom_tangent) or None."""
    n = m.face_normals
    nh = np.linalg.norm(n[:, :2], axis=1)
    vert = (np.abs(n[:, 2]) < 0.3) & (nh > 0.9)
    z = np.round(m.vertices[:, 2], 3)
    zf = z[m.faces]
    lo, hi = zf.min(1), zf.max(1)
    two = np.array([len(set(r)) == 2 for r in zf.tolist()])
    slope = -n[:, 2] / np.maximum(nh, 1e-12)
    sel = vert & two & (hi - lo <= max_span) & (np.abs(slope) > 0.01)
    bands = {}
    for f in np.where(sel)[0]:
        bands.setdefault((lo[f], hi[f]), []).append(f)
    good = {}
    for k, fs in bands.items():
        a = m.area_faces[fs]
        if a.sum() < min_area:
            continue
        # area-weighted median slope; most of the band must share it (a few
        # odd faces, e.g. corner strips, are fine: they are left out later)
        o = np.argsort(slope[fs])
        s = float(slope[fs][o][np.searchsorted(np.cumsum(a[o]), a.sum() / 2)])
        if a[np.abs(slope[fs] - s) < 0.005].sum() >= 0.7 * a.sum():
            good[k] = s
    # chain of touching bands covering the most height (then most area);
    # every branch is tried, so a stray band such as 10..12.81 cannot cut
    # the chain short, and a band split in two cannot beat the whole band
    area = {k: m.area_faces[bands[k]].sum() for k in good}

    def rank(c):
        return (round(c[-1][1] - c[0][0], 6), sum(area[j] for j in c)) if c else (0, 0)

    memo = {}

    def longest(k):
        if k not in memo:
            tails = [longest(j) for j in good if j[0] == k[1]]
            memo[k] = [k] + max(tails, key=rank, default=[])
        return memo[k]
    best = max((longest(k) for k in good), key=rank, default=[])
    if len(best) < 2:
        return None
    knots = np.array([best[0][0]] + [k[1] for k in best])
    slopes = np.array([good[k] for k in best])
    # straight wall right below the barrel? then meet it with its slope
    below = vert & np.isclose(hi, knots[0]) & (lo < knots[0] - 1e-3)
    bt = float(np.average(slope[below], weights=m.area_faces[below])) if below.any() else slopes[0]
    if verbose:
        print('  wall profile: knots', knots.tolist(), 'slopes', np.round(slopes, 4).tolist(), 'below', round(bt, 4))
    return knots, slopes, bt


def make_delta(knots, slopes, bt):
    """delta(z): smooth curve minus straight bands (0 at every knot)."""
    H = np.diff(knots)
    tan = np.empty(len(knots))
    tan[0] = bt
    tan[-1] = slopes[-1]
    for i in range(1, len(knots) - 1):
        tan[i] = (H[i] * slopes[i - 1] + H[i - 1] * slopes[i]) / (H[i - 1] + H[i])

    def delta(zv):
        zv = np.asarray(zv, float)
        i = np.clip(np.searchsorted(knots, zv, side='right') - 1, 0, len(H) - 1)
        t = np.clip((zv - knots[i]) / H[i], 0, 1)
        return H[i] * ((tan[i] - slopes[i]) * _h10(t) + (tan[i + 1] - slopes[i]) * _h11(t))
    return delta


def _slice_faces(F, nrm, sl, lo, hi, rows, Vall, pts, tri_poly):
    """Split every face that got cut points: sliced barrel faces into rows,
    border faces whole. Returns (faces, row ids, n sliced, n border)."""
    outF, outG = [], []
    sliced = border = 0
    for f in range(len(F)):
        tri_ = [int(x) for x in F[f]]
        ring = []
        for i in range(3):
            ring += [tri_[i]] + pts(tri_[i], tri_[(i + 1) % 3])
        if len(ring) == 3:
            outF.append(tri_)
            outG.append(-1)
            continue
        nn = nrm[f]
        if not sl[f]:
            # border face: its points stay on its edges, so it stays flat
            # (retriangulate re-meshes it later)
            pieces = tri_poly(ring, nn)
            outF += pieces
            outG += [-1] * len(pieces)
            border += 1
            continue
        # slabs between consecutive row levels: the ring points inside a slab,
        # in ring order, form that slab's (convex) piece of the face
        zr = Vall[ring, 2]
        eps = 1e-4  # float32 STL heights: 20.0000019 is the 20.0 level
        lv = np.concatenate([[lo[f]], rows[(rows > lo[f] + eps) & (rows < hi[f] - eps)], [hi[f]]])
        for j in range(len(lv) - 1):
            inside = [r for r, zz in zip(ring, zr) if lv[j] - eps <= zz <= lv[j + 1] + eps]
            if len(inside) < 3:
                continue
            pieces = tri_poly(inside, nn)
            outF += pieces
            outG += [int(round(lv[j] * 1e4))] * len(pieces)
        sliced += 1

    return outF, outG, sliced, border


def smooth_walls(m, step=0.25, verbose=True):
    prof = find_profile(m, verbose=verbose)
    if prof is None:
        if verbose:
            print('  walls: no stepped profile found, unchanged')
        return m, np.full(len(m.faces), -1)
    knots, slopes, bt = prof
    delta = make_delta(knots, slopes, bt)
    V = m.vertices.copy()
    F = m.faces.copy()
    nF, nV = len(F), len(V)
    nrm = m.face_normals
    nh = np.linalg.norm(nrm[:, :2], axis=1)
    z = V[:, 2]
    zf = z[F]
    lo, hi = zf.min(1), zf.max(1)
    slope = -nrm[:, 2] / np.maximum(nh, 1e-12)
    tri = V[F]
    lmax = np.max([np.linalg.norm(tri[:, (i + 1) % 3] - tri[:, i], axis=1) for i in range(3)], axis=0)
    solid = 2 * m.area_faces / np.maximum(lmax, 1e-12) > 0.01  # no zero-width slivers / slits
    band_of = np.clip(np.searchsorted(knots, (lo + hi) / 2, side='right') - 1, 0, len(slopes) - 1)
    barrel = ((np.abs(nrm[:, 2]) < 0.3) & (nh > 0.9) & solid
              & (lo >= knots[band_of] - 1e-4) & (hi <= knots[band_of + 1] + 1e-4)
              & (np.abs(slope - slopes[band_of]) < 0.01))

    # cutting planes: each band split into rows of <= step
    planes = []
    for i in range(len(slopes)):
        k = int(np.ceil((knots[i + 1] - knots[i]) / step - 1e-9))
        planes += [knots[i] + (knots[i + 1] - knots[i]) * j / k for j in range(1, k)]
    planes = np.array(sorted(planes))
    rows = np.concatenate([[knots[0]], np.sort(np.concatenate([planes, knots[1:-1]])), [knots[-1]]])

    # horizontal outward direction per vertex / edge from the barrel faces
    dirs = nrm[:, :2] / np.maximum(nh, 1e-12)[:, None]
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    owner = np.concatenate([np.arange(nF)] * 3)
    by_edge = {}
    for e, f in zip(map(tuple, E.tolist()), owner.tolist()):
        by_edge.setdefault(e, []).append(f)
    def crossing(a, b):
        z0, z1 = sorted((z[a], z[b]))
        return planes[(planes > z0 + 1e-4) & (planes < z1 - 1e-4)]

    # cut every edge of a barrel face that crosses a plane, except next to a
    # zero-area face (no plane to put points in). A barrel face is sliced
    # into rows if all its crossing edges are cut. A row point moves onto
    # the curve only if every face on its edge is sliced; on the border to
    # anything else it stays on the old edge, so that face stays flat.
    fedges = [[tuple(sorted((int(F[f, i]), int(F[f, (i + 1) % 3])))) for i in range(3)] for f in range(nF)]
    cuttable = {e: barrel[fs].any() and solid[fs].all() for e, fs in by_edge.items()}
    sl = barrel & np.array([all(cuttable[e] or not len(crossing(*e)) for e in fedges[f]) for f in range(nF)])
    newV, newD = [], []
    cut = {}  # (a, b) with a < b -> new vertex ids ordered from a to b
    for (a, b), fs in by_edge.items():
        if not cuttable[(a, b)]:
            continue
        ps = crossing(a, b)
        if not len(ps):
            continue
        d = dirs[fs].sum(0) if sl[fs].all() else np.zeros(2)
        dn = np.linalg.norm(d)
        d = d / dn if dn > 1e-9 else np.zeros(2)
        t = (ps - z[a]) / (z[b] - z[a])
        ids = []
        for tt in np.sort(t):
            ids.append(nV + len(newV))
            newV.append(V[a] + (V[b] - V[a]) * tt)
            newD.append(d)
        cut[(a, b)] = ids
    Vall = np.vstack([V, np.array(newV).reshape(-1, 3)])

    def pts(a, b):
        if a < b:
            return cut.get((a, b), [])
        return cut.get((b, a), [])[::-1]

    def tri_poly(poly, nn):
        """CDT of a planar polygon (ids into Vall), wound like normal nn."""
        P = Vall[poly]
        if np.linalg.norm(nn) < 0.5:  # zero-area source face: Newell normal
            nn = np.cross(P, np.roll(P, -1, axis=0)).sum(0)
            nn = nn / np.linalg.norm(nn)
        ax = np.array([1.0, 0, 0]) if abs(nn[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(nn, ax)
        u /= np.linalg.norm(u)
        w = np.cross(nn, u)
        P2 = np.stack([P @ u, P @ w], 1)
        S = np.stack([np.arange(len(poly)), np.roll(np.arange(len(poly)), -1)], 1)
        t = tr.triangulate(dict(vertices=P2, segments=S), 'pQ')
        if len(t['vertices']) != len(poly):
            raise RuntimeError('could not triangulate a cut face')
        # Triangle winds counter-clockwise in (u, w) and u x w = nn; one check
        # for the whole polygon (never per sliver triangle)
        Q = np.array(poly)[t['triangles']]
        A = np.cross(Vall[Q[:, 1]] - Vall[Q[:, 0]], Vall[Q[:, 2]] - Vall[Q[:, 0]]).sum(0)
        if A @ nn < 0:
            Q = Q[:, ::-1]
        return Q.tolist()

    try:
        outF, outG, sliced, border = _slice_faces(F, nrm, sl, lo, hi, rows, Vall, pts, tri_poly)
    except RuntimeError as ex:
        print(f'  walls: {ex}; walls left as they were')
        return m, np.full(len(m.faces), -1)

    # push the new row points onto the smooth curve (original vertices stay)
    if newV:
        dz = delta(Vall[nV:, 2])
        Vall[nV:, :2] += np.array(newD) * dz[:, None]
    else:
        dz = np.zeros(1)
    out = trimesh.Trimesh(Vall, np.array(outF), process=False)
    if not (np.isfinite(Vall).all() and out.is_watertight and out.is_winding_consistent):
        print('  walls: smoothing broke the mesh, walls left as they were')
        return m, np.full(len(m.faces), -1)
    if verbose:
        print(f'  walls: {int(barrel.sum())} barrel faces, {sliced} sliced, {border} border faces split, '
              f'{len(newV)} new points, max move {np.abs(dz).max():.4f} mm')
    return out, np.array(outG)
