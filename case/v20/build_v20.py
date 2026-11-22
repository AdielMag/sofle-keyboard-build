"""Build Sofle V20 case & keyplate meshes (3.30 mm lower profile).

Keyplate geometry: uses the proven V13 keyplate with widened opening, pocketed rim, and
re-centred holes. Seated on the case pins at z = 20.72 mm (underside), plate top 22.52 mm (exact 5.0 mm above PCB top 17.52).

Case:
  - Boss tops cut to z 15.92 mm, M2 brass insert pilots drilled 4.5 mm deep (down to z 11.90 mm).
  - Internal battery tray walls and controller ribs trimmed down to z 13.70 mm (keeping full 6.2 mm
    deep tray for the 6.0 mm battery, while giving 0.37 mm clearance under the Kailh sockets at z 14.07 mm).
  - Outer perimeter case walls trimmed by 3.30 mm from z 24.00 down to z 20.70 mm.
  - Hot-swap socket reliefs carved into boss tops.

Run: python build_v14.py
"""
from pathlib import Path
import shutil, trimesh, numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'v13' / 'one-piece'
OUT = HERE / 'one-piece'
OUT.mkdir(exist_ok=True)

DROP = 3.30
PCB_BOTTOM = 19.22 - DROP    # 15.92 mm
WALL_TOP = 20.71                # just above the 20.70 layer mid-plane so it prints to 20.8 like the pins (20.72); 0.01 mm from the keyplate underside
INSERT_R = 1.60   # V20: M2 heat-set insert hole d3.2 (same as the cover; printed d3.3 came out too wide)
PIN_R, PIN_BORE_R = 1.80, 1.15   # OD 3.6 in the 4.1 PCB hole (0.25 play), ID 2.3 for M2
KEYPLATE_UNDERSIDE = 4.80       # local z of the V13 keyplate plate underside
PIN_TOP = PCB_BOTTOM + KEYPLATE_UNDERSIDE   # 20.72
SIDE_NOW = ['right']
RIB_MAX = 13.70              # Trim inner tray walls & ribs to 13.70 mm (battery top is 13.50, sockets are 14.07)
SEG = 96

KICAD_HOLES = {'TH3': (129.975, 57.075), 'TH4': (206.225, 61.775), 'TH5': (130.025, 97.575),
               'TH6': (206.175, 100.025), 'TH7': (103.0, 119.0)}
V12_BOSS = {
    'right': {'TH3': (81.997, 94.753), 'TH4': (157.997, 90.253), 'TH5': (81.997, 54.253),
              'TH6': (157.997, 51.753), 'TH7': (54.997, 32.753)},
    'left':  {'TH3': (100.419, 94.753), 'TH4': (24.419, 90.253), 'TH5': (100.419, 54.253),
              'TH6': (24.419, 51.753), 'TH7': (127.419, 32.753)},
}
RECENTRE = ('TH4', 'TH6')
SHIFT = 2.44    # V20: controller notch + rim bar + cover right edge move +x by this (must equal SHIFT in build_v20_cover.py)
PLATE_EDGE = 62.2   # V20: controller notch edge in the plate = inner face of the side wall (board edge 61.98 + 0.2 gap)
NOTCH_Y0 = 81.0  # lower edge of the controller notch in the plate (case y)
STRETCH_X0 = 56.0  # = STRETCH_X0 in build_v20_cover.py

def kicad_to_case(side, x, y):
    return (x - 48.011, 151.745 - y) if side == 'right' else (230.427 - x, 151.745 - y)

def cyl(cx, cy, r, z0, z1):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=SEG)
    c.apply_translation((cx, cy, (z0 + z1) / 2))
    return c

def diff(a, parts):
    if not parts: return a
    if len(parts) > 1: parts = [trimesh.boolean.union(parts, engine='manifold')]
    return trimesh.boolean.difference([a] + parts, engine='manifold')

SOCKET_POLY = [(1.54, -6.76), (-0.9, -4.87), (-5.6, -4.87), (-7.89, -3.39), (-7.89, -1.7), (-6.1, -0.85), (-0.5, -0.85), (-0.49, -3.66), (2.82, -0.85), (6.65, -4.24), (6.65, -5.93), (4.81, -6.76)]
SOCKET_H = 1.85
RELIEF = 0.3

def socket_reliefs(side):
    import sys, math
    from shapely.geometry import Point, Polygon
    sys.path.insert(0, str(HERE.parent / 'v12' / 'fit-check'))
    from pcbgeo import M
    sx = -1 if side == 'right' else 1
    local = Polygon([(sx * x, y) for x, y in SOCKET_POLY]).buffer(RELIEF, join_style=2)
    bosses = [Point(kicad_to_case(side, *KICAD_HOLES[t])) for t in KICAD_HOLES]
    out = []
    for ref, m in M.items():
        if not ref.startswith('SW') or ref == 'SW25': continue
        a = math.radians(-m['rot'])
        pts = [kicad_to_case(side, m['x'] + lx * math.cos(a) - ly * math.sin(a), m['y'] + lx * math.sin(a) + ly * math.cos(a))
               for lx, ly in local.exterior.coords[:-1]]
        poly = Polygon(pts).buffer(0)
        if not poly.exterior.is_ccw: poly = Polygon(list(poly.exterior.coords)[::-1])
        if min(poly.distance(b) for b in bosses) >= 3.5: continue
        pr = trimesh.creation.extrude_polygon(poly, SOCKET_H + RELIEF + 0.01)
        pr.apply_translation((0, 0, PCB_BOTTOM - SOCKET_H - RELIEF))
        out.append(pr)
    print(f'  {side}: {len(out)} socket reliefs')
    return out

PAD_SITES = []   # cavity axes found by fill_pad_cavities() for the side being built

