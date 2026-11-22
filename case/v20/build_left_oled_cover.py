"""V20 LEFT-half OLED cover: three concepts (A hood, B flush plate, C stepped hood). All in the LEFT CASE frame, z absolute
(case floor z 0, keyplate underside z 20.72, keyplate plate top z 22.52, keycap tops z 32.72).

Left keyplate facts (measured from sofle_v20_onepiece_left_keyplate.stl):
  slot x 119.93.. , y 71.25..120 open; thin 1.8 plate (top z 22.52); board-edge strip x 138.75..143.75, y ..110.25; front plate y < 71.25.
  Caps SW1/7/13/19 base edge x 119.03 (18.2 base) -> cover key-side edge x >= 120.1 (1.0 mm gap).
Stack above PCB top (z 17.52), V13 worst case, one parameter OLED_TOP: socket 8.9 + spacer 2.6 + gap 0.5 + board 1.6 + USB-C 3.3 = 16.9 (controller top z 34.42),
  OLED module on top: +4.0 -> OLED_TOP 21.0 (z 38.52).
Window 11 x 30 over the glass (x 124.4..135.4, y 81.7..111.7). Back (y>110) open for the USB-C plug; key side open (caps 0.9 mm away).
Retention: locating lips into the slot (front + board side) and two strips of removable VHB under the side/front walls; no screws yet.
Output: one-piece/sofle_v20_left_oled_cover_{A,B,C}.stl  (case frame, NOT re-origined: add them with the left-case transform).
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import box as sbox

HERE = Path(__file__).resolve().parent
PCB_TOP = 17.52
PLATE_TOP = 22.52
CAP_TOP = 32.72
OLED_TOP = float(sys.argv[1]) if len(sys.argv) > 1 else 21.0      # above PCB top; worst case, measure and lower
CLEAR = 0.5
LID_T = 2.0
CTRL_TOP = PCB_TOP + 16.9                                         # socketed controller top 34.42
X0, X1 = 120.1, 143.75                                            # key-side edge .. board-edge outer rim
Y_FRONT_OUT, Y_FRONT_IN, Y_BACK, Y_STRIP_END = 69.65, 71.25, 120.0, 110.25
WALL = 1.6
WIN = (124.4, 135.4, 81.7, 111.7)                                  # OLED glass window x0 x1 y0 y1
OLED_PCB = (123.9, 135.9, 74.7, 113.1)                             # OLED module footprint
R_OUT = 2.4
Y_PLUG = 113.1                                                      # plug envelope starts y 113.4 (clearance.py); keep 0.2 + margin


def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0)); b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return b


def prism(poly, z0, z1):
    parts = getattr(poly, 'geoms', [poly])
    ms = []
    for p in parts:
        m = trimesh.creation.extrude_polygon(p, z1 - z0, engine='triangle'); m.apply_translation((0, 0, z0)); ms.append(m)
    return ms[0] if len(ms) == 1 else trimesh.boolean.union(ms, engine='manifold')


def rrect(x0, x1, y0, y1, r):
    return sbox(x0, y0, x1, y1).buffer(-r, join_style=1).buffer(r, join_style=1, resolution=24)


def base(lid_z0, lid_z1, wall_z1, y_back=Y_BACK):
    """lid + side wall + front wall + locating lips. wall_z1 = underside of the lowest lid (walls run PLATE_TOP .. wall_z1)."""
    lid = prism(rrect(X0, X1, Y_FRONT_OUT, y_back, R_OUT), lid_z0, lid_z1)
    side = box(X1 - 1.75, X1, Y_FRONT_OUT, Y_STRIP_END, PLATE_TOP, wall_z1 + 0.01)
    front = box(X0, X1, Y_FRONT_OUT, Y_FRONT_IN, PLATE_TOP, wall_z1 + 0.01)
    lip_f = box(122.4, 137.4, Y_FRONT_IN - 0.01, 72.15, PLATE_TOP - 1.5, PLATE_TOP + 0.01)
    lip_s = box(137.9, 138.75, Y_FRONT_IN - 0.01, 79.1, PLATE_TOP - 1.5, PLATE_TOP + 0.01)
    return [lid, side, front, lip_f, lip_s]


def window(z0, z1):
    x0, x1, y0, y1 = WIN
    return prism(rrect(x0, x1, y0, y1, 0.8), z0, z1)


def concept_A():
    lz0 = PCB_TOP + OLED_TOP + CLEAR
    m = trimesh.boolean.union(base(lz0, lz0 + LID_T, lz0), engine='manifold')
    return trimesh.boolean.difference([m, window(lz0 - 1, lz0 + LID_T + 1)], engine='manifold'), lz0 + LID_T


def concept_B():
    top = CAP_TOP
    lz0 = top - LID_T
    m = trimesh.boolean.union(base(lz0, top, lz0), engine='manifold')
    return trimesh.boolean.difference([m, window(lz0 - 1, top + 1)], engine='manifold'), top


def concept_C():
    low0 = CTRL_TOP + CLEAR                                       # low lid just over the controller
    pod0 = PCB_TOP + OLED_TOP + CLEAR
    parts = base(low0, low0 + LID_T, low0, y_back=Y_PLUG)           # low lid stops where the USB-C plug body leaves the board
    x0, x1, y0, y1 = OLED_PCB
    inner = rrect(x0 - 0.8, x1 + 0.8, y0 - 0.8, y1 + 0.8, 1.2)
    outer = inner.buffer(WALL, join_style=1)
    pod_wall = prism(outer.difference(inner).intersection(sbox(0, 0, 200, Y_PLUG)), low0, pod0 + 0.01)   # no pod wall in the plug zone
    pod_lid = prism(outer, pod0, pod0 + LID_T)
    m = trimesh.boolean.union(parts + [pod_wall, pod_lid], engine='manifold')
    cut = [prism(inner, low0 - 1, pod0 + 0.01), window(pod0 - 1, pod0 + LID_T + 1)]
    return trimesh.boolean.difference([m] + cut, engine='manifold'), pod0 + LID_T


def main():
    out = HERE / 'one-piece'
    for name, f in (('A', concept_A), ('B', concept_B), ('C', concept_C)):
        m, top = f()
        m.export(out / f'sofle_v20_left_oled_cover_{name}.stl')
        print(f'concept {name}: top z {top:.2f} ({top - CAP_TOP:+.2f} vs caps), size {np.round(m.extents, 1).tolist()}, watertight {m.is_watertight}, bodies {len(m.split(only_watertight=False))}, vol {m.volume / 1000:.2f} cm3')


if __name__ == '__main__':
    main()
