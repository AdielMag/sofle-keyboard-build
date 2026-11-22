"""Snap finger layout + cross-sections -> renders/v21_snap.png"""
import sys, numpy as np, trimesh
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import build_v21 as B, geom as G
from params import *

fig = plt.figure(figsize=(24, 14)); gs = fig.add_gridspec(2, 3, height_ratios=[1.3, 1])

# Left plate snaps
ax = fig.add_subplot(gs[0, 0]); Z = B.zones('left'); recs = B.snap_plan('left', Z)
for g, c in ((Z[0], 'k'), (Z[3], '#2f4f7f')):
    for p in G.polys(g): x, y = p.exterior.xy; ax.plot(x, y, c, lw=.8)
for ri, r in enumerate(recs):
    for g, c in ((r['finger'], 'g'), (r['slot'], 'r')):
        for p in G.polys(g): x, y = p.exterior.xy; ax.fill(x, y, c, alpha=.7)
    q = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2 + r['n'] * 3; ax.text(q[0], q[1], str(ri), fontsize=7)
ax.set_aspect('equal'); ax.set_title(f'left plate: {len(recs)} snap fingers'); ax.grid(lw=.2)

# Right plate snaps
ax = fig.add_subplot(gs[0, 1]); Z = B.zones('right'); recs = B.snap_plan('right', Z)
for g, c in ((Z[0], 'k'), (Z[3], '#2f4f7f')):
    for p in G.polys(g): x, y = p.exterior.xy; ax.plot(x, y, c, lw=.8)
for ri, r in enumerate(recs):
    for g, c in ((r['finger'], 'g'), (r['slot'], 'r')):
        for p in G.polys(g): x, y = p.exterior.xy; ax.fill(x, y, c, alpha=.7)
    q = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2 + r['n'] * 3; ax.text(q[0], q[1], str(ri), fontsize=7)
for px, py in WING_SCREWS:
    ax.plot(px, py, 'r+', ms=8); ax.add_patch(plt.Circle((px, py), WING_BOSS_R, fill=False, ec='r', ls='--', lw=.8))
ax.set_aspect('equal'); ax.set_title(f'right plate: {len(recs)} snaps + 4 wing bosses (red +)'); ax.grid(lw=.2)

# Right cover snaps
ax = fig.add_subplot(gs[0, 2]); co = B.cover_outline(Z[3]); cov_snaps = B.cover_snap_plan(Z[0], Z[2], co)
for g, c in ((Z[0], 'k'), (co, '#d9822b')):
    for p in G.polys(g): x, y = p.exterior.xy; ax.plot(x, y, c, lw=.8)
for ri, r in enumerate(cov_snaps):
    for g, c in ((r['finger'], 'g'), (r['slot'], 'r')):
        for p in G.polys(g): x, y = p.exterior.xy; ax.fill(x, y, c, alpha=.7)
    q = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2 + r['n'] * 3; ax.text(q[0], q[1], str(ri), fontsize=7)
for px, py in WING_SCREWS:
    ax.plot(px, py, 'kx', ms=6)
ax.set_aspect('equal'); ax.set_xlim(-5, 70); ax.set_ylim(25, 125); ax.set_title(f'right cover lid: {len(cov_snaps)} snaps in flange'); ax.grid(lw=.2)

# Left finger section
ax = fig.add_subplot(gs[1, 0]); r = B.snap_plan('left', B.zones('left'))[2]
mid = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2
for nm, col in (('case', '#8a8f98'), ('keyplate', '#2f4f7f')):
    m = trimesh.load(HERE / 'one-piece' / f'sofle_v21_left_{nm}.stl')
    sec = m.section(plane_origin=[mid[0], mid[1], 0], plane_normal=[r['t'][0], r['t'][1], 0])
    for l in sec.discrete:
        u = (l[:, :2] - mid) @ r['n']; ax.add_patch(MP(np.column_stack([u, l[:, 2]]), closed=True, fc=col, ec='k', lw=.4, alpha=.9))
ax.set_xlim(-7, 5); ax.set_ylim(PLATE_BOT - 3, WALL_TOP + 1.5); ax.set_aspect('equal'); ax.grid(lw=.2)
ax.set_title('left plate snap finger section')

# Right plate finger section
ax = fig.add_subplot(gs[1, 1]); r = B.snap_plan('right', B.zones('right'))[2]
mid = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2
for nm, col in (('case', '#8a8f98'), ('keyplate', '#2f4f7f')):
    m = trimesh.load(HERE / 'one-piece' / f'sofle_v21_right_{nm}.stl')
    sec = m.section(plane_origin=[mid[0], mid[1], 0], plane_normal=[r['t'][0], r['t'][1], 0])
    for l in sec.discrete:
        u = (l[:, :2] - mid) @ r['n']; ax.add_patch(MP(np.column_stack([u, l[:, 2]]), closed=True, fc=col, ec='k', lw=.4, alpha=.9))
ax.set_xlim(-7, 5); ax.set_ylim(PLATE_BOT - 3, WALL_TOP + 1.5); ax.set_aspect('equal'); ax.grid(lw=.2)
ax.set_title('right plate snap finger section')

# Right cover snap finger section
ax = fig.add_subplot(gs[1, 2]); r = cov_snaps[1]
mid = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2
for nm, col in (('case', '#8a8f98'), ('trackpad_cover', '#d9822b'), ('keyplate', '#2f4f7f')):
    m = trimesh.load(HERE / 'one-piece' / f'sofle_v21_right_{nm}.stl')
    sec = m.section(plane_origin=[mid[0], mid[1], 0], plane_normal=[r['t'][0], r['t'][1], 0])
    for l in sec.discrete:
        u = (l[:, :2] - mid) @ r['n']; ax.add_patch(MP(np.column_stack([u, l[:, 2]]), closed=True, fc=col, ec='k', lw=.4, alpha=.9))
ax.set_xlim(-7, 5); ax.set_ylim(PLATE_BOT - 2, CAP_TOP + 1.0); ax.set_aspect('equal'); ax.grid(lw=.2)
ax.set_title('right cover snap finger section (flange nub in wall groove)')

plt.tight_layout(); plt.savefig(HERE / 'renders' / 'v21_snap.png', dpi=70); print('snap plot ok')
