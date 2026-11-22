"""Snap finger layout + tunnel section -> renders/v21_snap.png"""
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

# Right plate snaps + tunnels
ax = fig.add_subplot(gs[0, 1]); Z = B.zones('right'); recs = B.snap_plan('right', Z)
for g, c in ((Z[0], 'k'), (Z[3], '#2f4f7f')):
    for p in G.polys(g): x, y = p.exterior.xy; ax.plot(x, y, c, lw=.8)
for ri, r in enumerate(recs):
    for g, c in ((r['finger'], 'g'), (r['slot'], 'r')):
        for p in G.polys(g): x, y = p.exterior.xy; ax.fill(x, y, c, alpha=.7)
    q = r['start'] + r['t'] * (r['a0'] + r['a1']) / 2 + r['n'] * 3; ax.text(q[0], q[1], str(ri), fontsize=7)
for px, py in WING_SCREWS:
    ax.plot(px, py, 'ro', ms=4)
    ax.add_patch(plt.Circle((px, py), TUNNEL_PILLAR_R, fill=False, ec='r', ls='--', lw=.8))
    ax.add_patch(plt.Circle((px, py), TUNNEL_R, fill=False, ec='b', ls=':', lw=.8))
ax.set_aspect('equal'); ax.set_title(f'right plate: {len(recs)} snaps + 4 bottom tunnels (red)'); ax.grid(lw=.2)

# Right case bottom view showing the 4 tunnel holes
ax = fig.add_subplot(gs[0, 2])
for p in G.polys(Z[0]): x, y = p.exterior.xy; ax.plot(x, y, 'k', lw=.8)
for x0, y0, x1, y1 in POCKETS['right']:
    for p in G.polys(G.rrect(x0, y0, x1, y1, POCKET_R)): x, y = p.exterior.xy; ax.plot(x, y, '#666', lw=.6)
for px, py in WING_SCREWS:
    ax.add_patch(plt.Circle((px, py), TUNNEL_R, color='b', alpha=.7))
    ax.text(px + 3, py, f'({px},{py}) d4.5', fontsize=8, color='b')
ax.set_aspect('equal'); ax.set_xlim(-5, 75); ax.set_ylim(25, 125); ax.set_title('case underside: 4x d4.5 mm tunnels'); ax.grid(lw=.2)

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

# Right tunnel cross section through (6.0, 39.0)
ax = fig.add_subplot(gs[1, 2]); py0 = 39.0
for nm, col in (('case', '#8a8f98'), ('keyplate', '#2f4f7f'), ('trackpad_cover', '#d9822b')):
    m = trimesh.load(HERE / 'one-piece' / f'sofle_v21_right_{nm}.stl')
    sec = m.section(plane_origin=[0, py0, 0], plane_normal=[0, 1, 0])
    for l in sec.discrete:
        ax.add_patch(MP(np.column_stack([l[:, 0], l[:, 2]]), closed=True, fc=col, ec='k', lw=.4, alpha=.9))
# Draw M2x5 screw stack
px0 = 6.0
ax.plot([px0 - 1.8, px0 + 1.8], [TUNNEL_SHELF_Z - 1.2, TUNNEL_SHELF_Z - 1.2], 'r-', lw=2)
ax.plot([px0, px0], [TUNNEL_SHELF_Z, TUNNEL_SHELF_Z + 5.0], 'r-', lw=2)
ax.set_xlim(px0 - 8, px0 + 15); ax.set_ylim(-1, 24); ax.set_aspect('equal'); ax.grid(lw=.2)
ax.set_title(f'tunnel cross section at y={py0} (x={px0}: red=M2x5 screw)')

plt.tight_layout(); plt.savefig(HERE / 'renders' / 'v21_snap.png', dpi=70); print('snap plot ok')
