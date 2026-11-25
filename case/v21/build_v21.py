"""Sofle V21 - slim wrap-around case, full parametric rebuild (no V20 mesh patches).

Parts per half: one-piece case, keyplate (left: + OLED/controller hood + knob cover), right: trackpad cover; plus loose
plate spacer rings. Case frame = V20 case frame (z = desk), so every V20 XY position carries over; everything above the
PCB is V20 z + DZ (-6.47).

Run:  python build_v21.py            (writes one-piece/*.stl and prints a report)
"""
import math, os, sys, json
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'v12' / 'fit-check'))
from params import *            # noqa
import geom as G
from pcbgeo import outline as PCB_OUTLINE, Tgeom, T, M

OUT = HERE / 'one-piece'; OUT.mkdir(exist_ok=True)
V20 = HERE.parent / 'v20' / 'one-piece'
SOCKET_POLY = [(1.54, -6.76), (-0.9, -4.87), (-5.6, -4.87), (-7.89, -3.39), (-7.89, -1.7), (-6.1, -0.85), (-0.5, -0.85),
               (-0.49, -3.66), (2.82, -0.85), (6.65, -4.24), (6.65, -5.93), (4.81, -6.76)]
REPORT = {}


# ------------------------------------------------------------------------------------------------ PCB-derived data
def keys(side):
    out = []
    for r, m in M.items():
        if not r.startswith('SW') or r == 'SW25': continue
        cx, cy = T(side, m['x'], m['y'])
        ang = m['rot'] if side == 'right' else -m['rot']      # verified against the V20 plate holes in check_v21.py
        out.append((r, cx, cy, ang))
    return out


def rsq(cx, cy, w, ang):
    return affinity.rotate(sbox(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2), ang, origin=(cx, cy))


def caps(side, w=CAP):
    return unary_union([rsq(cx, cy, w, a) for _, cx, cy, a in keys(side)])


def sockets(side):
    ps = []
    for r, m in M.items():
        if not r.startswith('SW') or r == 'SW25': continue
        sx = -1 if side == 'right' else 1; a = math.radians(-m['rot'])
        pts = [T(side, m['x'] + sx * lx * math.cos(a) - ly * math.sin(a), m['y'] + sx * lx * math.sin(a) + ly * math.cos(a))
               for lx, ly in SOCKET_POLY]
        ps.append(Polygon(pts).buffer(0))
    return unary_union(ps)


def th(side, name):
    return T(side, M[name]['x'], M[name]['y'])


def pcb(side):
    return Tgeom(side, PCB_OUTLINE)


# ------------------------------------------------------------------------------------------------ plan outlines
def outer_outline(side):
    t = trimesh.load(V20 / f'sofle_v20_onepiece_{side}_case.stl')
    s = G.section(t, 1.0)
    p = Polygon(max(G.polys(s), key=lambda q: q.area).exterior)
    if side == 'left':      # V20 left a 0.36 mm jog on the outer side at y 89..90.5 (x 144.14 vs 144.5): make that side one straight face
        p = p.union(sbox(140.0, 60.2, 144.5, 116.9))
    return G.smooth(p, 1.5, 1.5)


def zones(side):
    O = outer_outline(side)
    P_ = pcb(side)
    I_low = O.buffer(-(WALL + LEDGE), join_style=1).union(P_.buffer(PCB_GAP, join_style=1))
    I_low = I_low.intersection(O.buffer(-MIN_WALL, join_style=1))
    I_low = G.smooth(I_low, 0.6, 0.6)
    I_top = G.smooth(O.buffer(-WALL, join_style=1).union(I_low), 0.6, 0.6).intersection(O.buffer(-MIN_WALL, join_style=1))
    # ledge = I_top - I_low without hairline slivers; rebuild I_top from it so both share EXACT boundaries where there is no ledge
    ledge = I_top.difference(I_low).buffer(-0.08, join_style=2).buffer(0.08, join_style=2).intersection(I_top)
    ledge = unary_union([p for p in G.polys(ledge) if p.area > 1.0])
    I_top = I_low.union(ledge).buffer(0)
    solid = lambda g: unary_union([Polygon(q.exterior) for q in G.polys(g) if q.area > 1.0])   # no enclosed slivers
    I_low, I_top = solid(I_low), solid(I_top)
    I_top = I_top.union(I_low)
    P = solid(I_top.buffer(-PLATE_GAP, join_style=1))
    assert all(len(G.polys(g)) == 1 for g in (I_low, I_top, P)), 'zone outline split'
    return O, I_low, I_top, P


