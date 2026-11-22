"""V20 LEFT keyplate with the OLED/controller HOOD built in (one printed part, no separate cover). Option 3 of the user's choice: keep the tall socketed controller, hood raised.
Re-uses the hood geometry of build_left_oled_cover.py (case frame) shifted to the keyplate frame (z 0 = keyplate underside = case z 20.72); no locating lips (fused to the plate).
Heights now MEASURED from the side photo (see HEIGHTS). Old text below is from the 21 mm worst-case round:
  1  raised hood, full window 11 x 30 (x 124.4..135.4, y 81.7..111.7)               top = case z 41.02
  2  stepped hood: low lid over the controller (top z 36.9, stops y 113.1 for the USB plug) + pod over the OLED (top z 41.02), full window
  3  raised hood, TIGHT window 7.6 x 24.6 on the lit area (shifted ~1.5 mm toward the pin end, y 83.45..108.05, from the OLED photos)
Key side open (caps 1.0 mm away), back open for the USB-C plug. Print plate-down WITH supports (normal, build plate only) under the lid.
Outputs: one-piece/sofle_v20_left_keyplate_hood_{1,2,3}.stl"""
import sys
from pathlib import Path
import numpy as np, trimesh
import build_left_oled_cover as B
HERE = Path(__file__).resolve().parent
KZ = 20.72
_orig = B.base
B.PLATE_TOP = 22.52 - 0.4                         # walls sink 0.4 mm into the plate so the union fuses
B.base = lambda *a, **k: _orig(*a, **{**k, 'y_back': B.Y_PLUG})[:3]   # drop the lips (fused instead); lid stops at y 113.1 (USB-C plug); the front-closing extension is added in build()
TIGHT = (7.6, 24.6); CX = 130.2; Y_TIGHT = (83.45, 108.05)


# MEASURED from the user's side photo (coupon ruler + 1.6 mm boards, ~16.5 px/mm, +-1 mm): above the main PCB top: sockets 5.3, controller board top 7.1,
# USB-C top 10.4, OLED module top 12.5 (pin tips ~14, they go through the header slot). Lid underside = PCB_TOP + OLED_TOP + 0.5 clearance, lid 2.0 thick.
HEIGHTS = {1: 12.5, 2: 12.5, 3: 13.5}      # 3 = +1.0 mm safety in case the photo scale is off


# ROUND 4 (user's printed hood, 5 photos): OLED "too high and wide", USB end too close (they cut it off), USB-C window wrong, close the left (key) side.
X0H = 119.23                  # round 6: wall moved 0.4 toward the keys (user: room for the PCB); gap 0.20 to an 18.2 cap base, 0.73 to the 17.14 model cap. Round 4 note: key-side edge (lid + new key-side wall flush); caps' base edge 119.03 -> 0.60 mm gap (was 0.90: room for the key-side wall)
WALL_W = 1.75
END_EXT = 1.8                 # USB end moved OUT: front edge = mirrored case-lip slope + 1.8 (overhangs the case by 1.8 mm, a visor over the port)
WALL_IN_Y = 116.6             # back wall inner face (was 114.0): the left USB-C receptacle sticks out ~2.5 mm past the board end (photo 2)
HDR_SLOT = (124.3, 135.5, 75.4, 78.9)   # OLED header pin slot through the lid (pins 10.2 x 2.5 at x 124.84..135.0, y 75.88..78.42; tips ~PCB+14 > lid underside PCB+13 -> they held the hood up)
# fitted window = the lit area 22.4 x 5.6 (coupon test: centred x 129.9 +-0.6; photo 1: lit top ~107.1) + 0.8 / 0.7 margin
WINDOWS = {1: (126.3, 133.5, 84.0, 107.8), 2: (125.8, 134.0, 83.5, 108.3), 3: (126.3, 133.5, 84.0, 107.8)}   # 2 = +0.5 margin all round, 3 = 1 mm taller hood
WIN_SHIFT = (0.0, -3.0)    # round 16 (user): 2 mm back LEFT (-x, toward the keys): option 1 window x 126.3..134.5. Round 15 was (2, -3). Round 15 (user, SolidCraft): screen cutout 6 mm RIGHT (+x, away from the keys): option 1 window x 128.3..136.5. Round 12 (user): 2 mm more LEFT (-x), was (-4, -3). Round 10: 2 mm up (+y). Was (-2, -5). History:  round 8: back 2 right (+x) and 2 up (+y) -> net 2 left, 5 down. Round 7 (user, printed part): screen cutout 4 mm LEFT (toward the keys, -x) and 7 mm DOWN (away from the USB end, -y)
SLOT_X1_NEW = 142.0   # round 12 (user: 'almost a line'): slot edge to the hood wall inner face -> strip = wall 1.75. Round 10b was 139.23 (10% narrower)
WIN_GROW_Y1 = 2.0          # round 12 (user): top edge (+y, toward the USB end) of the screen cutout 2 mm further up; bottom edge stays
WIN_GROW_X1 = 1.0          # round 10 (user): right edge of the screen cutout pushed 1 mm further right (+x); left edge stays
# key-side wall, stepped around the controller (x from X0H): board edge x 120.44 at case z 23.0..24.6, pin rows x 121.71 +-0.8 with tips to ~27.0
# ROUND 18 (user, Bambu preview: "the seam in the bottom left section is still there"): from the plate up to z 4.2 the key-side wall was x 119.23..119.8 = 0.57 thick,
# so it sliced as ONE line, and that line started/ended at the USB-end corner (119.56, 116.85) -> a dark vertical seam z 2.0..4.2 on the OUTSIDE face (and a weak wall).
# The key face can't move (cap gap 0.20 at case z 28), so the inner face moves in: 119.8 -> KEY_IN0 120.1 (0.87 thick = 2 separate lines; socket gap 0.64 -> 0.34).
KEY_IN0 = 120.1
# round 18b: the cavity's square key/low-y corner (KEY_IN0, 71.25) sat only 0.67 from the outside R 2.4 corner (centre 121.63, 72.05) -> fillet it r 0.8 = 0.87 all round
CAV_FIL = 0.8
KEY_STEPS = ((0.0, KEY_IN0), (24.92 - 20.72, 120.3), (27.42 - 20.72, 121.4))   # round 6: all 0.4 toward the keys -> board/socket gap 0.64, pin gap 0.61   # (keyplate z from, x to)


