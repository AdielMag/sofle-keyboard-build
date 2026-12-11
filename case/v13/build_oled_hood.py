"""Left OLED / controller hood for Sofle V13 (worst-case height, no caliper data).

The hood sits on the left keyplate top (case z 25.82), around the widened controller opening.
- Open on the key side: the caps of SW1/SW7/SW13 are 1.45 mm from the controller, so there is no room for a wall.
- Open at the back, for the USB-C plug.
- Wall on the board-edge side and at the front; the lid has a window over the OLED glass.
- A short locating lip drops into the opening at the front corner, away from the socket rows.
- Retention: two strips of thin VHB / removable tape under the side and front walls, so the hood
  comes off to swap the socketed controller.

Worst-case stack (mm above PCB top, PCB top = case z 20.82):
  socket 8.9 + spacer 2.6 + seat gap 0.5 + board 1.6 + top-mount USB-C 3.3 = 16.9  (controller top)
  OLED module (PCB + glass) 4.0 on top of that                               = 20.9 -> OLED_TOP 21.0
Lower OLED_TOP once the real height is known (one ruler reading: PCB top -> OLED top).

Coordinates are case-local (left case STL frame). KiCad -> case: x = 230.427 - xk, y = 151.745 - yk.
Output: one-piece/sofle_v13_left_oled_hood.stl, Z-up, min corner at the origin. The assembly offset is printed.
Print lid-down (flip), no supports needed.
"""
from pathlib import Path
import trimesh

HERE = Path(__file__).resolve().parent
PCB_TOP = 20.82
PLATE_TOP = 25.82
OLED_TOP = 21.0          # worst case, above PCB top
CLEAR = 0.5
LID_T = 2.0
WALL = 1.6


def kx(x): return 230.427 - x
def ky(y): return 151.745 - y


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def build(oled_top=OLED_TOP):
    lid_z0 = PCB_TOP + oled_top + CLEAR
    lid_z1 = lid_z0 + LID_T
    X_OPEN = kx(110.5)                 # key side, open (case x 119.93)
    X_IN = kx(91.7)                    # interior edge, board-edge side (case x 138.73)
    X_OUT = X_IN + WALL
    Y_FRONT_IN = ky(80.5)              # front edge of the plate opening (case y 71.25)
    Y_FRONT_OUT = Y_FRONT_IN - WALL
    Y_BACK = 120.0                     # case back edge is y 121.7
    parts = [
        box(X_OPEN, X_OUT, Y_FRONT_OUT, Y_BACK, lid_z0, lid_z1),                 # lid
        box(X_IN, X_OUT, Y_FRONT_OUT, Y_BACK, PLATE_TOP, lid_z0),                # side wall
        box(X_OPEN, X_OUT, Y_FRONT_OUT, Y_FRONT_IN, PLATE_TOP, lid_z0),          # front wall
        box(kx(108.0), kx(93.0), Y_FRONT_IN, ky(79.6), PLATE_TOP - 1.5, PLATE_TOP + 0.01),   # front lip
        box(kx(92.55), X_IN, Y_FRONT_IN, ky(72.6), PLATE_TOP - 1.5, PLATE_TOP + 0.01),       # side lip, ahead of the sockets
    ]
    hood = trimesh.boolean.union(parts, engine='manifold')
    window = box(kx(106.0), kx(95.0), ky(70.0), ky(40.0), lid_z0 - 1, lid_z1 + 1)   # OLED glass window 11 x 30
    hood = trimesh.boolean.difference([hood, window], engine='manifold')
    return hood


if __name__ == '__main__':
    h = build()
    off = h.bounds[0].copy()
    out = h.copy(); out.apply_translation(-off)
    p = HERE / 'one-piece' / 'sofle_v13_left_oled_hood.stl'
    out.export(p)
    e = h.extents
    print(f'hood: watertight={h.is_watertight} vol={h.volume/1000:.2f} cm3 size {e[0]:.2f} x {e[1]:.2f} x {e[2]:.2f}')
    print('assembly offset (case-local, add to STL coords):', [round(v, 3) for v in off])
    print('case z range', round(h.bounds[0][2], 2), '..', round(h.bounds[1][2], 2))