def corner_rounded_box(x0, y0, x1, y1, r, corner):
    """box with ONE corner rounded (corner = (x, y) of that corner)."""
    b = sbox(x0, y0, x1, y1)
    cx = corner[0] + (r if corner[0] == x0 else -r); cy = corner[1] + (r if corner[1] == y0 else -r)
    sq = sbox(min(corner[0], cx), min(corner[1], cy), max(corner[0], cx), max(corner[1], cy))
    return b.difference(sq).union(Point(cx, cy).buffer(r, quad_segs=32)).buffer(0)


def cover_outline(P):
    R = corner_rounded_box(-20, COVER_FRONT_Y, COVER_KEY_X, 300, 2.0, (COVER_KEY_X, COVER_FRONT_Y))
    co = P.intersection(R).difference(caps('right').buffer(CAP_GAP_TP, join_style=2))
    co = max(G.polys(co.buffer(-0.8, join_style=1).buffer(0.8, join_style=1)), key=lambda q: q.area)   # round notches
    return co


def hood_outline(P):
    R = corner_rounded_box(HOOD_X0, HOOD_Y0, 400, 400, HOOD_R, (HOOD_X0, HOOD_Y0))
    H = max(G.polys(P.intersection(R)), key=lambda q: q.area)
    return max(G.polys(H.buffer(-1.0, join_style=1).buffer(1.0, join_style=1)), key=lambda q: q.area)   # convex radius >= the 1.0 lid round



# ------------------------------------------------------------------------------------------------ edge snap fingers
def _tall_zone(side):
    return sbox(-20, COVER_FRONT_Y, COVER_KEY_X, 300) if side == 'right' else sbox(HOOD_X0, HOOD_Y0, 400, 400)


def snap_keepout(side):
    rel = unary_union([rsq(cx, cy, SW_RELIEF, a) for _, cx, cy, a in keys(side)])
    cb = unary_union([Point(*th(side, n)).buffer(CBORE_R + 0.5) for n in SCREWS[side] + SUPPORT_ONLY[side]])
    extra = [_tall_zone(side).buffer(SNAP_ZONE_GAP)]
    if side == 'right': extra.append(sbox(MCU_ZONE[0], MCU_ZONE[1], 64.0, 300))
    else:
        kx0, ky0, kx1, ky1, _ = KNOB_BOX; extra.append(sbox(kx0 - 1, ky0 - 1, kx1 + 1, ky1 + 1))
    return unary_union([rel, cb] + extra)


def _local_poly(rec, a0, a1, d0, d1):
    """Rectangle in finger coordinates: a along the edge (tangent), d inward depth (negative = outside)."""
    o, t, n = rec['start'], rec['t'], rec['n']
    pts = [(o[0] + t[0] * a - n[0] * d, o[1] + t[1] * a - n[1] * d) for a, d in ((a0, d0), (a1, d0), (a1, d1), (a0, d1))]
    return Polygon(pts)


def nub_profile():
    """(u, z) polygon of the nub: u outward from the plate edge, z above the plate underside (plate-local)."""
    za = SNAP_ZA; zt0 = za + SNAP_LEADIN; zt1 = zt0 + SNAP_TIP; zb = zt1 + SNAP_OUT * math.tan(math.radians(SNAP_LIFT_DEG))
    return [(-0.3, za), (0.0, za), (SNAP_OUT, zt0), (SNAP_OUT, zt1), (0.0, zb), (-0.3, zb)]