# ROUND 17 (user: "edges at the connection to the plate are not clean ... needs to be perfect"): the hood outline is now taken FROM THE PLATE OUTLINE, so every
# face that meets a plate edge is flush with it (no steps / notches):
#  - front (USB end) = the plate's own straight front edge, continued across the hood (fit on the plain keyplate x 85..118, residual 0.0000;
#    the plate stuck out 1.07..1.2 mm past the old lip-slope + END_EXT front at the key side, with a square notch at x 119.9)
#  - outer side x 144.5 = plate outer edge (y 60..71.3); was 143.75 -> 0.75 mm jog at y 71.3. Inner face stays SLOT_X1_NEW 142.0.
#  - the two corners that sit ON a plate edge (key side / USB end, outer side / low y) are square at plate level (z 0..PLATE_T), R 2.4 above it
#  - plate-level cavity = the wall interior (square, x 119.8): the slot edge 119.93 + R2 corners left 0.13 mm ledges under the walls
#  - lid top edge: a smooth r 1.0 round (was 0.2 mm stair steps)
FRONT_Y0, FRONT_S = 120.97, -0.039764      # plate front edge: y = FRONT_Y0 + FRONT_S * (x - 100)
X1H = 144.5                                 # hood outer face = plate outer edge
PLATE_T = 1.8
yt = lambda x: FRONT_Y0 + FRONT_S * (x - 100.0)


def _big():
    from shapely.geometry import Polygon
    return Polygon([(X0H, B.Y_FRONT_OUT), (X1H, B.Y_FRONT_OUT), (X1H, yt(X1H)), (X0H, yt(X0H))])


def _outline():
    """Plan outline of the hood ABOVE the plate (lid + every wall): x X0H..X1H, y 69.65 .. plate front line; R 2.4 on all four corners (round 6)."""
    return _big().buffer(-B.R_OUT, join_style=1).buffer(B.R_OUT, join_style=1, resolution=48)


def _footprint():
    """Plan outline at PLATE level (z 0..PLATE_T): the hood outline with the two plate-edge corners square (key/USB, outer/low-y) so the plate edge runs
    straight through them, plus the plate front edge straightened x 117.5..X0H (the plain plate starts curving down at x 118.2)."""
    from shapely.geometry import Polygon, box as sbox
    big = _big(); c = B.R_OUT + 0.5
    sq = sbox(X0H, yt(X0H) - c - 1.0, X0H + c, yt(X0H) + 1.0).intersection(big).union(sbox(X1H - c, B.Y_FRONT_OUT, X1H, B.Y_FRONT_OUT + c).intersection(big))
    patch = Polygon([(117.5, yt(117.5) - 1.5), (117.5, yt(117.5)), (X0H + 0.5, yt(X0H + 0.5)), (X0H + 0.5, yt(X0H + 0.5) - 1.5)])
    return _outline().union(sq).union(patch)


