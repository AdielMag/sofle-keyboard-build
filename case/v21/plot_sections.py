"""Cross-section sheet of the V21 parts (+ component envelopes) -> renders/v21_sections.png"""
import sys, os
from pathlib import Path
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from params import *
OP = HERE / 'one-piece'; (HERE / 'renders').mkdir(exist_ok=True)
COL = {'case': '#8a8f98', 'keyplate': '#2f4f7f', 'trackpad_cover': '#c9a227'}


def part(side, n):
    p = OP / f'sofle_v21_{side}_{n}.stl'
    return trimesh.load(p) if p.exists() else None


def cut(ax, m, axis, val, color):
    if m is None: return
    n = [0, 0, 0]; n[axis] = 1; o = [0, 0, 0]; o[axis] = val
    s = m.section(plane_origin=o, plane_normal=n)
    if s is None: return
    for l in s.discrete:
        h = 0 if axis == 1 else 1
        xy = np.column_stack([l[:, h], l[:, 2]])
        ax.add_patch(MP(xy, closed=True, fc=color, ec='k', lw=0.3, alpha=0.9))


def env(ax, a0, a1, z0, z1, c, lbl):
    ax.add_patch(Rectangle((a0, z0), a1 - a0, z1 - z0, fill=False, ec=c, lw=0.8, ls='--'))
    ax.text(a0, z1 + 0.2, lbl, color=c, fontsize=6)


SECTIONS = [('right', 1, 94.67, 'right y=94.67 (TH3 boss, MCU, wing)'), ('right', 1, 73.7, 'right y=73.7 (battery, RSW1 row)'),
            ('right', 0, 61.0, 'right x=61.0 (cover key edge)'), ('right', 0, 53.79, 'right x=53.79 (USB slot)'),
            ('left', 1, 94.67, 'left y=94.67 (TH3 over pocket, hood)'), ('left', 1, 63.7, 'left y=63.7 (battery)'),
            ('left', 0, 130.9, 'left x=130.9 (hood, USB slot)'), ('left', 1, 32.75, 'left y=32.75 (TH7 over pocket)')]
fig, axs = plt.subplots(len(SECTIONS), 1, figsize=(22, 4.2 * len(SECTIONS)))
for ax, (side, axis, val, title) in zip(axs, SECTIONS):
    for n in ('case', 'keyplate', 'trackpad_cover'): cut(ax, part(side, n), axis, val, COL[n])
    lo, hi = (0, 185) if axis == 1 else (0, 125)
    env(ax, lo, hi, PCB_BOT, PCB_TOP, 'g', 'PCB')
    env(ax, lo, hi, PCB_BOT - SOCKET_H, PCB_BOT, 'm', 'sockets (zone)')
    env(ax, lo, hi, PLATE_TOP, CAP_TOP, '0.6', 'caps zone')
    bx0, by0, bx1, by1 = BATTERY[side]
    a0, a1 = (bx0, bx1) if axis == 1 else (by0, by1)
    inside = (by0 <= val <= by1) if axis == 1 else (bx0 <= val <= bx1)
    if inside: env(ax, a0, a1, BAT_FLOOR, BAT_FLOOR + BAT_T, 'r', 'battery')
    ax.set_xlim(lo, hi); ax.set_ylim(-1, 30); ax.set_aspect('equal'); ax.grid(True, lw=0.2); ax.set_title(title, fontsize=9)
plt.tight_layout(); plt.savefig(HERE / 'renders' / 'v21_sections.png', dpi=80)
print('ok')
