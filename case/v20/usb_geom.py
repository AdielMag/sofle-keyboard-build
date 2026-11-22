"""V20 USB-C end: shared geometry for the trackpad cover, the right keyplate and the USB-C cap (case coordinates, mm).
Measured on sofle_v20_onepiece_right_case.stl: the case back face is y 114.2, but at the controller end it has a raised pocket:
a floor lip (top z 13.7, outer edge tilted y 116.45 @ x42 -> 117.08 @ x58), a left lump (x 38.86..43.21, y <= 116.45, full height) and a right
wall (x >= 60.21).  The slot between lump and wall (x 43.21..60.21) is where the USB-C plug enters; the PCB edge runs y 114.44 (x42) .. 115.26 (x63)."""
from shapely.geometry import Polygon, box as sbox
Y0, SLOPE, X_REF = 116.45, 0.0394, 42.0          # tilted outer edge of the case lip: y = Y0 + SLOPE * (x - X_REF)
def y_top(x): return Y0 + SLOPE * (x - X_REF)
XL, XR = 38.6, 63.4                               # extension x range (left end = case lump, right end = cover right edge)
SLOT_X0, SLOT_X1 = 43.21, 60.21                   # slot between the case lump and the case right wall
LIP_Z = 13.7                                      # case floor lip top (case z)
WALL_T = 1.5                                      # thickness (y) of the USB back wall (case + keyplate halves) -> ~0.5 mm in front of the PCB edge
UX = 53.79                                        # USB-C receptacle centre x (case coords). V20: moved +2.0 mm toward the right-hand wall (user: openings 2 mm to the right as seen from the front); was 51.79
PLUG_X0, PLUG_X1, PLUG_Z0, PLUG_Z1 = UX - 4.5, UX + 4.5, 20.9, 24.1   # receptacle port 9.0 x 3.2; V20 coupon test: the real port sits 1.5 mm LOWER than first assumed (was z 22.4..25.6)
RIM_BOT_Z, RIM_TOP_Z = 20.72, 28.42               # keyplate seat / keyplate rim top in the case
YLOW = 108.0                                      # extension overlaps the old cover band (y 107.04..114.24) from here; tall enough for the r 3.8 corner
def extension_outline():
    """Outline added to the cover and the rim blocks: old top bar (y 110.5) out to the case lip edge, left corner r 2.2, right corner r 3.8."""
    e = Polygon([(XL, YLOW), (XR, YLOW), (XR, y_top(XR)), (XL, y_top(XL))])
    left = e.buffer(-2.2, join_style=1).buffer(2.2, join_style=1)                 # rounds every convex corner with r 2.2
    right = e.buffer(-3.8, join_style=1).buffer(3.8, join_style=1)                # r 3.8
    # r 2.2 on the left half, r 3.8 on the right half; keep the bottom edge square (it sits inside the old body)
    out = left.intersection(sbox(0, 0, 52.0, 200)).union(right.intersection(sbox(52.0, 0, 200, 200)))
    return out.union(sbox(XL + 3, YLOW, XR - 4.0, YLOW + 2)).buffer(0)

WIN_MX, WIN_MZ0, WIN_MZ1, WIN_R = 0.50, 0.70, 0.70, 0.5   # window = port + margin -> 10.0 x 4.6 mm, corner r 0.5 (user choice: port size)
def _prism(poly, z0, z1):
    import trimesh
    from shapely.geometry.polygon import orient
    m = trimesh.creation.extrude_polygon(orient(poly, 1.0), z1 - z0, engine='triangle'); m.apply_translation((0, 0, z0)); m.merge_vertices(); return m
def slot_wall(z0, z1, y_back=None):
    """Back wall across the USB slot (x SLOT_X0-0.3 .. SLOT_X1+0.3: overlaps the lump/wall so it fuses), WALL_T thick, front face = lip edge (y_top)."""
    xa, xb = SLOT_X0 - 0.3, SLOT_X1 + 0.3
    ya, yb = (y_top(xa) - WALL_T, y_top(xb) - WALL_T) if y_back is None else (y_back, y_back)   # y_back: solid fill from the plate edge (no slit on top)
    return _prism(Polygon([(xa, ya), (xb, yb), (xb, y_top(xb)), (xa, y_top(xa))]), z0, z1)
def window_cutter(z_off, z_lo=-5.0, z_hi=40.0):
    """Plug window (rounded rect in x-z) cut along y; z_off converts case z to the part's local z. Open below z_lo / above z_hi as needed."""
    import numpy as np, trimesh
    from shapely.geometry.polygon import orient
    wz0, wz1 = PLUG_Z0 - WIN_MZ0 - z_off, PLUG_Z1 + WIN_MZ1 - z_off
    wp = sbox(PLUG_X0 - WIN_MX + WIN_R, wz0 + WIN_R, PLUG_X1 + WIN_MX - WIN_R, wz1 - WIN_R).buffer(WIN_R, 24)
    w = trimesh.creation.extrude_polygon(orient(wp, 1.0), 8.0, engine='triangle')
    w.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); w.apply_translation((0, 120.0, 0)); w.merge_vertices(); return w

# power slide switch cutout in the case back wall, BELOW the USB-C window. Round 26 (user): same width as the keyplate port window above it
# (PLUG_X -+ WIN_MX), no bridge on top (open slot up through the case wall top, meets the keyplate window), bottom edge raised z 15.0 -> 16.0.
SW_Z0, SW_Z1, SW_R = 16.0, 22.0, 0.5      # SW_Z1 above the case wall top (20.71): open slot
def switch_cutter(x0=None, x1=None):
    import numpy as np, trimesh
    from shapely.geometry.polygon import orient
    x0 = PLUG_X0 - WIN_MX if x0 is None else x0; x1 = PLUG_X1 + WIN_MX if x1 is None else x1
    wp = sbox(x0 + SW_R, SW_Z0 + SW_R, x1 - SW_R, SW_Z1 - SW_R).buffer(SW_R, 24)
    w = trimesh.creation.extrude_polygon(orient(wp, 1.0), 8.0, engine='triangle')
    w.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); w.apply_translation((0, 120.0, 0)); w.merge_vertices(); return w