def _cav_fillet(xr, r=CAV_FIL):
    """Material that rounds the cavity's key-side / low-y inside corner (xr, 71.25) with radius r."""
    from shapely.geometry import Point, box as sbox
    return sbox(xr - 0.05, 71.2, xr + r, 71.25 + r).difference(Point(xr + r, 71.25 + r).buffer(r, resolution=48))


def smooth_round_top_prism(poly, z0, z1, r=1.0, n=16):
    """Prism z0..z1 over a CONVEX polygon with its top outer edge rounded by a true quarter circle of radius r (rings lofted, no stair steps).
    Each ring is the outline offset inward along the vertex miter, so the rings correspond vertex for vertex."""
    import math
    from shapely.geometry.polygon import orient
    p = orient(poly, 1.0); assert abs(p.convex_hull.area - p.area) < 1e-3, 'smooth_round_top_prism needs a convex outline'
    P = np.array(p.exterior.coords[:-1]); N = len(P)
    e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]
    nrm = np.stack([e[:, 1], -e[:, 0]], 1)                     # outward normal of edge i (CCW)
    n1, n2 = np.roll(nrm, 1, 0), nrm                           # edges before / after vertex i
    bis = n1 + n2; bis /= np.linalg.norm(bis, axis=1)[:, None]
    k = 1.0 / np.einsum('ij,ij->i', bis, n1)                     # miter factor
    rings = [(0.0, z0), (0.0, z1 - r)] + [(r * (1 - math.cos(t)), z1 - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)[1:]]
    V = [np.column_stack([P - bis * (d * k)[:, None], np.full(N, z)]) for d, z in rings]
    V = np.vstack(V + [[P.mean(0).tolist() + [z0]], [P.mean(0).tolist() + [z1]]]); R = len(rings); cb, ct = R * N, R * N + 1
    F = []
    for j in range(R - 1):
        for i in range(N):
            a, b, c, d = j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i
            F += [(a, b, c), (a, c, d)]
    for i in range(N):
        F += [(cb, (i + 1) % N, i), (ct, (R - 1) * N + i, (R - 1) * N + (i + 1) % N)]
    m = trimesh.Trimesh(V, np.array(F), process=True); m.fix_normals()
    assert m.is_watertight and m.volume > 0
    return m


def _prism(poly, z0, z1):
    from shapely.geometry.polygon import orient
    ms = [trimesh.creation.extrude_polygon(orient(q, 1.0), z1 - z0, engine='triangle') for q in getattr(poly, 'geoms', [poly]) if q.geom_type == 'Polygon' and q.area > 0.5]
    for m in ms: m.apply_translation((0, 0, z0))
    return ms


