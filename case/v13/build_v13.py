"""Build Sofle V13 one-piece meshes from V12: PCB-height fix.

Why (see ../v12/fit-check/REPORT.md):
  The Outemu GTMX (MX bottom housing) needs plate-top -> PCB-top = 5.0 mm.
  V12 plate top is z 25.82, so the PCB (1.6 mm) must sit at z 19.22..20.82.
  The V12 M2 bosses rise to z 20.60, so they clash with the PCB by 1.38 mm.
  Bosses TH4/TH6 are also 0.36/0.17 mm off the Sofle RGB mount holes.
  The PCB hole is 4.1 mm and the keyplate spigot is 3.6 mm, so the spigot has
  only 0.25 mm radial play.

Changes (case-local mm; case z = keyplate-local z + KZ in the assembly):
  case:     cut all 5 boss tops from z 20.60 to z 19.22 (the PCB now rests on them).
            Deepen the M2 insert pilots (d 3.0) to z 15.2, so the 3 mm insert fits under the new top.
            Re-centre bosses TH4 and TH6 onto the KiCad hole centres.
  keyplate: lengthen the 5 spigots (d 3.6, bore 2.3) by 1.40 mm, down to case z 19.22.
            Re-centre spigot, plate hole and counterbore ring for TH4 and TH6.
            Shift the mesh +1.40 in z so the min corner is at the origin again.
            Assembly offset changes from 20.62 to 19.22.
  The trackpad cover is unchanged.

Rev 2: worst-case controller clearance (no caliper data, so the tallest plausible stack + 0.5 mm margin):
  left keyplate:  widen the controller/OLED opening from KiCad x 92.9..107.25 to 91.7..110.5.
                  The 8.5 mm socket rows (x 92.2..94.75 / 107.45..110.0) and the 17.8 mm controller
                  now pass through. Plate web to the next switch hole is 2.9 mm.
  right keyplate: pocket the trackpad-rim underside over the controller footprint + 0.5
                  (case x 42.4..61.0, y 80.8..114.83) up to case z 29.62. Worst controller top is z 29.12
                  (2.6 spacer + 0.8 solder gap + 1.6 board + 3.3 USB-C). The rim keeps 2.1 mm under the cover.

  case:           relieve boss tops wherever a Kailh MX hot-swap socket (14.53 x 6.75 x 1.85 mm under the
                  PCB, from the Kailh STEP) comes within 0.3 mm. On the right, TH3 overlapped SW1's socket by 0.75 mm;
                  the other bosses cleared their sockets by only 0.05..0.15 mm.

Run: python build_v13.py   (needs trimesh + manifold3d)
"""
from pathlib import Path
import numpy as np, trimesh

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'v12' / 'one-piece'
OUT = HERE / 'one-piece'
OUT.mkdir(exist_ok=True)

PCB_BOTTOM = 19.22          # plate top 25.82 - 5.0 - 1.6
KZ_V12 = 20.62              # keyplate z offset in the V12 assembly
EXT = KZ_V12 - PCB_BOTTOM   # 1.40 mm spigot extension
SEG = 96

# KiCad (Sofle RGB v2.1) -> case-local transforms, fitted on all 29 switch holes (rms 0.02 mm).
def kicad_to_case(side, x, y):
    return (x - 48.011, 151.745 - y) if side == 'right' else (230.427 - x, 151.745 - y)

KICAD_HOLES = {'TH3': (129.975, 57.075), 'TH4': (206.225, 61.775), 'TH5': (130.025, 97.575),
               'TH6': (206.175, 100.025), 'TH7': (103.0, 119.0)}
# V12 boss centres as measured on the meshes (case-local)
V12_BOSS = {
    'right': {'TH3': (81.997, 94.753), 'TH4': (157.997, 90.253), 'TH5': (81.997, 54.253),
              'TH6': (157.997, 51.753), 'TH7': (54.997, 32.753)},
    'left':  {'TH3': (100.419, 94.753), 'TH4': (24.419, 90.253), 'TH5': (100.419, 54.253),
              'TH6': (24.419, 51.753), 'TH7': (127.419, 32.753)},
}
RECENTRE = ('TH4', 'TH6')


