"""Seam audit: every outer-wall loop start in the hood area, classified exterior face vs inside. usage: seam_audit.py <sliced.3mf> <tag>"""
import sys, zipfile, re, numpy as np, collections, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '.'); import build_left_keyplate_hood as HB
from shapely.geometry import Point
z = zipfile.ZipFile(ARGS[0]); M = z.read('3D/3dmodel.model').decode()
tr = [float(v) for v in re.search(r'<item [^>]*transform="([^"]+)"', M).group(1).split()]
G = z.read('Metadata/plate_1.gcode').decode()
A = np.array([[tr[0], tr[3]], [tr[1], tr[4]]]); t = np.array([tr[9], tr[10]])
# mesh in the 3mf may be re-centred: fit offset from outer-wall extents vs STL extents below
x = y = 0; feat = None; lz = 0; last = False; starts = []; ow = []
for line in G.splitlines():
    if line.startswith('; FEATURE:'): feat = line.split(':', 1)[1].strip(); last = False
    elif line.startswith('; Z_HEIGHT:'): lz = float(line.split(':')[1]); last = False
    elif line[:3] in ('G1 ', 'G0 ', 'G2 ', 'G3 '):
        m = dict(re.findall(r'([XYZEIJ])(-?[\d.]+)', line)); nx = float(m.get('X', x)); ny = float(m.get('Y', y))
        xy = 'X' in m or 'Y' in m; ext = 'E' in m and float(m['E']) > 0 and xy
        if ext and feat == 'Outer wall':
            if not last: starts.append((x, y, lz))
            ow.append((nx, ny, lz))
        if xy: last = ext
        x, y = nx, ny
def part(p): p = np.asarray(p); return np.column_stack([p[:, 1], -p[:, 0]])   # Bambu turned the part 90 deg CCW: part x = plate y + c, part y = -plate x + c
O = part(ow); S = np.array(starts)
import trimesh; st = trimesh.load('one-piece/sofle_v20_left_keyplate_hood_1.stl')
off = (st.bounds[0, :2] + st.bounds[1, :2]) / 2 - (O.min(0) + O.max(0)) / 2; P = part(S) + off; O = O + off
print('outer-wall extents in part frame', O.min(0).round(2), O.max(0).round(2), 'stl', st.bounds[:, :2].round(2).tolist())
H = HB._outline(); cav_x0 = HB.KEY_STEPS[0][1]
rows = []
for (px, py), zz in zip(P, S[:, 2]):
    if not (110 < px < 150 and 62 < py < 125) or zz <= 1.81: continue
    d_ext = H.exterior.distance(Point(px, py)); inside = H.contains(Point(px, py))
    rows.append((round(px, 1), round(py, 1), zz, 'EXTERIOR' if d_ext < 0.45 else 'inside'))
c = collections.defaultdict(list)
for a, b, zz, k in rows: c[(a, b, k)].append(zz)
for (a, b, k), v in sorted(c.items(), key=lambda t: (t[0][2], -len(t[1]))): print(f'  {k:8s} x {a:6.1f} y {b:6.1f}: {len(v):2d} layers z {min(v):.1f}..{max(v):.1f}')
print('EXTERIOR seam layers:', sum(len(v) for (a, b, k), v in c.items() if k == 'EXTERIOR'))