def build(opt):
    import build_v20 as V
    import usb_geom as U
    from shapely.geometry import box as sbox
    kp = trimesh.load(HERE / 'one-piece' / 'sofle_v20_onepiece_left_keyplate.stl')
    win = WINDOWS[opt]; win = (win[0] + WIN_SHIFT[0], win[1] + WIN_SHIFT[0] + WIN_GROW_X1, win[2] + WIN_SHIFT[1], win[3] + WIN_SHIFT[1] + WIN_GROW_Y1)
    h = HEIGHTS[opt]; lz0 = B.PCB_TOP + h + B.CLEAR; zl = lz0 - KZ; ztop = lz0 + B.LID_T - KZ; top = lz0 + B.LID_T
    # 1. strip the plain keyplate's own USB-end wall/blocks completely
    cutA = trimesh.creation.box(extents=(X0H - 117.5, 14.0, 20.0)); cutA.apply_translation(((X0H + 117.5) / 2, 119.9, 1.85 + 10.0))
    cutB = trimesh.creation.box(extents=(150.0 - X0H, 14.0, 24.0)); cutB.apply_translation(((X0H + 150.0) / 2, 119.9, 0.0))
    kp = trimesh.boolean.difference([kp, cutA, cutB], engine='manifold')
    # round 10b (user, bottom-view screenshot): the plate strip between the controller slot and the outer edge (x 138.73..143.75, 5.02 wide)
    # 10% narrower from the INSIDE only: slot edge 138.73 -> SLOT_X1_NEW, outer outline untouched; the 2.0 slot-corner fillet moves with it
    sl = sbox(110.0, 71.25, SLOT_X1_NEW, WALL_IN_Y).buffer(-2.0, join_style=1).buffer(2.0, join_style=1, resolution=32).intersection(sbox(136.0, 0, 300, 300))
    kp = trimesh.boolean.difference([kp, B.prism(sl, -1.0, 3.0)], engine='manifold')
    # 2. the hood from ONE outline: lid + low-y end wall + outer side wall + back wall (port window) + stepped key-side wall; all start at the bed (z 0)
    H = _outline()
    wz = zl + 0.1
    walls = H.intersection(sbox(0, 0, 300, 71.25)).union(H.intersection(sbox(SLOT_X1_NEW, 0, 300, 300))).union(H.intersection(sbox(0, WALL_IN_Y, 300, 300)))
    wall_m = _prism(walls, 0.0, wz)
    for i, (z0, xr) in enumerate(KEY_STEPS):   # round 18b: the corner fillet joins the first strip (alone it is < 0.5 mm2 and _prism drops it)
        wall_m += _prism(H.intersection(sbox(0, 0, xr, 300).union(_cav_fillet(xr)) if i == 0 else sbox(0, 0, xr, 300)), z0, wz)
    with V._LeftPort():
        wcut = V._mirror_x(U.window_cutter(U.RIM_BOT_Z))
    wall_m = [trimesh.boolean.difference([trimesh.boolean.union(wall_m, engine='manifold'), wcut], engine='manifold')]
    # round 17: plate level = footprint (plate-edge corners square, flush with the plate edges) minus the wall interior (square, = walls above)
    F = _footprint(); cav = sbox(KEY_STEPS[0][1], 71.25, SLOT_X1_NEW, WALL_IN_Y).difference(_cav_fillet(KEY_IN0))
    kp = trimesh.boolean.difference([kp, B.prism(cav, -1.0, zl)], engine='manifold')
    wall_m += [trimesh.boolean.difference([trimesh.boolean.union(_prism(F.difference(cav), 0.0, PLATE_T), engine='manifold'), wcut], engine='manifold')]   # port window bottom is keyplate z ~1.0, below the plate top
    lid = smooth_round_top_prism(H, zl, ztop, 1.0)   # round 17: true r 1.0 round (round 6 had 0.2 mm steps)
    x0, x1, y0, y1 = win; hx0, hx1, hy0, hy1 = HDR_SLOT
    lid = trimesh.boolean.difference([lid, B.prism(B.rrect(x0, x1, y0, y1, 0.8), zl - 1, ztop + 1)], engine='manifold')   # round 5: header pin slot removed (user: no need)
    # round 11 (user: "bottom left area has a cutout by mistake"): cutB also bit the PLATE (z < 1.8) just outside the rounded key-side/USB-end hood corner
    # (x 119.25..119.93, y 117..120.1). Put the original plate back everywhere outside the hood outline (plate thickness only, the old USB blocks stay gone).
    plain = trimesh.load(HERE / 'one-piece' / 'sofle_v20_onepiece_left_keyplate.stl')
    ring = F.buffer(4.0).difference(F.buffer(-0.05))
    refill = trimesh.boolean.intersection([plain, trimesh.boolean.union(_prism(ring, -1.0, 1.8), engine='manifold')], engine='manifold')
    out = trimesh.boolean.union([kp, lid, refill] + wall_m, engine='manifold')
    # round 15b (user: "bottom left still has a small area not connected well"): leftovers of the old USB-end blocks stuck 0.02..0.07 mm out
    # past the hood wall (outer +x face x 143.77..143.82 at y 108..114.7, plate level) and a 0.05 mm sliver above the plate at the key side (x 119.1, y 114..114.5).
    # Trim the +x face flush with the hood outline, and clear anything above the plate top outside the hood at the USB end.
    trim = [B.prism(sbox(X1H + 0.015, 72.0, 150.0, 125.0), -1.0, 3.0)] + _prism(sbox(116.0, 112.0, 150.0, 125.0).difference(H.buffer(0.02)), PLATE_T + 0.01, 20.0)   # round 17: outer face now X1H 144.5   # 0.015..0.02 off the faces: no coplanar cut (that made non-manifold edges)
    return trimesh.boolean.difference([out] + trim, engine='manifold'), top


if __name__ == '__main__':
    for o in (1, 2, 3):
        m, top = build(o); m.export(HERE / 'one-piece' / f'sofle_v20_left_keyplate_hood_{o}.stl')
        print(f'option {o}: top case z {top:.2f} ({top - B.CAP_TOP:+.2f} vs caps), size {np.round(m.extents, 2).tolist()}, watertight {m.is_watertight}, bodies {len(m.split(only_watertight=False))}, vol {m.volume / 1000:.2f} cm3')