def snap_plan(side, Z):
    """Pick finger positions on straight runs of the plate edge. Returns a list of records (start, t, n, polygons)."""
    O, I_low, I_top, P = Z
    keep = snap_keepout(side)
    ring = G.sample_ring(P, 0.25); N = len(ring); ds = P.exterior.length / N
    nrm = G.outward_normals(ring)
    span = int((SNAP_L + SNAP_SLOT) / ds) + 1
    recs, last = [], -10 ** 9
    Oext = O.exterior
    for i in range(N):
        if recs and (i - last) * ds < SNAP_PITCH: continue
        idx = (np.arange(span) + i) % N
        seg = ring[idx]; a_pt, b_pt = seg[0], seg[-1]
        ch = b_pt - a_pt; Lc = float(np.hypot(*ch))
        if Lc < (SNAP_L + SNAP_SLOT) - 0.3: continue
        t = ch / Lc; n = np.array([t[1], -t[0]])
        if np.abs((seg - a_pt) @ n).max() > 0.12: continue                       # straight run only
        rec = dict(start=a_pt, t=t, n=n, i=i)
        finger = _local_poly(rec, 0, SNAP_L, 0, SNAP_W)
        slot = unary_union([_local_poly(rec, 0, SNAP_L + SNAP_SLOT, SNAP_W, SNAP_W + SNAP_SLOT),
                            _local_poly(rec, SNAP_L, SNAP_L + SNAP_SLOT, -0.6, SNAP_W + SNAP_SLOT)])
        zone_box = _local_poly(rec, 0, SNAP_L + SNAP_SLOT, 0, SNAP_W + SNAP_SLOT + 0.8)
        if zone_box.difference(P).area > 0.05: continue                          # slot must stay inside the plate
        if slot.distance(keep) < SNAP_KEEP: continue
        a1 = SNAP_L - SNAP_NUB_END; a0 = a1 - SNAP_NUB_L
        ok = True
        for a in np.linspace(a0 - 0.45, a1 + 0.45, 7):
            q = a_pt + t * a + n * (0.25 + 0.6)
            if Oext.distance(Point(q)) < SNAP_MIN_WALL: ok = False; break
            if I_top.exterior.distance(Point(a_pt + t * a + n * 0.25)) > 0.08: ok = False; break
        if not ok: continue
        rec.update(finger=finger, slot=slot, a0=a0, a1=a1)
        recs.append(rec); last = i
    return recs


def _profile_solid(poly_uz, rec, a_from, a_to):
    pts = np.asarray(G.orient(Polygon(poly_uz), 1.0).exterior.coords[:-1], dtype=np.float64)   # CCW
    sec = G.m3.CrossSection([pts], G.m3.FillRule.EvenOdd)
    m = G.m3.Manifold.extrude(sec, a_to - a_from)
    o, t, n = rec['start'], rec['t'], rec['n']
    P0 = np.array([o[0] + t[0] * a_to, o[1] + t[1] * a_to])
    mat = np.array([[n[0], 0, -t[0], P0[0]], [n[1], 0, -t[1], P0[1]], [0, 1, 0, 0]], dtype=np.float64)
    return m.transform(mat)


def snap_nubs(recs, z_base=PLATE_BOT):
    prof = [(u, z_base + z) for u, z in nub_profile()]
    return G.union([_profile_solid(prof, r, r['a0'], r['a1']) for r in recs])


def snap_grooves(recs, z_base=PLATE_BOT):
    g = Polygon([(u, z) for u, z in nub_profile()]).buffer(SNAP_CLR, join_style=2)
    g = g.intersection(sbox(0.05, -10, 10, 10))
    prof = [(u, z_base + z) for u, z in G.orient(g, 1.0).exterior.coords[:-1]]
    return G.union([_profile_solid(prof, r, r['a0'] - 0.3, r['a1'] + 0.3) for r in recs])


def cover_snap_plan(O, I_top, co):
    ring = G.sample_ring(co, 0.25); N = len(ring); ds = co.exterior.length / N
    span = int((SNAP_L + SNAP_SLOT) / ds) + 1
    recs, last = [], -10 ** 9
    Oext = O.exterior
    for i in range(N):
        if recs and (i - last) * ds < COVER_SNAP_PITCH: continue
        idx = (np.arange(span) + i) % N
        seg = ring[idx]; a_pt, b_pt = seg[0], seg[-1]
        ch = b_pt - a_pt; Lc = float(np.hypot(*ch))
        if Lc < (SNAP_L + SNAP_SLOT) - 0.3: continue
        t = ch / Lc; n = np.array([t[1], -t[0]])
        if np.abs((seg - a_pt) @ n).max() > 0.12: continue
        mid = a_pt + t * (SNAP_L / 2)
        if I_top.exterior.distance(Point(mid)) > 0.35: continue
        if I_top.exterior.distance(Point(mid + n * 0.3)) > I_top.exterior.distance(Point(mid)): continue
        rec = dict(start=a_pt, t=t, n=n, i=i)
        finger = _local_poly(rec, 0, SNAP_L, 0, SNAP_W)
        slot = unary_union([_local_poly(rec, 0, SNAP_L + SNAP_SLOT, SNAP_W, SNAP_W + SNAP_SLOT),
                            _local_poly(rec, SNAP_L, SNAP_L + SNAP_SLOT, -0.6, SNAP_W + SNAP_SLOT)])
        a1 = SNAP_L - SNAP_NUB_END; a0 = a1 - SNAP_NUB_L
        ok = True
        for a in np.linspace(a0 - 0.45, a1 + 0.45, 7):
            q = a_pt + t * a + n * (0.25 + 0.6)
            if Oext.distance(Point(q)) < SNAP_MIN_WALL: ok = False; break
        if not ok: continue
        if recs and (N - i + recs[0]['i']) * ds < COVER_SNAP_PITCH: continue
        rec.update(finger=finger, slot=slot, a0=a0, a1=a1)
        recs.append(rec); last = i
    return recs

