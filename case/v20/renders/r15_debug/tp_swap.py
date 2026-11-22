import sys, zipfile, re, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f, out = sys.argv[1], sys.argv[2]
G = zipfile.ZipFile(f).read('Metadata/plate_1.gcode').decode()
ZS = (3.0, 5.0, 8.0, 11.0); segs = {zz: [] for zz in ZS}; starts = {zz: [] for zz in ZS}
x = y = 0; feat = None; lz = 0; last = False
for line in G.splitlines():
    if line.startswith('; FEATURE:'): feat = line.split(':', 1)[1].strip(); last = False
    elif line.startswith('; Z_HEIGHT:'): lz = round(float(line.split(':')[1]), 2); last = False
    elif line[:3] in ('G1 ', 'G0 ', 'G2 ', 'G3 '):
        m = dict(re.findall(r'([XYZE])(-?[\d.]+)', line)); nx = float(m.get('X', x)); ny = float(m.get('Y', y))
        xy = 'X' in m or 'Y' in m; ext = 'E' in m and float(m['E']) > 0 and xy
        if lz in segs and ext and feat in ('Outer wall', 'Inner wall', 'Gap infill'):
            segs[lz].append((x, y, nx, ny, feat))
            if not last and feat == 'Outer wall': starts[lz].append((x, y))
        if xy: last = ext
        x, y = nx, ny
allp = np.array([[s[0], s[1]] for v in segs.values() for s in v])
st = trimesh.load('one-piece/sofle_v20_left_keyplate_hood_1.stl')
# calibrate: plate->part rotation, offset from the 3.0 layer hood outer wall vs the known key face x 119.23 / low-y face 69.65
part = lambda px, py: (py, -px)
sec = {zz: st.section(plane_origin=[0, 0, zz - 0.1], plane_normal=[0, 0, 1]).to_2D(to_2D=np.eye(4))[0] for zz in ZS}
# offset: match mesh bbox centre of whole part to the toolpath bbox centre (outer walls are 0.21 in on every side)
G2 = np.array([part(*p) for p in allp]); 
OW = []
x = y = 0; feat = None
for line in G.splitlines():
    if line.startswith('; FEATURE:'): feat = line.split(':', 1)[1].strip()
    elif line[:3] in ('G1 ', 'G2 ', 'G3 ') and feat == 'Outer wall':
        m = dict(re.findall(r'([XY])(-?[\d.]+)', line))
        if m: OW.append(part(float(m.get('X', 0)), float(m.get('Y', 0))))
OW = np.array(OW); OW = OW[(np.abs(OW) > 1).all(1)]
off = st.bounds[:, :2].mean(0) - (OW.min(0) + OW.max(0)) / 2
cols = {'Outer wall': 'r', 'Inner wall': 'orange', 'Gap infill': 'm'}
fig, ax = plt.subplots(2, 4, figsize=(24, 12)); ax = ax[::-1]
for j, zz in enumerate(ZS):
    for i, (x0, x1, y0, y1, t) in enumerate(((117.5, 124.5, 113.5, 121.5, 'key/USB (Bambu bottom-left)'), (117.5, 124.5, 68.5, 75.5, 'key/low-y (Bambu bottom-right)'))):
        a = ax[i, j]
        for e in sec[zz].discrete: a.plot(e[:, 0], e[:, 1], 'k-', lw=0.8)
        for s in segs[zz]:
            p0 = np.array(part(s[0], s[1])) + off; p1 = np.array(part(s[2], s[3])) + off
            a.plot([p0[0], p1[0]], [p0[1], p1[1]], '-', color=cols[s[4]], lw=2.5, alpha=.7)
        for s in starts[zz]:
            p = np.array(part(*s)) + off; a.plot(p[0], p[1], 'o', ms=10, mfc='none', mec='b', mew=2)
        a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect('equal'); a.grid(alpha=.3); a.set_title(f'{t} z{zz}')
plt.tight_layout(); plt.savefig(out, dpi=45); print('saved', np.round(off, 3))
