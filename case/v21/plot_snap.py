"""Snap finger layout + cross-section through one nub/groove -> renders/v21_snap.png"""
import sys, numpy as np, trimesh
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import build_v21 as B, geom as G
from params import *
fig = plt.figure(figsize=(22, 12)); gs = fig.add_gridspec(2, 2, height_ratios=[1.3, 1])
for k, side in enumerate(('left', 'right')):
    ax = fig.add_subplot(gs[0, k]); Z = B.zones(side); recs = B.snap_plan(side, Z)
    for g, c in ((Z[0], 'k'), (Z[3], '#2f4f7f')):
        for p in G.polys(g): x, y = p.exterior.xy; ax.plot(x, y, c, lw=.8)
    for ri, r in enumerate(recs):
        for g, c in ((r['finger'], 'g'), (r['slot'], 'r')):
            for p in G.polys(g): x, y = p.exterior.xy; ax.fill(x, y, c, alpha=.7)
        q = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2 + r['n'] * 3; ax.text(q[0], q[1], str(ri), fontsize=7)
    ax.set_aspect('equal'); ax.set_title(f'{side}: {len(recs)} snap fingers (green = finger, red = slot)'); ax.grid(lw=.2)
for k, side in enumerate(('left', 'right')):
    ax = fig.add_subplot(gs[1, k]); Z = B.zones(side); r = B.snap_plan(side, Z)[2]
    mid = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2
    for nm, col in (('case', '#8a8f98'), ('keyplate', '#2f4f7f')):
        m = trimesh.load(HERE / 'one-piece' / f'sofle_v21_{side}_{nm}.stl')
        sec = m.section(plane_origin=[mid[0], mid[1], 0], plane_normal=[r['t'][0], r['t'][1], 0])
        for l in sec.discrete:
            u = (l[:, :2] - mid) @ r['n']; ax.add_patch(MP(np.column_stack([u, l[:, 2]]), closed=True, fc=col, ec='k', lw=.4, alpha=.9))
    ax.set_xlim(-7, 5); ax.set_ylim(PLATE_BOT - 3, WALL_TOP + 1.5); ax.set_aspect('equal'); ax.grid(lw=.2)
    ax.set_title(f'{side} finger #2 section (u: outward from plate edge, mm; wall at right)')
plt.tight_layout(); plt.savefig(HERE / 'renders' / 'v21_snap.png', dpi=70); print('ok')