# ------------------------------------------------------------------------------------------------ case
def case_body(side, O, tall_zone, tall_top):
    PO = G.sample_ring(O, 0.3)
    base = [(-BOT_CH, 0.0), (0.0, BOT_CH)]
    low = G.loft(PO, base + G.round_rings(WALL_TOP, TOP_R))
    tall = G.loft(PO, base + [(0.0, WALL_TOP - TOP_R)] + G.round_rings(tall_top, TOP_R))
    tall = tall ^ G.prism(tall_zone, -1, 60)
    return G.union([low, tall])


def usb_slot_cutter(side, I_low):
    x0, x1, z0, z1 = USB_SLOT[side]
    r = USB_SLOT_R
    xz = G.rrect(x0, z0, x1, z1, r)
    yb = I_low.bounds[3] - 3.0
    s = G.prism(xz, -140.0, -yb)               # local z = -world y
    return s.rotate((90, 0, 0))


def build_case(side):
    O, I_low, I_top, P = zones(side)
    if side == 'right':
        zone = sbox(-20, COVER_FRONT_Y, COVER_KEY_X, 300); top = CAP_TOP
    else:
        zone = sbox(HOOD_X0, HOOD_Y0, 400, 400); top = HOOD_TOP
    body = case_body(side, O, zone, top)
    # cavities
    body = body - G.union([G.prism(I_low, FLOOR, PLATE_BOT - LEDGE_DROP), G.prism(I_top, PLATE_BOT - LEDGE_DROP, 80)])
    # inner features: stand blocks, battery ring, bosses
    adds = []
    for x0, y0, x1, y1 in POCKETS[side]:
        yc = (y0 + y1) / 2
        inner_xc = x1 if side == 'left' else x0
        p_poly = G.rrect(x0, y0, x1, y1, POCKET_R)
        scoop_2d = Point(inner_xc, yc).buffer(POCKET_SCOOP_R)
        blk = p_poly.union(scoop_2d).buffer(BLOCK_M, join_style=1).intersection(I_low.buffer(0.3))
        adds.append(G.prism(blk, FLOOR - 0.01, POCKET_D + POCKET_ROOF))
    bx0, by0, bx1, by1 = BATTERY[side]
    bat = sbox(bx0, by0, bx1, by1)
    ring = bat.buffer(BAT_CLR + BAT_RING_W, join_style=2).difference(bat.buffer(BAT_CLR, join_style=2)).intersection(I_low.buffer(0.3))
    wx0, wx1 = BAT_WIRE_GAP[side]
    wire_gap = sbox(wx0, by1 - 1.0, wx1, by1 + BAT_CLR + BAT_RING_W + 1.0)
    ring = ring.difference(wire_gap)
    adds.append(G.prism(ring, FLOOR - 0.01, BAT_RING_TOP))
    pocket_zone = unary_union([sbox(*p) for p in POCKETS[side]])
    bosses = SCREWS[side] + SUPPORT_ONLY[side]
    for n in bosses:
        x, y = th(side, n)
        adds.append(G.cyl(x, y, BOSS_R, FLOOR - 0.01, PCB_BOT))
    if side == 'right':
        for px, py in WING_SCREWS:
            adds.append(G.cyl(px, py, TUNNEL_PILLAR_R, FLOOR - 0.01, PLATE_BOT))
    body = G.union([body] + adds)
    # socket reliefs (bosses / blocks under the hot-swap sockets)
    body = body - G.prism(sockets(side).buffer(0.3, join_style=2), PCB_BOT - SOCKET_H - 0.3, PCB_BOT + 0.01)
    if side == 'left':
        body = body - G.prism(sbox(120.0, 79.5, 138.5, 113.5), PCB_BOT - 2.7, PCB_BOT + 0.1)
        body = body - G.prism(sbox(128.5, 40.5, 132.5, 54.0), PCB_BOT - 2.7, PCB_BOT + 0.1)
    else:
        body = body - G.prism(sbox(42.5, 80.5, 62.5, 115.0), PCB_BOT - 2.7, PCB_BOT + 0.1)
    # cuts from below / through
    cuts = []
    for x0, y0, x1, y1 in POCKETS[side]:
        yc = (y0 + y1) / 2
        inner_xc = x1 if side == 'left' else x0
        cuts.append(G.prism(G.rrect(x0, y0, x1, y1, POCKET_R), -1, POCKET_D))
        cuts.append(G.sphere(inner_xc, yc, 0.0, POCKET_SCOOP_R))
    sx0, sy0, sx1, sy1 = STRIPS[side]; cuts.append(G.prism(sbox(sx0, sy0, sx1, sy1), -1, STRIP_D))
    cuts.append(G.prism(bat.buffer(BAT_CLR, join_style=2), BAT_FLOOR, FLOOR + 0.5))
    pil = {}
    for n in SCREWS[side]:
        x, y = th(side, n)
        d = INSERT_DEPTH_POCKET if pocket_zone.buffer(BOSS_R).contains(Point(x, y)) else INSERT_DEPTH
        pil[n] = d
        cuts.append(G.cyl(x, y, INSERT_R, PCB_BOT - d, PCB_BOT + 1))
    if side == 'right':     # access tunnels from bottom shell to z 13.25 + d2.4 through 1.0 mm shelf
        for px, py in WING_SCREWS:
            cuts.append(G.cyl(px, py, TUNNEL_R, -1.0, TUNNEL_SHELF_Z))
            cuts.append(G.cyl(px, py, BORE_R, TUNNEL_SHELF_Z - 0.1, PLATE_BOT + 0.1))
    snaps = snap_plan(side, (O, I_low, I_top, P))
    cuts.append(snap_grooves(snaps))
    REPORT.setdefault(side, {})['snaps'] = len(snaps)
    cuts.append(usb_slot_cutter(side, I_low))
    body = body - G.union(cuts)
    REPORT.setdefault(side, {})['insert_pilot_depth'] = pil
    return body, (O, I_low, I_top, P)