def cyl(cx, cy, r, z0, z1):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=SEG)
    c.apply_translation((cx, cy, (z0 + z1) / 2))
    return c


def union(a, parts):
    return trimesh.boolean.union([a] + parts, engine='manifold')


def diff(a, parts):
    if not parts:
        return a
    if len(parts) > 1:
        parts = [trimesh.boolean.union(parts, engine='manifold')]
    return trimesh.boolean.difference([a] + parts, engine='manifold')


def build_case(side):
    m = trimesh.load(SRC / f'sofle_v12_onepiece_{side}_case.stl')
    cuts, adds, fills, pilots = [], [], [], []
    for th, (ox, oy) in V12_BOSS[side].items():
        nx, ny = kicad_to_case(side, *KICAD_HOLES[th]) if th in RECENTRE else (ox, oy)
        cuts.append(cyl(ox, oy, 3.75, PCB_BOTTOM, 21.0))           # boss top 20.60 -> 19.22
        if th in RECENTRE:
            adds.append(cyl(nx, ny, 3.5, 8.0, PCB_BOTTOM))          # new boss body at hole centre
            fills.append(cyl(ox, oy, 1.6, 16.0, PCB_BOTTOM))        # close old pilot
        pilots.append(cyl(nx, ny, 1.5, 15.2, PCB_BOTTOM + 0.5))     # d3.0 insert pilot, 4.5 mm deep (15.2 to PCB_BOTTOM + 0.5)
    m = diff(m, cuts)
    if adds:
        m = union(m, adds + fills)
    m = diff(m, pilots)
    m = diff(m, socket_reliefs(side))
    return m


# Kailh MX hot-swap socket outline, footprint-local (KiCad, y down), back-side variant; the front side mirrors x.
# From the Kailh STEP vertices (two lobes around the pins (-3.81,-2.54) / (2.54,-5.08), plus the bridge between them).
SOCKET_POLY = [(1.54, -6.76), (-0.9, -4.87), (-5.6, -4.87), (-7.89, -3.39), (-7.89, -1.7), (-6.1, -0.85), (-0.5, -0.85), (-0.49, -3.66), (2.82, -0.85), (6.65, -4.24), (6.65, -5.93), (4.81, -6.76)]
SOCKET_H = 1.85
RELIEF = 0.3


def socket_reliefs(side):
    """Socket boxes (+RELIEF) under the PCB, only where they come within 3.5 mm of a boss centre."""
    import sys, math
    from shapely.geometry import Point, Polygon
    sys.path.insert(0, str(HERE.parent / 'v12' / 'fit-check'))
    from pcbgeo import M
    sx = -1 if side == 'right' else 1       # right half shows the KiCad front side downward -> sockets on F.Cu, mirror x
    local = Polygon([(sx * x, y) for x, y in SOCKET_POLY]).buffer(RELIEF, join_style=2)
    bosses = [Point(kicad_to_case(side, *KICAD_HOLES[t])) for t in KICAD_HOLES]
    out = []
    for ref, m in M.items():
        if not ref.startswith('SW') or ref == 'SW25':
            continue
        a = math.radians(-m['rot'])         # KiCad rotation is CCW on screen with y down
        pts = [kicad_to_case(side, m['x'] + lx * math.cos(a) - ly * math.sin(a), m['y'] + lx * math.sin(a) + ly * math.cos(a))
               for lx, ly in local.exterior.coords[:-1]]
        poly = Polygon(pts).buffer(0)
        if not poly.exterior.is_ccw:
            poly = Polygon(list(poly.exterior.coords)[::-1])
        if min(poly.distance(b) for b in bosses) >= 3.5:
            continue
        pr = trimesh.creation.extrude_polygon(poly, SOCKET_H + RELIEF + 0.01)
        pr.apply_translation((0, 0, PCB_BOTTOM - SOCKET_H - RELIEF))
        out.append(pr)
    print(f'  {side}: {len(out)} socket reliefs')
    return out


