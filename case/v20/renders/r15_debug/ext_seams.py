"""All outer-wall loop starts that sit on the HOOD'S OUTSIDE FACE (path centre 0.1..0.33 from the face). usage: ext_seams.py <sliced.3mf>"""
import sys, zipfile, re, numpy as np, collections
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '.')
import build_left_keyplate_hood as HB
from shapely.geometry import Point
G = zipfile.ZipFile(ARGS[0]).read('Metadata/plate_1.gcode').decode()
OFF = np.array([-51.314, 188.846]); part = lambda x, y: np.array([y, -x]) + OFF
H = HB._outline(); x = y = 0; feat = None; lz = 0; last = False; out = collections.defaultdict(list)
for line in G.splitlines():
    if line.startswith('; FEATURE:'): feat = line.split(':', 1)[1].strip(); last = False
    elif line.startswith('; Z_HEIGHT:'): lz = float(line.split(':')[1]); last = False
    elif line[:3] in ('G1 ', 'G0 ', 'G2 ', 'G3 '):
        m = dict(re.findall(r'([XYE])(-?[\d.]+)', line)); nx = float(m.get('X', x)); ny = float(m.get('Y', y))
        xy = 'X' in m or 'Y' in m; ext = 'E' in m and float(m['E']) > 0 and xy
        if ext and not last and feat == 'Outer wall' and lz > 1.81:
            p = part(x, y); d = H.exterior.distance(Point(*p))
            if d < 0.33 and 110 < p[0] < 150: out[(round(p[0], 1), round(p[1], 1))].append(lz)
        if xy: last = ext
        x, y = nx, ny
side = lambda p: 'key face' if p[0] < HB.X0H + 0.5 else 'outer face' if p[0] > HB.X1H - 0.5 else 'low-y end' if p[1] < 70.5 else 'USB end' if p[1] > 117 else '?'
for k, v in sorted(out.items(), key=lambda t: min(t[1])): print(f'  x {k[0]:6.1f} y {k[1]:6.1f} ({side(k)}): {len(v):2d} layers z {min(v):.1f}..{max(v):.1f}')
print('total outside-face seam layers:', sum(map(len, out.values())))