# ------------------------------------------------------------------------------------------------ keyplate
def tube_radius(side, x, y):
    bodies = unary_union([rsq(cx, cy, 14.0, a) for _, cx, cy, a in keys(side)])
    d = bodies.distance(Point(x, y)) - 0.25
    return min(TUBE_R_MAX, d)


def build_keyplate(side, Z):
    O, I_low, I_top, P = Z
    plate = G.prism(P, PLATE_BOT, PLATE_TOP)
    # full plate thickness around every screw / spacer point (the switch relief would leave 0.2 mm under the counterbore)
    screw_keep = unary_union([Point(*th(side, n)).buffer(CBORE_R + 0.5) for n in SCREWS[side] + SUPPORT_ONLY[side]])
    holes, reliefs = [], []
    for _, cx, cy, a in keys(side):
        holes.append(rsq(cx, cy, SW_HOLE, a)); reliefs.append(rsq(cx, cy, SW_RELIEF, a))
    plate = plate - G.prism(unary_union(holes), PLATE_BOT - 1, PLATE_TOP + 1) \
                  - G.prism(unary_union(reliefs).intersection(P.buffer(-0.6)).difference(screw_keep), PLATE_BOT - 1, PLATE_BOT + SW_RELIEF_D)
    extra_cut, adds = [], []
    for n in SCREWS[side]:
        x, y = th(side, n)
        extra_cut += [G.cyl(x, y, BORE_R, PLATE_BOT - 1, PLATE_TOP + 1), G.cyl(x, y, CBORE_R, PLATE_TOP - CBORE_D, PLATE_TOP + 1)]
    if side == 'right':
        co = cover_outline(P)
        pads = unary_union([Point(px, py).buffer(WING_PAD_R, quad_segs=24) for px, py in WING_SCREWS])
        opening = co.buffer(-FRAME_W, join_style=1).difference(pads)
        mcu = sbox(MCU_ZONE[0] - 1.0, 74.0, 62.5, 300)   # clear controller board and J3 trackpad port
        extra_cut.append(G.prism(opening.union(mcu), PLATE_BOT - 1, PLATE_TOP + 1))
        for px, py in WING_SCREWS:
            extra_cut.append(G.cyl(px, py, BORE_R, PLATE_BOT - 1, PLATE_TOP + 1))
        plate = plate - G.union(extra_cut)
        snaps = snap_plan(side, Z)
        plate = G.union([plate - G.prism(unary_union([r['slot'] for r in snaps]), PLATE_BOT - 1, PLATE_TOP + 1), snap_nubs(snaps)])
        return plate, co
    # ---- left: encoder window + knob cover, hood
    ex, ey = ENC_C
    extra_cut.append(G.prism(sbox(ex - ENC_WIN[0] / 2, ey - ENC_WIN[1] / 2, ex + ENC_WIN[0] / 2, ey + ENC_WIN[1] / 2), PLATE_BOT - 1, PLATE_TOP + 1))
    H = hood_outline(P)
    slot = sbox(HOOD_SLOT_X0, HOOD_Y0_IN, 400, 400).intersection(P.buffer(1.0))
    extra_cut.append(G.prism(slot, PLATE_BOT - 1, PLATE_TOP + 1))
    plate = plate - G.union(extra_cut)
    snaps = snap_plan(side, Z)
    plate = G.union([plate - G.prism(unary_union([r['slot'] for r in snaps]), PLATE_BOT - 1, PLATE_TOP + 1), snap_nubs(snaps)])
    kx0, ky0, kx1, ky1, kr = KNOB_BOX
    kb = G.rrect(kx0, ky0, kx1, ky1, kr)
    knob = G.rounded_prism(kb, PLATE_BOT, PLATE_BOT + KNOB_TOP_L, r_top=1.0) \
        - G.prism(kb.buffer(-1.6, join_style=1), PLATE_BOT - 1, PLATE_BOT + KNOB_UNDER_L) - G.cyl(ex, ey, KNOB_HOLE_R, PLATE_BOT, PLATE_BOT + 10)
    # hood: lid + key-side wall (stepped) + low-y end wall; the case is the outer and back wall
    lid = G.rounded_prism(H, HOOD_LID_BOT, HOOD_TOP, r_top=1.0)
    wx0, wx1, wy0, wy1, wr = OLED_WIN          # (x0, x1, y0, y1, r)
    lid = lid - G.prism(G.rrect(wx0, wy0, wx1, wy1, wr), HOOD_LID_BOT - 1, HOOD_TOP + 1)
    walls = []
    zs = [s[0] for s in HOOD_KEY_STEPS] + [HOOD_LID_BOT - PLATE_BOT + 0.01]
    ocx, ocy = HOOD_X0 + HOOD_R, HOOD_Y0 + HOOD_R
    for (zl, xin), zh in zip(HOOD_KEY_STEPS, zs[1:]):
        rc = max(0.8, HOOD_R - (xin - HOOD_X0)) if xin - HOOD_X0 < HOOD_R else 0.8
        cav = corner_rounded_box(xin, HOOD_Y0_IN, 400, 400, rc, (xin, HOOD_Y0_IN))
        walls.append(G.prism(H.difference(cav), PLATE_BOT + zl, PLATE_BOT + zh))
    hood = G.union([lid] + walls)
    plate = G.union([plate, knob, hood])
    return plate, H