def fill_pad_cavities(m, z_ceiling=11.3, z_floor=7.45, floor_top=9.1, band=1.5, z_fill_top=11.65, z_ref=11.8, on_wall=0.012, skin=0.3, shave_out=0.0004, carve=False):
    """Six round cavities per case (r 4.93, z 7.45..11.3) are leftovers of the removed shell/bottom magnet cups. Each is capped by
    a D-shaped slab (z 11.3..13.7) hanging off the wall, so the slab floats over 3.9 mm of air (needs supports, looks broken) and the
    cavity breaches the 4 mm wall skin at its tangent. Fill the cavity: the slab becomes a solid half-round post, the wall stays whole.
    Round 21: the D (r 4.5) alone left a 0.4 mm crescent groove (z 7.45..9.1) and two graze notches in the outer skin, which
    flush_bottom() then extruded to the bed (the 'funnel' outline the user saw). So each cavity is also filled with its full cylinder
    (r + 0.03) up to z 11.65 (the dent reaches 11.45), clipped by the planes of the real outer-wall faces around it (picked with the
    barrel model WALL_FACE; nothing sticks out, corners included, and the fill face is coplanar with the wall). Above the floor top (9.1) only the part within `band` mm of an outer wall face is
    filled (the interior side is real air)."""
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    import shapely, manifold3d as mf
    dn = (m.face_normals[:, 2] < -0.99) & (abs(m.triangles_center[:, 2] - z_ceiling) < 0.05)
    g = unary_union([Polygon(t[:, :2]).buffer(0) for t in m.triangles[dn] if Polygon(t[:, :2]).area > 1e-9]).buffer(0)
    N, C, A = m.face_normals, m.triangles_center, m.area_faces
    n, nc = 0, 0
    PAD_SITES.clear()
    fills = []; shave = []
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'Polygon' or q.area < 20: continue
        cc = shapely.minimum_bounding_circle(q).centroid; ax = np.array([cc.x, cc.y])
        c = trimesh.creation.extrude_polygon(q, (z_ceiling + 0.1) - (z_floor - 0.1)); c.apply_translation((0, 0, z_floor - 0.1))
        fills.append(c); n += 1
        # cavity axis + radius: circle fit to the cavity wall faces (vertical, facing the axis, between floor and ceiling)
        inz = (C[:, 2] > z_floor + 0.01) & (C[:, 2] < z_ceiling - 0.01) & (np.abs(N[:, 2]) < 0.3)
        for _ in range(3):
            rel = C[:, :2] - ax; rad = np.linalg.norm(rel, axis=1)
            cav = inz & (rad > 3.8) & (rad < 5.8) & ((N[:, :2] * rel).sum(1) < -0.5 * rad)
            if cav.sum() < 10: break
            P = m.triangles[cav][:, :, :2].reshape(-1, 2)
            sol = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]   # Kasa circle fit
            ax = sol[:2]
        PAD_SITES.append(tuple(ax))
        if cav.sum() < 10: continue
        r = float(np.linalg.norm(P - ax, axis=1).max()) + 0.03
        # Clip by the REAL outer-wall facet planes (exact: the fill face is coplanar with the wall, no micro step). A face counts as
        # wall if it lies on the wall model = the intact z_ref outline offset by the barrel profile WALL_FACE (dent faces sit
        # 0.1..0.4 inside it; corner fillet facets sit on it).
        disk = Point(*ax).buffer(r, 128)
        ref = _poly_at(m, z_ref)
        T = m.triangles; rel = C[:, :2] - ax
        pd = (N[:, :2] * rel).sum(1)
        cand = ((T[:, :, 2].max(1) > z_floor) & (T[:, :, 2].min(1) < z_fill_top) & (np.abs(N[:, 2]) < 0.3)
                & (pd > r - 0.8) & (pd < r + 1.5) & (A > 1e-4))
        W = np.array([[a / 8, b / 8, 1 - (a + b) / 8] for a in range(9) for b in range(9 - a)])
        planes, models = [], {}
        for i in np.where(cand)[0]:
            if np.linalg.norm(W @ T[i][:, :2] - ax, axis=1).min() > r + 0.5: continue
            zc = round(float(C[i, 2]), 2)
            if zc not in models: models[zc] = ref.buffer(-(np.interp(max(zc, 7.8), *WALL_FACE) - np.interp(z_ref, *WALL_FACE)), 128).exterior
            if models[zc].distance(Point(C[i, :2])) < on_wall: planes.append((*N[i], float(N[i] @ C[i]), float(C[i, 2])))
        if not planes: continue
        # Where the cavity broke through a whole barrel facet (corner sites: the 8..10 facet), that facet has no real face left.
        # Synthesize it from WALL_FACE for each wall direction, anchored on that direction's real faces.
        zs, offs = np.asarray(WALL_FACE[0]), np.asarray(WALL_FACE[1])
        bands = [(zs[j], zs[j + 1]) for j in range(len(zs) - 1) if zs[j + 1] > z_floor - 0.05 and zs[j] < z_fill_top]
        dirs = {}
        for nx, ny, nz, d, zc in planes:
            h = np.hypot(nx, ny); u = (round(nx / h, 2), round(ny / h, 2))
            b = next(j for j, (za, zb) in enumerate(bands) if za - 1e-6 <= zc <= zb + 1e-6) if any(za - 1e-6 <= zc <= zb + 1e-6 for za, zb in bands) else None
            e = dirs.setdefault(u, {'c': [], 'bands': set()})
            e['c'].append((d - nz * zc) / h + np.interp(zc, zs, offs)); e['bands'].add(b)
        n_syn = 0
        for (ux, uy), e in dirs.items():
            c = float(np.median(e['c']))
            for j, (za, zb) in enumerate(bands):
                if j in e['bands']: continue
                oa, ob = np.interp(za, zs, offs), np.interp(zb, zs, offs); sl = (ob - oa) / (zb - za)
                L = np.sqrt(ux * ux + uy * uy + sl * sl)
                planes.append((ux / L, uy / L, sl / L, (c - oa + sl * za) / L, (za + zb) / 2)); n_syn += 1
        cyl_m = mf.Manifold.cylinder(z_fill_top - (z_floor - 0.05), r, r, 128).translate((float(ax[0]), float(ax[1]), z_floor - 0.05))
        for k in planes: cyl_m = cyl_m.trim_by_plane((-float(k[0]), -float(k[1]), -float(k[2])), -float(k[3]))     # keep n.p <= d (inside every wall face)
        if cyl_m.is_empty(): continue
        # skin replacement: inside this cavity disk carve out the OLD outer skin (everything outside the wall planes pulled in by `skin`:
        # the funnel remains, the 0.1 mm strip at z 11.3..11.4, hairline slits, micron jogs) and refill it below as ONE solid bounded by the
        # exact wall planes, so the outer face here is a single clean surface with nothing left to draw as a seam.
        plain = mf.Manifold.cylinder(z_fill_top - (z_floor - 0.05), r, r, 128).translate((float(ax[0]), float(ax[1]), z_floor - 0.05))
        inner = plain
        for k in planes: inner = inner.trim_by_plane((-float(k[0]), -float(k[1]), -float(k[2])), -(float(k[3]) + (shave_out if not carve else -skin)))
        cut = plain - inner
        if not cut.is_empty(): shave.append(cut)
        me = cyl_m.to_mesh(); full = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
        low = trimesh.boolean.intersection([full, trimesh.creation.box(bounds=[[-1e3, -1e3, -1.0], [1e3, 1e3, floor_top + 0.02]])], engine='manifold')
        # above the floor top only the wall band (the interior side is real air)
        bnd = ref.buffer(1.0).difference(ref.buffer(-(band + 0.4), 128)).intersection(disk)
        up = trimesh.boolean.intersection([full, _mextrude(bnd, floor_top - 0.05, z_fill_top - floor_top + 0.1)], engine='manifold') if not bnd.is_empty else None
        for part in (low, up):
            if part is not None and len(part.faces): fills.append(part); nc += 1
    cutter = None
    if shave:
        cm = shave[0]
        for c in shave[1:]: cm = cm + c
        me = cm.to_mesh(); cutter = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    if cutter is not None and carve: m = trimesh.boolean.difference([m, cutter], engine='manifold')   # carve the old skin first, refill below
    m = trimesh.boolean.union([m] + fills, engine='manifold')
    if cutter is not None and not carve: m = trimesh.boolean.difference([m, cutter], engine='manifold')   # shave what still stands proud of the wall planes
    print(f'  pad cavities filled: {n} (+{nc} full-radius wall-clipped fills)')
    return m


