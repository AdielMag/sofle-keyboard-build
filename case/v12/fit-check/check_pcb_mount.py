"""Check the PCB plane against the case bosses and keyplate spigots, for V12 and V13.

PCB plane = plate top - 5.0 (GTMX/MX) - 1.6 (PCB) -> z 19.22..20.82 (case-local).
Usage: python check_pcb_mount.py
"""
import numpy as np
from shapely.geometry import Point
from meshlib import load, section, polys, column
from pcbgeo import outline, Tgeom, T, M

PLATE_TOP = 25.82
PCB_T = 1.6
PCB_TOP = PLATE_TOP - 5.0
PCB_BOT = PCB_TOP - PCB_T
KZ = {'v12': 20.62, 'v13': 19.22}
HOLE_R = 4.1 / 2
HOLES = ['TH3', 'TH4', 'TH5', 'TH6', 'TH7']


def spigot_centres(key, kz):
    """Spigot centroids just above the spigot tip (the tip is at keyplate-local z 0)."""
    g = section(key, 0.3)
    return [(p.exterior.centroid.x, p.exterior.centroid.y, p.exterior.length / (2 * np.pi)) for p in polys(g) if p.area < 40]


for ver in ('v12', 'v13'):
    print(f'===== {ver}  (PCB z {PCB_BOT:.2f}..{PCB_TOP:.2f}, keyplate offset {KZ[ver]})')
    for side in ('left', 'right'):
        c = load(f'{side}_case', ver); k = load(f'{side}_key', ver)
        pcb = Tgeom(side, outline)
        clash = max((section(c, z).intersection(pcb).area for z in np.arange(PCB_BOT + 0.05, PCB_TOP, 0.2)), default=0)
        sp = spigot_centres(k, KZ[ver])
        print(f' {side}: case solid inside PCB slab: {clash:.1f} mm2 (should be 0)')
        for th in HOLES:
            hx, hy = T(side, M[th]['x'], M[th]['y'])
            s = min(sp, key=lambda q: np.hypot(q[0] - hx, q[1] - hy))
            off = np.hypot(s[0] - hx, s[1] - hy)
            play = HOLE_R - s[2] - off
            top = column(c, hx + 2.7, hy)[0] if column(c, hx + 2.7, hy) else None   # boss ring top
            pil = [z for z in column(c, hx, hy) if z < 20.9]
            tip = KZ[ver]
            print(f'   {th}: hole ({hx:7.2f},{hy:6.2f}) spigot r {s[2]:.2f} off {off:.3f} -> radial play {play:+.3f} mm'
                  f' | boss top {top} | pilot floor {pil[0] if pil else None} depth {top - pil[0] if pil and top else None}'
                  f' | spigot tip z {tip:.2f} (boss gap {tip - top if top else None})')