def spacer_rings(n=12):
    """Flanged ring: flange (r = tube radius) between PCB top and the plate underside, spigot into the d4.1 PCB hole. Stored spigot-down."""
    h = PLATE_BOT - PCB_TOP
    rings = []
    for i in range(n):
        x, y = (i % 4) * 8.0, (i // 4) * 8.0
        r = REPORT['tube_r_min']
        rings.append(G.cyl(x, y, r, 0, h) + G.cyl(x, y, SPIGOT_R, -SPIGOT_H, 0.01) - G.cyl(x, y, BORE_R, -SPIGOT_H - 1, h + 1))
    return G.union(rings)


# ------------------------------------------------------------------------------------------------ trackpad cover
def build_cover(co):
    body = G.rounded_prism(co, PLATE_TOP, CAP_TOP, r_top=0.8)
    lid_bot = CAP_TOP - LID_T
    posts = unary_union([Point(px, py).buffer(POST_R, quad_segs=24) for px, py in WING_SCREWS])
    hollow = co.buffer(-COVER_WALL, join_style=1).union(sbox(MCU_ZONE[0], MCU_ZONE[1], 90, 300)).difference(posts)
    cav = G.prism(hollow, PLATE_TOP - 1, lid_bot)
    x0, y0, x1, y1 = TP_ENV
    g = 0.15 + TP_WELL_GROW
    wbox = sbox(x0 - g, y0 - g, x1 + g, y1 + g)
    well_hi = G.prism(wbox, lid_bot + 0.1, CAP_TOP - SKIN)                                  # pocket in the lid
    env = sbox(x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15)
    well_lo = G.prism(wbox.difference(posts.buffer(0.05)).union(env), CAP_TOP - SKIN - TP_WELL - 1.0, lid_bot + 0.3)   # module overhang, posts kept intact
    body = body - G.union([cav, well_hi, well_lo])
    body = body - G.union([G.cyl(px, py, INSERT_R, PLATE_TOP - 0.1, PLATE_TOP + POST_INSERT_DEPTH) for px, py in WING_SCREWS])
    return body


# ------------------------------------------------------------------------------------------------ main
def main():
    files = {}
    tube_rs = []
    for side in ('left', 'right'):
        for n in SCREWS[side] + SUPPORT_ONLY[side]:
            tube_rs.append(tube_radius(side, *th(side, n)))
    REPORT['tube_r_each'] = [round(v, 2) for v in tube_rs]
    REPORT['tube_r_min'] = float(min(TUBE_R_MAX, min(tube_rs)))
    for side in ('left', 'right'):
        print(f'--- {side}', flush=True)
        case, Z = build_case(side)
        kp, feat = build_keyplate(side, Z)
        parts = {'case': case, 'keyplate': kp}
        if side == 'right': parts['trackpad_cover'] = build_cover(feat)
        for name, s in parts.items():
            path = OUT / f'sofle_v21_{side}_{name}.stl'
            chk, ok = G.export(s, path)
            files[path.name] = dict(watertight=bool(ok), bounds=np.round(chk.bounds, 2).tolist(), volume_cm3=round(chk.volume / 1000, 2))
            print(f'  {name:15s} ok={ok} bounds={np.round(chk.bounds, 2).tolist()} vol={chk.volume / 1000:.2f} cm3', flush=True)
        # print copies
        G.export(kp, OUT / f'sofle_v21_{side}_keyplate_PRINT.stl', drop_to_bed=True)
        if side == 'right':
            G.export(parts['trackpad_cover'], OUT / 'sofle_v21_right_trackpad_cover_PRINT_skin_down.stl', flip=True)
            G.export(parts['trackpad_cover'], OUT / 'sofle_v21_right_trackpad_cover_PRINT_ironing.stl', drop_to_bed=True)   # finger face UP, ironed, supports inside
        REPORT[side]['outline'] = [round(v, 2) for v in Z[0].bounds]
    chk, ok = G.export(spacer_rings(), OUT / 'sofle_v21_plate_spacers_x12.stl')                    # as installed: spigot down
    G.export(spacer_rings(), OUT / 'sofle_v21_plate_spacers_x12_PRINT.stl', flip=True)             # flange face on the bed, spigot up
    files['sofle_v21_plate_spacers_x12.stl'] = dict(watertight=bool(ok), bounds=np.round(chk.bounds, 2).tolist())
    REPORT['files'] = files
    REPORT['stack'] = dict(PCB_BOT=PCB_BOT, PCB_TOP=PCB_TOP, PLATE_TOP=PLATE_TOP, WALL_TOP=WALL_TOP, CAP_TOP=CAP_TOP, HOOD_TOP=HOOD_TOP, DZ=DZ)
    (HERE / 'build_report.json').write_text(json.dumps(REPORT, indent=1))
    print(json.dumps({k: v for k, v in REPORT.items() if k != 'files'}, indent=1))


if __name__ == '__main__':
    main()