def clean_bosses(m, floor_top=9.1):
    """TH4/TH6 were re-centred in V13 by adding a new boss next to the old one, so their outline is two overlapping circles with a
    vertical crease (the 'elliptical flat' on the side). Where a boss stands free, carve the leftover crescent off so it is one clean
    r 3.65 cylinder around the PCB hole."""
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    n = 0
    for th, (hx, hy) in KICAD_HOLES.items():
        cx, cy = kicad_to_case(SIDE_NOW[0], hx, hy)
        sec = m.section(plane_origin=[0, 0, 12.0], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
        g = unary_union([Polygon(q.exterior.coords, [i.coords for i in q.interiors]) for q in pl.polygons_full])
        g = affine_transform(g, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
        near = g.intersection(Point(cx, cy).buffer(5.5))
        isolated = near.difference(Point(cx, cy).buffer(4.3)).area < 0.01      # nothing attaches beyond r 4.3
        extra = near.difference(Point(cx, cy).buffer(3.65, 96)).area
        if isolated and extra > 0.02:
            ring = Point(cx, cy).buffer(4.5, 96).difference(Point(cx, cy).buffer(3.65, 96))
            c = trimesh.creation.extrude_polygon(ring, PCB_BOTTOM + 0.2 - floor_top); c.apply_translation((0, 0, floor_top))
            m = trimesh.boolean.difference([m, c], engine='manifold'); n += 1
    print(f'  bosses cleaned: {n}')
    return m


CORNER_X_OLD, CORNER_X_NEW = 2.6, 3.6                      # corner screw axes move 1.0 mm inward (skin was 0.03-0.26 mm, open at z 14-18)
CORNER_Y = (37.7, 109.7)
CHANNEL_R = 2.25                                           # case screw-access channel (M2 head r 1.9 + clearance)

WALL_FACE = ([6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 20.72], [0.0, 0.0, 0.09, 0.32, 0.55, 0.64, 0.55, 0.32, 0.25])   # measured x of the right case's outer wall (barrel profile)

def shift_corner_channels(m, z0=7.0, z1=None, loft=None, fill_channels=True):
    import os
    loft = (os.environ.get('CORNER_LOFT', '1') == '1') if loft is None else loft
    """Right case: the old corner channels cut the corner wall apart (left wall strip and front wall are separate pieces for z >= 12) and leave
    a 0.03-0.26 mm skin below. Rebuild the corner: take the intact outline at z 10, move it inward by the wall's barrel profile for each 0.5 mm
    slice, fill the old channel's outer lune inside it, then cut the channel 1.0 mm further in."""
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    z1 = z1 or WALL_TOP
    if fill_channels: z0 = 0.0                                   # user: the two corner screw-access holes in the right shell are not needed -> filled solid bed to top
    def poly_at(z):
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
        g = unary_union([Polygon(q.exterior.coords, [i.coords for i in q.interiors]) for q in pl.polygons_full])
        return affine_transform(g, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
    base = poly_at(10.0)
    base = max((Polygon(q.exterior) for q in getattr(base, 'geoms', [base])), key=lambda q: q.area)
    d10 = np.interp(10.0, *WALL_FACE)
    fills = []
    knots = sorted(set([z0, z1] + [k for k in WALL_FACE[0] if z0 < k < z1]))
    for cy in CORNER_Y:
        old = Point(CORNER_X_OLD, cy).buffer(CHANNEL_R + 0.05, 96); new = Point(CORNER_X_NEW, cy).buffer(CHANNEL_R, 96)
        lune = old.union(new) if fill_channels else old.difference(new)    # fill_channels: the WHOLE old + new channel (no hole left)
        win = Point(CORNER_X_OLD, cy).buffer(CHANNEL_R + 1.5, 64)               # local convex window around the corner
        prism = _mextrude(lune, z0 - 0.5, z1 - z0 + 1.0)
        # One exact loft per wall band between the barrel-profile knots (was: stacked 0.5 mm slabs = steps of up to 0.04 mm, the ribbed
        # ellipses on the outer wall). The outline offset inward by the profile at each knot, lofted knot to knot (convex hull of the two
        # convex local outlines = planar quads, the same facets the wall has), clipped to the old channel's outer lune.
        if not loft:
            z = z0
            while z < z1 - 1e-6:
                zt = min(z + 0.5, z1); zc = (z + zt) / 2
                d = np.interp(zc, *WALL_FACE) - d10
                env = base.buffer(-d, join_style=1) if abs(d) > 1e-6 else base
                reg = lune.intersection(env).difference(poly_at(zc))
                for q in getattr(reg, 'geoms', [reg]):
                    if q.geom_type == 'Polygon' and q.area > 0.05:
                        f = trimesh.creation.extrude_polygon(q.buffer(0.01), zt - z + 0.02); f.apply_translation((0, 0, z - 0.01)); fills.append(f)
                z = zt
        for za, zb in (zip(knots[:-1], knots[1:]) if loft else []):
            pts = []
            for zz in (za, zb):
                d = np.interp(zz, *WALL_FACE) - d10
                env = (base.buffer(-d, 32, join_style=1) if abs(d) > 1e-6 else base).intersection(win)
                env = max(getattr(env, 'geoms', [env]), key=lambda q: q.area)
                if env.convex_hull.area - env.area > 5e-3: print(f'  WARNING corner loft z {zz}: outline not convex in the window ({env.convex_hull.area - env.area:.4f} mm2)')
                c = np.asarray(env.exterior.coords)[:-1]; pts.append(np.c_[c, np.full(len(c), zz)])
            hull = trimesh.convex.convex_hull(np.vstack(pts))
            f = trimesh.boolean.intersection([hull, prism], engine='manifold')
            if f.is_volume and f.volume > 1e-6: fills.append(f)
    print(f'  corner channel fills: {len(fills)} ({"band lofts" if loft else "0.5 mm slabs"})')
    if fills: m = trimesh.boolean.union([m] + fills, engine='manifold')
    if not fill_channels:
        for cy in CORNER_Y:
            m = trimesh.boolean.difference([m, cyl(CORNER_X_NEW, cy, CHANNEL_R, -1.0, z1 + 1.0)], engine='manifold')
    return m


BAT_OLD_C = (111.0, 70.0)        # right case: old battery tray centre (ring x 93.4-129, y 45.4-93)
BAT_NEW_C = (30.5, 73.7)         # user: battery directly under the trackpad (TPS65 centre)

def move_battery_bay(m, floor_top=9.1, z_ring_top=RIB_MAX):
    """Right case: move the free-standing battery tray ring (z 7.5..13.7, sits in a 0.1 mm trench pocket) from the old bay to directly
    under the trackpad, and bring the old pocket up to the normal floor (z 9.1) so no bay is left. The target area already is bare z 7.5 floor."""
    from shapely.geometry import Polygon, box
    from shapely.affinity import translate
    win = box(BAT_OLD_C[0] - 22, BAT_OLD_C[1] - 28, BAT_OLD_C[0] + 22, BAT_OLD_C[1] + 28)
    g11 = _sec_full(m, 11.0).intersection(win)
    ring = max(getattr(g11, 'geoms', [g11]), key=lambda q: q.area)
    assert 250 < ring.area < 290, ('battery ring not found', ring.area)
    g8 = _sec_full(m, 8.0)
    pocket = None
    for q in getattr(g8, 'geoms', [g8]):
        for h in q.interiors:
            pq = Polygon(h)
            if pq.intersects(win) and 1500 < pq.area < 1900 and pq.contains(ring.buffer(-0.01)): pocket = pq
    assert pocket is not None, 'old battery pocket not found'
    dx, dy = BAT_NEW_C[0] - BAT_OLD_C[0], BAT_NEW_C[1] - BAT_OLD_C[1]
    new_ring = translate(ring, dx, dy)
    # the target must be bare floor at z 7.5 (nothing but air at z 8..13.8 there) and solid floor under the ring
    assert _sec_full(m, 9.0).intersection(new_ring.buffer(0.3)).area < 0.05, 'target area is not free'
    assert _sec_full(m, 7.4).buffer(0.01).contains(new_ring), 'floor under the new tray is not solid'
    m = trimesh.boolean.difference([m, _mextrude(ring.buffer(0.02), 7.5, 13.9 - 7.5)], engine='manifold')   # old ring out
    m = trimesh.boolean.union([m, _mextrude(pocket.buffer(0.02), 7.3, floor_top - 7.3)], engine='manifold')  # old pocket + trench to the floor
    m = trimesh.boolean.union([m, _mextrude(new_ring, 7.3, z_ring_top - 7.3)], engine='manifold')              # new tray ring on the trackpad floor
    print(f'  battery bay moved ({dx:+.1f}, {dy:+.1f}) mm: ring {ring.area:.0f} mm2, old pocket {pocket.area:.0f} mm2 filled to z {floor_top}')
    return m


WALL_BORES = [((30.5, 36.7), 38.8, -1), ((30.5, 110.7), 108.6, +1)]   # right case: two r 2.25 vertical channels cut into the front/back wall's inner face (x 30.5), open to the cavity and the top

def fill_wall_bores(m, z0=7.3, z_top=20.71, r=2.25):
    """User: the two round holes in the front and back wall beside the battery bay are not needed -> filled solid, flush with the wall's inner
    face (vertical planes y = 38.8 / 108.6) and the wall top (z 20.71)."""
    from shapely.geometry import Point, box
    parts = []
    for (cx, cy), yf, sg in WALL_BORES:
        disc = Point(cx, cy).buffer(r + 0.03, 96)
        half = box(cx - 5, yf - 8, cx + 5, yf) if sg < 0 else box(cx - 5, yf, cx + 5, yf + 8)
        parts.append(_mextrude(disc.intersection(half), z0, z_top - z0))
    m = trimesh.boolean.union([m] + parts, engine='manifold')
    print(f'  wall bores filled: {len(parts)} (r {r} at x {WALL_BORES[0][0][0]})')
    return m


def flush_bottom(m, z_wall=7.60, z_ref=4.0, seal=0.05, skin=0.3):
    """Fill the ring between the vertical outer wall (z >= 7.60) and the inset foot (z <= 5.0)
    so the outer wall drops straight down vertically to the bed (z=0) with zero overhang, zero fold,
    and zero staircase seam. The outer `skin` mm of the old z 0..7.6 wall is carved away and rebuilt from the CLEANED z 7.6 outline in one
    extrusion: the old skin carried hairline cracks from the funnel stems (vertical black seam lines on the outer wall) and micron jogs."""
    from shapely.geometry import Polygon
    sec_wall = m.section(plane_origin=[0, 0, z_wall], plane_normal=[0, 0, 1])
    wall_ext = max((Polygon(l[:, :2]) for l in sec_wall.discrete if len(l) > 3), key=lambda p: p.area).buffer(0)
    # morphological closing: hairline slits in the outline vanish, sharp convex corners come back exactly, concave corners round by < seal
    wall_ext = wall_ext.buffer(seal, resolution=16).buffer(-seal, resolution=16)   # no simplify: it tilts long edges a few um and draws a line at z 7.6
    sec_foot = m.section(plane_origin=[0, 0, z_ref], plane_normal=[0, 0, 1])
    foot_ext = max((Polygon(l[:, :2]) for l in sec_foot.discrete if len(l) > 3), key=lambda p: p.area).buffer(-0.2, join_style=2)
    inner = wall_ext.buffer(-skin, join_style=2)
    big = wall_ext.buffer(3.0)
    carve = _mextrude(big.difference(inner), -0.5, z_wall + 0.5)             # old skin + everything outside it, z -0.5 .. z_wall
    m = trimesh.boolean.difference([m, carve], engine='manifold')
    ring = wall_ext.difference(foot_ext.intersection(inner.buffer(-0.05, join_style=2)))
    parts = [p for p in getattr(ring, 'geoms', [ring]) if p.area > 0.5]
    fills = [_mextrude(p, 0.0, z_wall) for p in parts]
    m = trimesh.boolean.union([m] + fills, engine='manifold')
    print(f'  bottom flush: {len(fills)} ring piece(s), area {ring.area:.0f} mm2 (skin {skin} mm rebuilt)')
    return m


def build_case(side):
    SIDE_NOW[0] = side
    # Start from proven V13 case
    m = trimesh.load(SRC / f'sofle_v13_onepiece_{side}_case.stl')
    cuts = []
    
    # 1. Cut boss tops from 19.22 down to PCB_BOTTOM (15.92)
    for th in KICAD_HOLES:
        nx, ny = kicad_to_case(side, *KICAD_HOLES[th])
        cuts.append(cyl(nx, ny, 4.5, PCB_BOTTOM, 20.0))

    # 2. Trim outer wall top by DROP (from 24.00 down to 20.70 mm)
    wall_cut = trimesh.creation.box(extents=(300.0, 300.0, 10.0))
    wall_cut.apply_translation((100.0, 100.0, WALL_TOP + 5.0))
    cuts.append(wall_cut)

    # 3. Trim internal ribs / tray walls above RIB_MAX (13.70 mm) inside the case cavity up to 20.0 mm
    rib_cut = trimesh.creation.box(extents=(200.0, 200.0, 20.0 - RIB_MAX))
    rib_cut.apply_translation((100.0, 65.0, (RIB_MAX + 20.0) / 2))
    
    # But preserve the bosses up to PCB_BOTTOM by subtracting cylinders from the rib cut
    boss_keep = [cyl(kicad_to_case(side, *KICAD_HOLES[th])[0], kicad_to_case(side, *KICAD_HOLES[th])[1], 3.65, RIB_MAX - 0.5, PCB_BOTTOM)
                 for th in KICAD_HOLES]
    # Preserve the outer perimeter wall (V13 wall footprint at z=22) so it stays solid 13.7..20.7
    from shapely.geometry import Polygon
    sec = m.section(plane_origin=[0, 0, 22.0], plane_normal=[0, 0, 1])
    wall_poly = max((Polygon(l[:, :2]) for l in sec.discrete if len(l) > 3), key=lambda p: p.area).buffer(0.0)
    wall_keep = trimesh.creation.extrude_polygon(wall_poly, 20.0 - RIB_MAX + 0.4)
    wall_keep.apply_translation((0, 0, RIB_MAX - 0.2))
    rib_cut_hollow = diff(rib_cut, boss_keep + [wall_keep])
    cuts.append(rib_cut_hollow)

    m = diff(m, cuts)
    m = diff(m, socket_reliefs(side))
    # (z0.5 bottom recess raised to 0.6 below, after the boolean cuts)
    # 4. Locating/clamping pins on the boss tops (moved off the keyplate so it prints flat, no supports).
    #    Same OD 3.6 / ID 2.3 as the old keyplate spigots; top at the keyplate underside (20.72).
    pins = [cyl(*kicad_to_case(side, *KICAD_HOLES[th]), PIN_R, PCB_BOTTOM - 0.5, PIN_TOP) for th in KICAD_HOLES]
    m = trimesh.boolean.union([m] + pins, engine='manifold')
    # insert pilot (d3.0, to z 11.9) + pin bore (d2.3), cut in one go so they overlap cleanly
    bores = []; seal_bores = []
    for th in KICAD_HOLES:
        cx, cy = kicad_to_case(side, *KICAD_HOLES[th])
        if side == 'right' and cx > 150.0: seal_bores.append(cyl(cx, cy, INSERT_R + 0.2, PCB_BOTTOM - 0.9, PCB_BOTTOM - 0.2)); continue                      # user: the two boss bores at x 158 (y 51.7 / 90.0) are not needed -> left solid
        bores += [cyl(cx, cy, INSERT_R, 11.9, PCB_BOTTOM), cyl(cx, cy, PIN_BORE_R, PCB_BOTTOM - 0.5, PIN_TOP + 1.0)]
    m = diff(m, bores)
    if seal_bores: m = trimesh.boolean.union([m] + seal_bores, engine='manifold')    # closes the leftover V13 void inside those two bosses
    m = fill_pad_cavities(m)
    m = clean_bosses(m)
    if side == 'right': m = move_battery_bay(m)
    if side == 'right': m = fill_wall_bores(m)
    m = flush_bottom(m)
    if side == 'right': m = shift_corner_channels(m)
    m = deepen_recess(m, 0.50, 0.60)
    if side == 'right':
        # V20 USB end: the case slot is CLOSED by a 1.5 mm back wall (flush with the lip edge) with only two small openings: a USB-C notch at the top
        # (the keyplate wall above carries the same notch, so together they form the port window) and an 8 x 4 mm window below it for the power switch.
        import usb_geom
        sw = usb_geom.slot_wall(usb_geom.LIP_Z - 0.7, 20.71)
        sw = trimesh.boolean.difference([sw, usb_geom.window_cutter(0.0), usb_geom.switch_cutter()], engine='manifold')
        m = trimesh.boolean.union([m, sw], engine='manifold')
    else:
        m = close_left_usb_end_case(m)
        m = trim_left_usb_foot(m)
        m = extend_left_usb_end_to_top(m)
    m = close_print_defects(m)
    return m


def _sec_full(m, z):
    """Section at z as one shapely geometry with holes (case frame)."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None: return Polygon()
    pl, T = sec.to_2D()
    g = unary_union([Polygon(q.exterior.coords, [i.coords for i in q.interiors]) for q in pl.polygons_full])
    return affine_transform(g, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)


def _mextrude(q, z0, h):
    """Extrude a shapely Polygon with manifold3d (robust to the tiny edges of section outlines) -> trimesh."""
    import manifold3d as mf
    rings = [np.asarray(q.exterior.coords)[:-1, :2]] + [np.asarray(i.coords)[:-1, :2] for i in q.interiors]
    cs = mf.CrossSection([r.astype(np.float64) for r in rings], mf.FillRule.EvenOdd)
    me = cs.extrude(h).translate((0.0, 0.0, z0)).to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)


def close_print_defects(m, slit_w=0.3, slit_len=3.0, slit_z=(0.0, 5.4), floor_z=0.25, weld_tol=0.005):
    """Round 21 (user: 'the bottom shells have these lines and also have holes ... it will ruin the print'). Hairline voids that
    the earlier passes left on the bottom (the magnet-cup funnels are handled in fill_pad_cavities()):
      * old stand-pocket fill blocks: 0.02..0.04 mm slits, z 0..5.4 (left y 20.38, x 56.63, y 94.38; right mirrored). Taken from
        the z 2.7 section (voids thinner than `slit_w`, >= `slit_len` long, inside the outline) and filled as one prism z 0..5.4;
      * 0.02 mm floor discs (plugged counterbores), a 0.02 mm floor strip and a 0.3 x 0.18 mm rounded groove (left, x 143.8,
        y 43..90 and y 116.9): any down-facing ceiling below z `floor_z` is filled flush to z 0 from the z `floor_z` section.
    Adds material only, never past the outline or into a real void."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    v0, fills = m.volume, []
    z0, z1 = slit_z
    S = _sec_full(m, (z0 + z1) / 2)
    ext = unary_union([Polygon(q.exterior) for q in getattr(S, 'geoms', [S])])
    env = ext.buffer(slit_w, 64).buffer(-slit_w, 64)
    void = env.difference(S)
    thin = void.difference(void.buffer(-slit_w / 2, join_style=2).buffer(slit_w / 2, join_style=2))
    slits = [q for q in getattr(thin, 'geoms', [thin]) if q.geom_type == 'Polygon'
             and max(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) >= slit_len]
    if slits:
        g = unary_union(slits); g = g.buffer(0.01, join_style=2).intersection(S.union(g).intersection(env)).simplify(0.001)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > 1e-4: fills.append(_mextrude(q, z0, z1 - z0))
    n, tc = m.face_normals, m.triangles_center
    rc = (n[:, 2] < -0.5) & (tc[:, 2] > 0.0005) & (m.triangles[:, :, 2].max(1) < floor_z)   # (sloped) recess ceilings just above the bed
    rec = unary_union([Polygon(t[:, :2]).buffer(0) for t in m.triangles[rc] if Polygon(t[:, :2]).area > 1e-9])
    nrec = 0
    if not rec.is_empty:
        g = rec.buffer(0.05, join_style=2).intersection(_sec_full(m, floor_z)).simplify(0.001)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > 1e-3: fills.append(_mextrude(q, 0.0, floor_z)); nrec += 1
    fills = [f for f in fills if f.is_volume]
    if fills: m = trimesh.boolean.union([m] + fills, engine='manifold')
    # The fills meet the old wall with micron jogs: clusters of vertices a fraction of a micron apart, jogs of a few um. After the
    # float32 STL round trip they became non-manifold edges (clean() refused the left case) and CAD viewers draw them as black
    # outlines / wavy edges. manifold3d simplify(weld_tol) welds them (topology-safe; a naive vertex merge pinches the mesh). The
    # tolerance is the smallest that removes the outlines: at 10 um long flat facets get tilted and streak.
    import manifold3d as mf
    for tol in (weld_tol, 0.001):   # the 2nd, finer pass removes the last shared-by-4 edges the first leaves at the skin refills
        me = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).simplify(tol).to_mesh()
        m = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
    print(f'  print defects closed: {len(slits)} pocket slits (z {z0}..{z1}), {nrec} floor recess patches: +{m.volume - v0:.2f} mm3')
    return m


def _poly_at(m, z):
    from shapely.geometry import Polygon
    sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    return max((Polygon(l[:, :2]) for l in sec.discrete if len(l) > 3), key=lambda p: p.area).buffer(0)


def _top_y(poly, x):
    from shapely.geometry import LineString
    g = poly.exterior.intersection(LineString([(x, 0.0), (x, 200.0)]))
    return max(p.y for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Point')


def extend_left_usb_end_to_top(m, x0=116.5, xb=121.5, z_top=WALL_TOP, overlap=1.0, bury=0.03):
    """Round 20 (user: 'the bottom part still does not line up with the top'): at the left USB end the keyplate plate + OLED hood (front edge
    y = 120.97 - 0.0398*(x-100), outer face x 144.5) stood up to 3.0 mm proud of the case (back face 117.09 -> 115.28). The hood's back wall
    can't move in (inner face 116.6 = USB-C receptacle room), so the CASE grows out to the hood keyplate's own footprint (section at keyplate
    z 0.3), z 0..WALL_TOP:
      - x >= xb: vertical prism = footprint minus the case outline at z 2 (shrunk by `overlap` so it fuses into the wall, no coincident faces);
      - x0..xb: lofted blend whose face fades the main wall's barrel waist (WALL_FACE, up to 0.64 at z 16) to the vertical USB-end face
        (smoothstep), so there is no step where it meets the main wall. At x0 (116.5) the case wall already equals footprint - barrel
        exactly; the blend starts `bury` mm UNDER that surface and rises out of it (x0 = 118.5 left a 0.06 mm 90-deg cap step = an edge line);
      - the 8 x 4 power-switch window is cut on through the thicker wall (y 112..126).
    The left USB end is then no longer a mirror of the right case: it matches its own hood (right half: keyplate/cover already flush)."""
    from shapely.geometry import box as sbox
    from shapely.geometry.polygon import orient
    kp = trimesh.load(OUT / 'sofle_v20_left_keyplate_hood_1.stl')
    fp = _poly_at(kp, 0.3)
    c2 = _poly_at(m, 2.0)
    reg = fp.intersection(sbox(xb, 90.0, 170.0, 130.0)).difference(c2.buffer(-overlap, join_style=2))
    parts = []
    for q in getattr(reg, 'geoms', [reg]):
        if q.geom_type == 'Polygon' and q.area > 0.05:
            p = trimesh.creation.extrude_polygon(orient(q, 1.0), z_top, engine='triangle'); p.merge_vertices(); parts.append(p)
    # lofted blend x0..xb: outer face y = top_y(fp, x) - d(z) * (1 - smoothstep(t)), inner face `overlap` + d(z) further in (inside the wall)
    xs = np.linspace(x0, xb + 0.2, 53)                     # 0.2 into the prism so the two overlap
    zs = np.unique(np.concatenate([np.linspace(0.0, z_top, 105), [z for z in WALL_FACE[0] if z < z_top]]))
    ty = np.array([_top_y(fp, x) for x in xs])
    t = np.clip((xs - x0) / (xb - x0), 0.0, 1.0); s = t * t * (3.0 - 2.0 * t)
    d = np.interp(zs, *WALL_FACE, left=0.0)
    nx, nz = len(xs), len(zs)
    outer = np.array([[xs[i], ty[i] - (d[j] + bury) * (1.0 - s[i]), zs[j]] for j in range(nz) for i in range(nx)])
    inner = np.array([[xs[i], ty[i] - d[j] - overlap - 0.4, zs[j]] for j in range(nz) for i in range(nx)])
    V = np.vstack([outer, inner]); off = nx * nz; F = []
    idx = lambda i, j: j * nx + i
    for j in range(nz - 1):
        for i in range(nx - 1):
            a, b, c, e = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            F += [[a, b, c], [a, c, e]]                                  # outer (+y)
            F += [[off + a, off + c, off + b], [off + a, off + e, off + c]]  # inner (-y)
    for j in range(nz - 1):                                              # x0 and x1 caps
        for i, sgn in ((0, -1), (nx - 1, 1)):
            a, e = idx(i, j), idx(i, j + 1)
            F += [[a, off + e, off + a], [a, e, off + e]] if sgn < 0 else [[a, off + a, off + e], [a, off + e, e]]
    for i in range(nx - 1):                                              # bottom and top caps
        for j, sgn in ((0, -1), (nz - 1, 1)):
            a, b = idx(i, j), idx(i + 1, j)
            F += [[a, off + a, off + b], [a, off + b, b]] if sgn < 0 else [[a, off + b, off + a], [a, b, off + b]]
    w = trimesh.Trimesh(V, np.array(F), process=True)
    if w.volume < 0: w.invert()
    assert w.is_watertight and w.volume > 0, 'blend wedge not a closed solid'
    parts.append(w)
    v0 = m.volume
    m = trimesh.boolean.union([m] + parts, engine='manifold')
    # power-switch cutout through the thicker wall: Round 26 = same width as the left port window (x LEFT_PORT_X -+ (4.5 + margin)), open slot, y 112..126
    import usb_geom as U
    cx = LEFT_PORT_X
    wp = sbox(cx - 4.5 - LEFT_WIN_M[0] + U.SW_R, U.SW_Z0 + U.SW_R, cx + 4.5 + LEFT_WIN_M[0] - U.SW_R, U.SW_Z1 - U.SW_R).buffer(U.SW_R, 24)
    sw = trimesh.creation.extrude_polygon(orient(wp, 1.0), 14.0, engine='triangle')
    sw.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); sw.apply_translation((0, 126.0, 0)); sw.merge_vertices()
    m = trimesh.boolean.difference([m, sw], engine='manifold')
    print(f'  left USB end extended to the hood footprint: +{m.volume - v0:.0f} mm3 (prism {len(parts) - 1} piece(s) + blend x {x0}..{xb}), switch window recut x {cx:.2f}')
    return m


def trim_left_usb_foot(m, z_ref=7.8, z_top=7.7, zone=(-5.0, -5.0, 160.0, 130.0), buf=0.0):
    """Round 19 (user: 'the bottom of the left side does not line up with the upper part'): on the LEFT half flush_bottom() extruded a
    z 7.6 outline that is flat at y 117.16 across the USB end, while the wall above slopes 117.09 -> 116.30 (115.28 at the outer corner),
    so the foot stuck out up to 1.02 mm (x 123.9..144.1). Cut everything below z_top that lies outside the case's own wall outline at z_ref
    (the vertical part of the wall, just above the flush_bottom fill top 7.6), all round: a USB-end-only box left a visible 0.06 mm step
    where the box ended, and a z 8.2 reference (wall already leaning in, barrel profile) left non-manifold slivers. buf MUST stay 0.0:
    buf 0.003 left a 3 um horizontal strip at z 7.7 that SolidCraft draws as an edge line with a 'rounded shoulder' (user: 'still not
    lined up'). With 0.0 the foot faces are coplanar with the wall above (one clean face, like the right case); the STL round trip then
    has 22 shared-by-4 edges (was 6), still one watertight body, SolidCraft 'closed', Bambu slices with no warnings.
    Result: the USB end is exactly the mirror of the right case; elsewhere the foot only loses what stood proud of the wall at z 7.8."""
    from shapely.geometry import Polygon, box as sbox
    sec = m.section(plane_origin=[0, 0, z_ref], plane_normal=[0, 0, 1])
    outer = max((Polygon(l[:, :2]) for l in sec.discrete if len(l) > 3), key=lambda p: p.area).buffer(buf, join_style=2)
    # same morphological closing as flush_bottom(): the raw z 7.8 outline carries hairline slits (e.g. x 0.025, y 96.0) which this cut
    # would re-open as vertical cracks z 0..7.7 (the black seam line on the left wall); straight edges are unchanged by a closing
    outer = outer.buffer(0.05, resolution=16).buffer(-0.05, resolution=16)
    region = sbox(*zone).difference(outer)
    parts = [p for p in getattr(region, 'geoms', [region]) if p.geom_type == 'Polygon' and p.area > 1e-3]
    cutters = []
    for p in parts:
        c = trimesh.creation.extrude_polygon(p, z_top + 1.0); c.apply_translation((0, 0, -1.0)); cutters.append(c)
    v0 = m.volume
    m = trimesh.boolean.difference([m] + cutters, engine='manifold')
    print(f'  left foot trimmed to the z {z_ref} wall outline: {v0 - m.volume:.1f} mm3 removed')
    return m


MIRROR_X = 182.42            # left x = MIRROR_X - right x (left slot 122.21..139.21 = right slot 43.21..60.21; U1 129.43 + 52.99 = 182.42)
LEFT_PORT_Z = (23.15, 26.45) # user round 5: "a little bit higher" (+1.0). Was (22.15, 25.45) MEASURED (user's end-view photos): the left USB-C is MID-MOUNT, straddling the controller board (board PCB+5.5..7.1) -> PCB+4.65..7.95. (24.62..27.92 was too high, 20.9..24.1 too low)
LEFT_PORT_X = 130.9          # round 14 (user screenshot from OUTSIDE the USB end): 'right' there = -x (toward the keys). Round 13 went +x by mistake (132.9); now 1 mm toward the keys from round 9. Round 9 (user): cutout 3 mm to the right (+x, away from the keys). Was 128.9
LEFT_WIN_M = (2.205, 1.43, 1.69)   # round 12 (user): 15% bigger on the sides + top (11.66 x 5.06 -> 13.41 wide, top +0.76) and bottom edge 0.5 lower -> 13.41 x 6.42. (margin x each side, z bottom, z top). Round 9 (user): cutout 10% bigger: 10.6 x 4.6 -> 11.66 x 5.06 (margin x / z each side around the 9.0 x 3.2 port)
LEFT_WALL_H = 8.8            # keyplate-local height of the left USB end wall/blocks (case z 29.52, 0.9 over the port window top)


def _mirror_x(m):
    m = m.copy(); v = m.vertices.copy(); v[:, 0] = MIRROR_X - v[:, 0]; m.vertices = v; m.invert(); return m


class _LeftPort:
    """usb_geom window_cutter() reads PLUG_Z0/Z1 at call time: swap in the left port z while building (geometry is built in RIGHT coords, then mirrored)."""
    def __enter__(self):
        import usb_geom; self.u = usb_geom; self.old = (usb_geom.PLUG_Z0, usb_geom.PLUG_Z1, usb_geom.PLUG_X0, usb_geom.PLUG_X1, usb_geom.WIN_MX, usb_geom.WIN_MZ0, usb_geom.WIN_MZ1)
        xr = MIRROR_X - LEFT_PORT_X   # built in RIGHT coords, then mirrored
        usb_geom.PLUG_Z0, usb_geom.PLUG_Z1 = LEFT_PORT_Z; usb_geom.PLUG_X0, usb_geom.PLUG_X1, usb_geom.WIN_MX = xr - 4.5, xr + 4.5, LEFT_WIN_M[0]; usb_geom.WIN_MZ0, usb_geom.WIN_MZ1 = LEFT_WIN_M[1], LEFT_WIN_M[2]; return usb_geom
    def __exit__(self, *a): self.u.PLUG_Z0, self.u.PLUG_Z1, self.u.PLUG_X0, self.u.PLUG_X1, self.u.WIN_MX, self.u.WIN_MZ0, self.u.WIN_MZ1 = self.old


def close_left_usb_end_case(m):
    """Mirror of the right case USB end: 1.5 mm back wall across the slot (z 13.0..20.71) with the 8 x 4 power-switch window; the USB-C window itself is in the keyplate wall."""
    with _LeftPort() as U:
        sw = U.slot_wall(U.LIP_Z - 0.7, 20.71)
        sw = trimesh.boolean.difference([sw, U.window_cutter(0.0), U.switch_cutter()], engine='manifold')
    print('  left case: USB end closed (mirror of the right), switch window x', round(MIRROR_X - U.UX, 2))
    return trimesh.boolean.union([m, _mirror_x(sw)], engine='manifold')


def close_left_usb_end_keyplate(k, rim_h=LEFT_WALL_H):
    """Mirror of the right keyplate USB end: blocks over the case lump / case wall and the back wall across the slot (plate underside .. rim_h) with a port window."""
    from shapely.geometry import box as sbox
    from shapely.geometry.polygon import orient
    with _LeftPort() as U:
        ext = U.extension_outline(); blocks = []
        for x0, x1 in ((U.XL - 0.5, U.SLOT_X0), (U.SLOT_X1, U.XR + 0.5)):
            reg = ext.intersection(sbox(x0, 114.0, x1, 130.0))
            for q in getattr(reg, 'geoms', [reg]):
                if q.geom_type == 'Polygon' and q.area > 1.0:
                    bl = trimesh.creation.extrude_polygon(orient(q, 1.0), rim_h, engine='triangle'); bl.merge_vertices(); blocks.append(bl)
        blocks.append(trimesh.boolean.difference([U.slot_wall(0.0, rim_h, y_back=114.6), U.window_cutter(U.RIM_BOT_Z)], engine='manifold'))
    kb = _mirror_x(trimesh.boolean.union(blocks, engine='manifold'))
    print(f'  left keyplate: USB end closed (mirror of the right), wall h {rim_h}, port window case z {LEFT_PORT_Z[0] - LEFT_WIN_M[1]:.2f}..{LEFT_PORT_Z[1] + LEFT_WIN_M[2]:.2f}, x {LEFT_PORT_X - 4.5 - LEFT_WIN_M[0]:.2f}..{LEFT_PORT_X + 4.5 + LEFT_WIN_M[0]:.2f}')
    return trimesh.boolean.union([k, kb], engine='manifold')


def deepen_recess(k, z_from, z_to, min_area=0.5):
    """Raise the ceiling of a shallow bottom-face recess from z_from to z_to so it lands on a 0.2 mm layer boundary
    (a 0.3 / 0.5 mm recess makes the slicer insert 0.1 mm layers and print a floating first layer)."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    dn = (k.face_normals[:, 2] < -0.99) & (abs(k.triangles_center[:, 2] - z_from) < 0.02)
    g = unary_union([Polygon(t[:, :2]).buffer(0) for t in k.triangles[dn] if Polygon(t[:, :2]).area > 1e-9]).buffer(0)
    cutters = []
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.area > min_area:
            c = trimesh.creation.extrude_polygon(q.buffer(0.003), z_to - z_from + 0.05); c.apply_translation((0, 0, z_from - 0.05)); cutters.append(c)
    print(f'  recess {z_from}->{z_to}: {len(cutters)} blobs, area {g.area:.0f} mm2')
    if not cutters: return k
    return trimesh.boolean.difference([k, trimesh.boolean.union(cutters, engine='manifold')], engine='manifold')


CORNER_POCKETS = [(57.8, 37.7), (57.8, 109.7)]   # right keyplate: old V9 cover-post seats (r 3.7 pockets in the rim corners)

def fill_corner_pockets(k, rim_top):
    """The right rim corners at x 57.8 had round seats for the V9 cover posts. The V14 cover has its posts at the
    screw holes instead, so these seats are orphans: they cut the corner ears down to a hairline crescent (the 'slit').
    Fill each with the ear footprint (z 5.0 section) inside r 4.3, from z 5.2 up to the rim top."""
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    sec = k.section(plane_origin=[0, 0, 5.0], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
    g = unary_union([Polygon(q.exterior.coords, [i.coords for i in q.interiors]) for q in pl.polygons_full])
    g = affine_transform(g, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
    fills = []
    for cx, cy in CORNER_POCKETS[:1]:
        reg = g.intersection(Point(cx, cy).buffer(4.3, 96))
        for q in getattr(reg, 'geoms', [reg]):
            if q.geom_type == 'Polygon' and q.area > 1.0:
                f = trimesh.creation.extrude_polygon(q, rim_top - 5.2); f.apply_translation((0, 0, 5.2)); fills.append(f)
    # top-right corner: the rim there is a flange hanging off the plate (underside z 5.6), so no z 5.0 footprint exists.
    # Rebuild its ear as disk(r 3.9) intersected with the two bars (top bar y 107.0..114.2, right bar x 55.8..61.7).
    from shapely.geometry import box as sbox
    cx, cy = CORNER_POCKETS[1]
    ear = Point(cx, cy).buffer(3.9, 96).intersection(unary_union([sbox(0, 107.0, 61.7, 114.2), sbox(55.8, 100, 61.7, 114.2)]))
    f = trimesh.creation.extrude_polygon(ear, rim_top - 5.4); f.apply_translation((0, 0, 5.4)); fills.append(f)
    print(f'  corner pockets filled: {len(fills)}')
    k = trimesh.boolean.union([k] + fills, engine='manifold') if fills else k
    # the ear arcs stuck out 0.4-0.7 mm past the straight right bar edge (x 61.0): trim them flush
    trims = []
    for y0, y1 in ((32.0, 42.0), (104.0, 116.0)):
        t = trimesh.creation.box(extents=(2.0, y1 - y0, rim_top + 1.0 - 1.8)); t.apply_translation((62.0, (y0 + y1) / 2, 1.8 + (rim_top + 1.0 - 1.8) / 2))
        trims.append(t)   # trimmed only above the plate (z > 1.8)
    for t in trims: k = trimesh.boolean.difference([k, t], engine='manifold')
    return k


RIM_POCKETS_OLD = [(2.6, 37.7), (2.6, 109.7), (30.5, 36.7), (30.5, 110.7)]      # cover-post seats in the right keyplate rim
RIM_POCKET_R_OLD, RIM_POCKET_R = 3.75, 2.75      # old r 3.55 pockets bit through the 7.2 mm bars (0.05-0.15 mm skin) and the rounded corners

def rebuild_rim_pockets(k, rim_top):
    """Fill the four rim pockets/bores inside the rim's own outline (z 5.0 footprint) and recut them smaller. The two corner axes move from
    x 2.6 to x 3.6 (same move as the case channel) so nothing breaks out through the rim edge any more."""
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    sec = k.section(plane_origin=[0, 0, 5.0], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
    env = unary_union([Polygon(q.exterior) for q in pl.polygons_full])
    env = affine_transform(env, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
    fills = []
    # V20: the left corners also carry the older V9 pocket (centre x 3.2, r 3.55) which the x 2.6 fill does not cover on its right side:
    # a hairline crescent stayed open there and the wider d5.8 pocket nearly touches it. Fill around both centres.
    fill_centres = RIM_POCKETS_OLD + [(3.2, cy) for cx, cy in RIM_POCKETS_OLD if cx < 10]
    for cx, cy in fill_centres:
        corner = cx < 10
        for r, z0, z1 in ((RIM_POCKET_R_OLD, 5.4, rim_top), (2.3, 0.0, 5.5) if corner else (None, 0, 0)):
            if r is None: continue
            reg = env.intersection(Point(cx, cy).buffer(r, 96))
            for q in getattr(reg, 'geoms', [reg]):
                if q.geom_type == 'Polygon' and q.area > 0.5:
                    f = trimesh.creation.extrude_polygon(q, z1 - z0); f.apply_translation((0, 0, z0)); fills.append(f)
    # V20: the wider d5.8 pockets leave only ~0.2 mm skin at the rim's INSIDE corner (slit + lip ring). Fill that concave corner with a
    # R2.4 fillet (morphological closing of the rim outline), z 5.4..rim top, so the wall around each corner pocket is >= ~1 mm.
    from shapely.geometry import MultiPolygon
    closed = env.buffer(2.4, 64).buffer(-2.4, 64)
    for cx, cy in RIM_POCKETS_OLD:
        if cx >= 10: continue
        reg = closed.difference(env).intersection(Point(cx, cy).buffer(6.5, 96))
        for q in getattr(reg, 'geoms', [reg]):
            if q.geom_type == 'Polygon' and q.area > 0.3:
                f = trimesh.creation.extrude_polygon(q, rim_top - 5.4); f.apply_translation((0, 0, 5.4)); fills.append(f)
    print(f'  rim pocket fills: {len(fills)}')
    for f in fills: k = trimesh.boolean.union([k, f], engine='manifold')
    for cx, cy in RIM_POCKETS_OLD:
        nx = CORNER_X_NEW if cx < 10 else cx
        k = trimesh.boolean.difference([k, cyl(nx, cy, RIM_POCKET_R, 5.5, rim_top + 0.5)], engine='manifold')
        if cx < 10:
            k = trimesh.boolean.difference([k, cyl(nx, cy, 2.25, -0.5, 3.5)], engine='manifold')
            k = trimesh.boolean.difference([k, cyl(nx, cy, 1.15, 3.4, 5.6)], engine='manifold')
    return k


def trim_rim_to_cover(k, rim_top):
    """The rim corner ears stuck 0.2-0.5 mm past the cover skirt's rounded corner (a light sliver and small jogs in the seam). Cut the rim
    (z > plate top) to the cover's own outline so cover and rim share one flush edge."""
    from shapely.geometry import Polygon, box as sbox
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    cov = trimesh.load(OUT / 'sofle_v20_right_trackpad_cover.stl')
    sec = cov.section(plane_origin=[0, 0, 30.5], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
    outline = unary_union([Polygon(q.exterior) for q in pl.polygons_full])
    outline = affine_transform(outline, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
    region = sbox(-3.0, 30.0, 64.0, 118.0).difference(outline)
    n = 0
    for q in getattr(region, 'geoms', [region]):
        if q.geom_type == 'Polygon' and q.area > 0.01:
            c = trimesh.creation.extrude_polygon(q, rim_top + 1.0 - 3.0); c.apply_translation((0, 0, 3.0))
            k = trimesh.boolean.difference([k, c], engine='manifold'); n += 1
    print(f'  rim trimmed to cover outline with {n} cutters; outline bounds {np.round(outline.bounds, 2).tolist()}')
    return k



def grow_controller_side(k, rim_top):
    """V20: the controller board (pad rows x 44.17 / 60.71, board edge ~61.98) overlapped the plate edge and rim bar at x 61.0.
    1. Cut the plate edge of the controller notch from x 61.0 out to 61.0 + SHIFT (notch lower edge stays y 81.0).
    2. Grow the rim by the strip between x 60.0 and the new cover outline: flange z 5.5..rim_top, plus a wall z 1.7..5.6 for y 41..81
       where the old wall already stood on the plate. Cover and rim keep one flush outline."""
    from shapely.geometry import Polygon, box as sbox
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    cov = trimesh.load(OUT / 'sofle_v20_right_trackpad_cover.stl')
    assert abs(cov.bounds[1][0] - (60.96 + SHIFT)) < 0.02, 'cover not built with the same SHIFT'
    sec = cov.section(plane_origin=[0, 0, 30.5], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
    outline = unary_union([Polygon(q.exterior) for q in pl.polygons_full])
    outline = affine_transform(outline, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
    strip = outline.intersection(sbox(STRETCH_X0, 30.0, 70.0, 114.3))   # starts where the cover stretch starts: new outline contains the old one from here, so no step in the corner arc
    NOTCH_Y1 = 114.6   # leave the plate tab above the cover edge (y 114.6..121.7) with its own rounded corner
    cut = trimesh.creation.box(extents=(PLATE_EDGE - 61.0 + 0.01, NOTCH_Y1 - NOTCH_Y0, 3.0)); cut.apply_translation(((61.0 - 0.01 + PLATE_EDGE) / 2, (NOTCH_Y0 + NOTCH_Y1) / 2, 0.45))   # z -1.05..1.95
    adds = []
    for q in getattr(strip, 'geoms', [strip]):
        if q.geom_type != 'Polygon' or q.area < 0.5: continue
        f = trimesh.creation.extrude_polygon(q, rim_top - 5.5); f.apply_translation((0, 0, 5.5)); adds.append(f)
        wall = q.intersection(sbox(STRETCH_X0, 30.0, 70.0, NOTCH_Y0))   # V20: from the cover's lower edge (was y 41, left the rounded bottom-right corner hanging)   # solid below y 81 only; NO side wall beside the notch (rejected), flange overhangs the controller notch
        for w in getattr(wall, 'geoms', [wall]):
            if w.geom_type == 'Polygon' and w.area > 0.5:
                g = trimesh.creation.extrude_polygon(w, 5.6 - 1.7); g.apply_translation((0, 0, 1.7)); adds.append(g)
    k = trimesh.boolean.difference([k, cut], engine='manifold')
    k = trimesh.boolean.union([k] + adds, engine='manifold')
    # V20 USB end: rim blocks on both sides of the USB-C slot (over the case lump x 38.6..43.2 and the case right wall x 60.2..63.4), plate to rim top,
    # outline = the cover extension outline (usb_geom), so rim, cover and case pocket share one flush edge. The slot itself (x 43.21..60.21) stays open for the cap.
    import usb_geom
    ext = usb_geom.extension_outline()
    blocks = []
    for x0, x1 in ((usb_geom.XL - 0.5, usb_geom.SLOT_X0), (usb_geom.SLOT_X1, usb_geom.XR + 0.5)):
        reg = ext.intersection(sbox(x0, 114.0, x1, 130.0))
        for q in getattr(reg, 'geoms', [reg]):
            if q.geom_type == 'Polygon' and q.area > 1.0:
                from shapely.geometry.polygon import orient
                bl = trimesh.creation.extrude_polygon(orient(q, 1.0), rim_top, engine='triangle'); bl.merge_vertices(); blocks.append(bl)
    keep_out = []   # controller board and plug envelopes (keyplate local z = case z - 20.72), grown 0.25
    for (x0, x1, y0, y1, z0, z1) in ((42.9, 61.98, 81.31, 114.32, 17.52, 25.82), (usb_geom.PLUG_X0, usb_geom.PLUG_X1, 114.62, 135.0, usb_geom.PLUG_Z0, usb_geom.PLUG_Z1)):
        g = 0.25; bx = trimesh.creation.box(extents=(x1 - x0 + 2 * g, y1 - y0 + 2 * g, z1 - z0 + 2 * g)); bx.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - usb_geom.RIM_BOT_Z)); keep_out.append(bx)
    # USB back wall across the slot (upper half; the case carries the lower half). Solid from the plate edge (y 114.6) to the front, plate to rim top, port-size window.
    sw = trimesh.boolean.difference([usb_geom.slot_wall(0.0, rim_top, y_back=114.6), usb_geom.window_cutter(usb_geom.RIM_BOT_Z)], engine='manifold')
    blocks.append(sw)
    kb = trimesh.boolean.union(blocks, engine='manifold') if len(blocks) > 1 else blocks[0]
    kb = trimesh.boolean.difference([kb] + keep_out, engine='manifold')
    k = trimesh.boolean.union([k, kb], engine='manifold')
    print(f'  V20 USB end: {len(blocks)} rim blocks (incl. USB wall), volume {kb.volume:.0f} mm3')
    print(f'  V20 controller side: notch edge x 61.0 -> {PLATE_EDGE}, rim/cover edge -> {60.96 + SHIFT:.2f}, {len(adds)} rim/wall add-ons, strip area {strip.area:.0f} mm2')
    return k


def redesign_left_knob_and_gaps(k):
    """Redesign the left keyplate top-left area:
    1. Soften the harsh rectangular encoder knob base with 2.5 mm rounded corners and a 0.7 mm 45-deg chamfered rim.
    2. Fill the ugly horizontal slit (y 53.5..71.3, x 119.5..144.5) solid with 1.8 mm plate material.
    3. Fill the two orphan OLED standoff screw holes at (140.43, 68.2) and (140.43, 107.2).
    4. Add smooth 2.0 mm fillets to the inside corners of the MCU cutout (119.93, 71.25) and (138.73, 71.25).
    """
    from shapely.geometry import box as sbox, Point
    cx, cy = 130.4214, 46.8099
    w, h = 19.0, 16.0
    r = 2.5

    # 1. Round the 4 outer vertical corners of the encoder base
    sharp_box = sbox(cx - w/2 - 0.2, cy - h/2 - 0.2, cx + w/2 + 0.2, cy + h/2 + 0.2)
    inset = sbox(cx - w/2 + r, cy - h/2 + r, cx + w/2 - r, cy + h/2 - r)
    rounded_poly = inset.buffer(r, resolution=32)
    corner_diff = sharp_box.difference(rounded_poly)
    corner_cutter = trimesh.creation.extrude_polygon(corner_diff, 5.0)
    corner_cutter.apply_translation((0, 0, 1.7))

    # Chamfer the top rim (0.7 mm chamfer from z=5.8 to 6.5)
    chamfer_slices = []
    n_steps = 7
    for i in range(n_steps):
        z_bot = 5.8 + i * (0.7 / n_steps)
        z_thick = 0.7 / n_steps + 0.01
        inset_dist = (i + 1) * (0.7 / n_steps)
        inset_box = sbox(cx - w/2 + r + inset_dist, cy - h/2 + r + inset_dist,
                         cx + w/2 - r - inset_dist, cy + h/2 - r - inset_dist)
        keep_poly = inset_box.buffer(r, resolution=32)
        cut_poly = sharp_box.difference(keep_poly)
        sl = trimesh.creation.extrude_polygon(cut_poly, z_thick)
        sl.apply_translation((0, 0, z_bot))
        chamfer_slices.append(sl)
    chamfer_cutter = trimesh.boolean.union(chamfer_slices, engine='manifold')

    # 2. Fill the slit between knob base and MCU frame (with overlap into adjacent walls)
    slit_fill = trimesh.creation.box(extents=(144.5 - 119.5, 71.3 - 53.5, 1.8))
    slit_fill.apply_translation(((119.5 + 144.5) / 2, (53.5 + 71.3) / 2, 0.9))

    # 3. Fill the two orphan OLED standoff screw holes
    h1 = trimesh.creation.cylinder(radius=1.8, height=1.8)
    h1.apply_translation((140.43, 68.2, 0.9))
    h2 = trimesh.creation.cylinder(radius=1.8, height=1.8)
    h2.apply_translation((140.43, 107.2, 0.9))

    # 4. Add fillets to inside corners of MCU cutout with overlap
    def fillet_corner(cx, cy, qx, qy, r, ov=0.2):
        x0, x1 = sorted([cx - qx * ov, cx + qx * r])
        y0, y1 = sorted([cy - qy * ov, cy + qy * r])
        box_2d = sbox(x0, y0, x1, y1)
        center = Point(cx + qx * r, cy + qy * r)
        circle = center.buffer(r, resolution=32)
        fillet = box_2d.difference(circle)
        return trimesh.creation.extrude_polygon(fillet, 1.8)

    f1 = fillet_corner(119.93, 71.25, 1, 1, 2.0, ov=0.2)
    f2 = fillet_corner(138.73, 71.25, -1, 1, 2.0, ov=0.2)

    # Apply operations
    k = trimesh.boolean.difference([k, corner_cutter, chamfer_cutter], engine='manifold')
    k = trimesh.boolean.union([k, slit_fill, h1, h2, f1, f2], engine='manifold')
    print('  left keyplate: softened knob base, filled horizontal slit and orphan standoff holes')
    return k


def round_top_prism(poly, z0, z1, r=1.0, step=0.2):
    """Prism z0..z1 whose top outer edge is rounded with radius r, built as 0.2 mm layer steps (= print layers) inset along a quarter circle."""
    import math
    from shapely.geometry.polygon import orient
    def ext(p, a, b):
        ms = [trimesh.creation.extrude_polygon(orient(q, 1.0), b - a, engine='triangle') for q in getattr(p, 'geoms', [p]) if q.geom_type == 'Polygon' and q.area > 0.05]
        for m in ms: m.apply_translation((0, 0, a))
        return ms
    parts = ext(poly, z0, z1 - r + 1e-3); n = int(round(r / step))
    for i in range(n):
        h = (i + 0.5) * step; d = r - math.sqrt(r * r - h * h)
        parts += ext(poly.buffer(-d, join_style=1, resolution=32), z1 - r + i * step, z1 - r + (i + 1) * step + (1e-3 if i < n - 1 else 0))
    return trimesh.boolean.union(parts, engine='manifold')


KNOB_COVER_H, KNOB_COVER_T, KNOB_HOLE_D = 4.0, 1.6, 8.0   # round 6 (user): closed cover 4 mm above the plate over the encoder window, round hole for the M7 bushing / shaft


def lower_knob_platform(k, plate_top=1.8, win=(12.0 + 0.8, 11.6 + 0.8)):
    """Left encoder pad: was 6.5 tall (4.7 above the plate), then 4.15 (ceiling over the encoder body). User: "very very low". The knob can never sit lower than a
    ceiling over the body, so the pad is GONE: everything above the plate is cut, the hollow under the old pad is filled back to the plate (z 0..1.8) and only a
    12.8 x 12.4 window (encoder body 12.0 x 11.6 per clearance.py + 0.4 each way) lets the body come through. Body top = keyplate z 3.3, i.e. 1.5 above the plate."""
    from shapely.geometry import box as sbox
    cx, cy = 130.427, 47.245          # encoder centre from the PCB data (clearance.T('left', 100.0, 104.5)); the old V13 pad was 0.43 mm off in y
    def rr(x0, y0, x1, y1, r): return sbox(x0, y0, x1, y1).buffer(-r, join_style=1).buffer(r, join_style=1, resolution=32)
    cut = trimesh.creation.box(extents=(26.0, 22.0, 6.0)); cut.apply_translation((130.0, 47.0, plate_top + 3.0))
    fill = trimesh.creation.extrude_polygon(rr(120.9, 38.8, 139.9, 55.6, 2.5), plate_top, engine='triangle')
    k = trimesh.boolean.union([trimesh.boolean.difference([k, cut], engine='manifold'), fill], engine='manifold')
    w = trimesh.creation.extrude_polygon(rr(cx - win[0] / 2, cy - win[1] / 2, cx + win[0] / 2, cy + win[1] / 2, 1.0), plate_top + 2.0, engine='triangle'); w.apply_translation((0, 0, -1.0))
    k = trimesh.boolean.difference([k, w], engine='manifold')
    # round 6: cover over the window (footprint = the old pad seam ring, 19 x 16.8 r 2.5), top plate + 4.0, 1.6 thick (underside 0.9 above the body top), d8 hole
    zt = plate_top + KNOB_COVER_H; zu = zt - KNOB_COVER_T
    cov = round_top_prism(rr(120.9, 38.8, 139.9, 55.6, 2.5), plate_top - 0.3, zt, 1.0)
    cav = trimesh.creation.extrude_polygon(rr(cx - win[0] / 2, cy - win[1] / 2, cx + win[0] / 2, cy + win[1] / 2, 1.0), zu + 1.0, engine='triangle'); cav.apply_translation((0, 0, -1.0))
    hole = trimesh.creation.cylinder(radius=KNOB_HOLE_D / 2, height=20.0, sections=96); hole.apply_translation((cx, cy, 0.0))
    k = trimesh.boolean.difference([trimesh.boolean.union([k, cov], engine='manifold'), cav, hole], engine='manifold')
    print(f'  left keyplate: knob cover top {zt:.1f} (plate +{KNOB_COVER_H}), underside {zu:.1f}, hole d{KNOB_HOLE_D}')
    print(f'  left keyplate: knob pad removed, plate-level with a {win[0]:.1f} x {win[1]:.1f} encoder window (body top 1.5 above the plate)')
    return k


def build_keyplate(side):
    """V13 keyplate minus its 5 spigots, dropped so the flat plate underside is z=0 (prints on the bed, no supports).
    In the assembly it sits at z = PIN_TOP (20.72)."""
    k = trimesh.load(SRC / f'sofle_v13_onepiece_{side}_keyplate.stl')
    cutter = trimesh.creation.box(extents=(400, 400, KEYPLATE_UNDERSIDE + 2.0))
    cutter.apply_translation((100, 60, (KEYPLATE_UNDERSIDE - 2.0) / 2))      # z -2 .. 4.80
    k = trimesh.boolean.difference([k, cutter], engine='manifold')
    k.apply_translation((0, 0, -k.bounds[0][2]))
    # left: the pad over the encoder is a ceiling over the encoder body, must stay open (clearance.py FAIL if filled)
    # fill_under_ledges() is intentionally NOT applied: the ledges are only 0.8-1.7 mm above the plate (tiny arcs), and
    # filling under them left hairline fins/slits at the cover-rim screw bosses. Kept for reference.
    if side == 'left':
        k = redesign_left_knob_and_gaps(k)
        k = lower_knob_platform(k)
        k = close_left_usb_end_keyplate(k)
    elif side == 'right':
        k = fill_corner_pockets(k, k.bounds[1][2])
        k = rebuild_rim_pockets(k, k.bounds[1][2])
        k = trim_rim_to_cover(k, k.bounds[1][2])
        k = grow_controller_side(k, k.bounds[1][2])
    return deepen_recess(k, 0.30, 0.40)      # switch-body relief rings: 0.4 = two clean 0.2 layers


def fill_under_ledges(k, plate_top=1.8):
    """Under every ledge/pad that hangs above the plate but still lies over the plate, grow a solid column down to
    the plate top, so it prints without support. Ledges overhanging past the plate edge are reported, not filled."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    sec = k.section(plane_origin=[0, 0, 0.9], plane_normal=[0, 0, 1]); pl, T = sec.to_2D()
    plate = unary_union([Polygon(q.exterior.coords, [i.coords for i in q.interiors]) for q in pl.polygons_full])
    plate = affine_transform(plate, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]).buffer(0)
    dn = (k.face_normals[:, 2] < -0.99) & (k.triangles_center[:, 2] > plate_top + 0.1)
    cols, left_out = [], 0.0
    zs = np.round(k.triangles_center[dn, 2], 2); tri = k.triangles[dn]
    for z in np.unique(zs):
        g = unary_union([Polygon(t[:, :2]).buffer(0) for t in tri[zs == z] if Polygon(t[:, :2]).area > 1e-9]).buffer(0)
        ins = g.buffer(0.02).intersection(plate.buffer(0.02))   # slightly oversize: shrinking left 0.03 mm slits against the walls
        left_out += g.area - ins.area
        for q in getattr(ins, 'geoms', [ins]):
            if q.area > 0.5 and q.geom_type == 'Polygon':
                c = trimesh.creation.extrude_polygon(q, z + 0.4 - 0.9); c.apply_translation((0, 0, 0.9)); cols.append(c)
    print(f'  ledge columns: {len(cols)}, overhang left outside plate edge: {left_out:.0f} mm2')
    return trimesh.boolean.union([k] + cols, engine='manifold') if cols else k

def _roundtrip(m, snap):
    import io
    c = trimesh.Trimesh(np.round(m.vertices, 3) if snap else m.vertices, m.faces, process=bool(snap))
    if snap: c.update_faces(c.nondegenerate_faces()); c.remove_unreferenced_vertices()
    c = trimesh.load(io.BytesIO(c.export(file_type='stl')), file_type='stl')   # what the slicer will read
    parts = sorted(c.split(only_watertight=False), key=lambda q: -abs(q.volume))
    if len(parts) > 1 and not all(abs(q.volume) < 1.0 for q in parts[1:]): return None   # a real second body
    return parts[0] if parts[0].is_watertight else None

def clean(m):
    """Return a mesh that is still one watertight body after the float32 STL round trip (as-is, else snapped to
    1 um with stray < 1 mm3 slivers dropped). Raises instead of silently exporting a broken mesh."""
    for snap in (False, True):
        c = _roundtrip(m, snap)
        if c is not None: return c
    raise RuntimeError('clean(): no watertight single-body mesh after STL round trip')

def report(name, m):
    b = m.bounds
    print(f'{name}: watertight={m.is_watertight} vol={m.volume/1000:.2f} cm3 '
          f'bbox=({b[1][0]-b[0][0]:.2f} x {b[1][1]-b[0][1]:.2f} x {b[1][2]-b[0][2]:.2f}) min={np.round(b[0],3).tolist()}')

if __name__ == '__main__':
    for side in ('left', 'right'):
        c = clean(build_case(side)); c.export(OUT / f'sofle_v20_onepiece_{side}_case.stl'); report(f'{side} case', c)
        k = clean(build_keyplate(side)); k.export(OUT / f'sofle_v20_onepiece_{side}_keyplate.stl'); report(f'{side} keyplate', k)
    shutil.copy(SRC / 'sofle_v9_right_trackpad_cover_1p0.stl', OUT / 'sofle_v9_right_trackpad_cover_1p0.stl')
    print('V20 build complete! Keyplate z offset in case =', PIN_TOP)