def build_keyplate(side):
    m = trimesh.load(SRC / f'sofle_v12_onepiece_{side}_keyplate.stl')   # local z: spigot tip 0, plate 3.4..5.2
    cuts, adds, bores = [], [], []
    for th, (ox, oy) in V12_BOSS[side].items():
        nx, ny = kicad_to_case(side, *KICAD_HOLES[th]) if th in RECENTRE else (ox, oy)
        if th in RECENTRE:
            cuts += [cyl(ox, oy, 2.95, -1.0, 3.40),     # old spigot + shoulder below the plate
                     cyl(ox, oy, 2.95, 5.20, 6.5)]      # old counterbore ring above the plate
            adds += [cyl(ox, oy, 2.85, 3.38, 5.20),     # fill old plate hole / counterbore
                     cyl(nx, ny, 2.80, 2.50, 3.42),     # new shoulder d5.6
                     cyl(nx, ny, 2.80, 5.18, 5.90)]     # new counterbore ring d5.6 to local 5.90
            adds.append(cyl(nx, ny, 1.80, -EXT, 2.55))  # spigot d3.6, now down to case z 19.22
            bores += [cyl(nx, ny, 1.15, -EXT - 0.5, 4.12),  # screw clearance d2.3
                      cyl(nx, ny, 1.70, 4.10, 4.62),        # d3.4 step
                      cyl(nx, ny, 2.25, 4.60, 6.5)]         # d4.5 head recess
        else:
            # Not recentred: extend spigot tip downward by EXT and drill screw clearance
            adds.append(cyl(nx, ny, 1.80, -EXT, 0.5))
            bores.append(cyl(nx, ny, 1.15, -EXT - 0.5, 0.6))
    if cuts:
        m = diff(m, cuts)
    m = union(m, adds)
    m = diff(m, bores)
    m.apply_translation((0, 0, EXT))                    # min corner back to z = 0; file z = case z - PCB_BOTTOM
    m = diff(m, [box_case(*MCU_CUT[side])])
    return m


# Rev 2 controller cut-outs, case-local (x0, x1, y0, y1, z0, z1), case z
MCU_CUT = {
    'left':  (230.427 - 110.5, 230.427 - 91.7, 151.745 - 80.5, 126.0, 0.0, 40.0),    # through all (y0 aligned to hood lip Y_FRONT_IN 80.5)
    'right': (42.4, 61.0, 151.745 - 70.44 - 0.5, 126.0, 0.0, 29.62),                 # pocket over controller and USB plug path
}


def box_case(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - PCB_BOTTOM))
    return b


def report(name, m):
    b = m.bounds
    print(f'{name}: watertight={m.is_watertight} vol={m.volume/1000:.2f} cm3 '
          f'bbox=({b[1][0]-b[0][0]:.2f} x {b[1][1]-b[0][1]:.2f} x {b[1][2]-b[0][2]:.2f}) min={np.round(b[0],3).tolist()}')


if __name__ == '__main__':
    for side in ('left', 'right'):
        c = build_case(side); c.export(OUT / f'sofle_v13_onepiece_{side}_case.stl'); report(f'{side} case', c)
        k = build_keyplate(side); k.export(OUT / f'sofle_v13_onepiece_{side}_keyplate.stl'); report(f'{side} keyplate', k)
    import shutil
    shutil.copy(SRC / 'sofle_v9_right_trackpad_cover_1p0.stl', OUT / 'sofle_v9_right_trackpad_cover_1p0.stl')
    print('assembly: keyplate z offset in case =', PCB_BOTTOM)
