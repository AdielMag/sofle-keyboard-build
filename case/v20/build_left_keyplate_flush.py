"""V20 LEFT keyplate with a FLUSH canopy over the controller/OLED slot, built into the keyplate (one printed part, no separate cover).
Frames: keyplate STL frame (z 0 = underside, assembled at case z 20.72). Plate top z 1.8, roof top z 12.0 (= keycap tops, case z 32.72), roof 1.8 thick.
Roof x 120.1..143.75, y 69.65..120 (key side open: caps 0.9 mm away), carried by a front wall (on the front plate) and a side wall (on the board-edge strip).
HARDWARE NEED: everything under the roof must top out at case z 30.4 (PCB top + 12.9). Socketed controller (16.9 + OLED 4.0 = 20.9) does NOT fit.
  Works with: direct-soldered / <=3 mm low-profile sockets (controller board top = PCB+3.5+1.6+3.3 = 8.4 incl. USB-C) + OLED on top (+4.0) = 12.4.
Options (all flush):  1 = open window 11 x 30 (whole glass)   2 = tight window on the active area 7.6 x 24.6   3 = 0.6 mm skin over the glass (no hole, shows when lit)
Outputs: one-piece/sofle_v20_left_keyplate_flush_{1,2,3}.stl
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import box as sbox

HERE = Path(__file__).resolve().parent
KZ = 20.72
PLATE_TOP = 1.8
ROOF_TOP = 32.72 - KZ              # 12.0
ROOF_T = 1.8
X0, X1 = 120.1, 143.75
YF0, YF1, YB, YSE = 69.65, 71.25, 120.0, 110.25
WALL_W = 1.75
GLASS = (124.4, 135.4, 81.7, 111.7)  # 11 x 30
CX, CY = (GLASS[0] + GLASS[1]) / 2, (GLASS[2] + GLASS[3]) / 2
TIGHT = (7.6, 24.6)                  # active area 5.6 x 22.4 + margin, ASSUMED centred on the glass: verify with the real module
SKIN_T = 0.6
R_OUT = 2.4
STRIP_IN = 140.0                     # new inner edge of the board-edge strip (0.48 mm clear of the board edge x 139.52)


def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0)); b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return b


def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0, engine='triangle'); m.apply_translation((0, 0, z0)); return m


def rrect(x0, x1, y0, y1, r):
    return sbox(x0, y0, x1, y1).buffer(-r, join_style=1).buffer(r, join_style=1, resolution=24)


def canopy():
    z0 = ROOF_TOP - ROOF_T
    roof = prism(rrect(X0, X1, YF0, YB, R_OUT), z0, ROOF_TOP)
    side = box(X1 - WALL_W, X1, YF0, YSE, PLATE_TOP - 0.01, z0 + 0.01)
    front = box(X0, X1, YF0, YF1, PLATE_TOP - 0.01, z0 + 0.01)
    return [roof, side, front], z0


def build(opt):
    kp = trimesh.load(HERE / 'one-piece' / 'sofle_v20_onepiece_left_keyplate.stl')
    parts, z0 = canopy()
    # a low controller sits INSIDE the plate level: widen the slot so the 19.1 mm board (x 120.44..139.52) clears the board-edge strip (was x 138.75, now 140.0)
    kp = trimesh.boolean.difference([kp, box(138.6, STRIP_IN, YF1, YSE + 1.0, -1.0, PLATE_TOP + 1.0)], engine='manifold')
    m = trimesh.boolean.union([kp] + parts, engine='manifold')
    cut = []
    if opt == 1:
        cut = [prism(rrect(*GLASS, 0.8), z0 - 1, ROOF_TOP + 1)]
    elif opt == 2:
        w, l = TIGHT; cut = [prism(rrect(CX - w / 2, CX + w / 2, CY - l / 2, CY + l / 2, 0.6), z0 - 1, ROOF_TOP + 1)]
    elif opt == 3:
        x0, x1, y0, y1 = GLASS; cut = [prism(rrect(x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, 1.0), z0 - 1, ROOF_TOP - SKIN_T)]
    return trimesh.boolean.difference([m] + cut, engine='manifold')


if __name__ == '__main__':
    for o in (1, 2, 3):
        m = build(o); m.export(HERE / 'one-piece' / f'sofle_v20_left_keyplate_flush_{o}.stl')
        print(f'option {o}: size {np.round(m.extents, 2).tolist()} watertight {m.is_watertight} bodies {len(m.split(only_watertight=False))} vol {m.volume / 1000:.2f} cm3')
