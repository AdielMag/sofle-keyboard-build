"""Seam audit v2: trace every outer-wall loop (start -> next travel), map to the part frame, report where the HOOD-EXTERIOR loop starts per layer
and which loops are single-line (thin). usage: python seam_audit2.py <sliced.3mf>"""
import sys, zipfile, re, numpy as np, collections, trimesh
z = zipfile.ZipFile(sys.argv[1]); G = z.read('Metadata/plate_1.gcode').decode()
x = y = 0; feat = None; lz = 0; last = False; loops = []; cur = None
for line in G.splitlines():
    if line.startswith('; FEATURE:'): feat = line.split(':', 1)[1].strip(); last = False
    elif line.startswith('; Z_HEIGHT:'): lz = float(line.split(':')[1]); last = False
    elif line[:3] in ('G1 ', 'G0 ', 'G2 ', 'G3 '):
        m = dict(re.findall(r'([XYZE])(-?[\d.]+)', line)); nx = float(m.get('X', x)); ny = float(m.get('Y', y))
        xy = 'X' in m or 'Y' in m; ext = 'E' in m and float(m['E']) > 0 and xy
        if ext and feat == 'Outer wall':
            if not last: cur = [(x, y)]; loops.append((lz, cur))
            cur.append((nx, ny))
        if xy: last = ext
        x, y = nx, ny
part = lambda p: np.column_stack([p[:, 1], -p[:, 0]])
allp = part(np.array([q for _, l in loops for q in l]))
st = trimesh.load('one-piece/sofle_v20_left_keyplate_hood_1.stl'); off = st.bounds[:, :2].mean(0) - (allp.min(0) + allp.max(0)) / 2
rep = collections.defaultdict(list)
for lz, l in loops:
    P = part(np.array(l)) + off; lo, hi = P.min(0), P.max(0)
    if lz <= 1.81 or lo[0] < 115 or hi[0] > 146 or lo[1] < 65: continue
    closed = np.linalg.norm(P[0] - P[-1]) < 0.6
    kind = 'HOOD-EXTERIOR' if (hi[0] - lo[0] > 24.0 and hi[1] - lo[1] > 48) else ('cavity/inner' if hi[0] - lo[0] > 15 else 'small (window/port)')
    rep[(kind, round(P[0, 0], 1), round(P[0, 1], 1), closed)].append(lz)
for (k, a, b, c), v in sorted(rep.items(), key=lambda t: (t[0][0], min(t[1]))):
    print(f'  {k:20s} start x {a:6.1f} y {b:6.1f} closed {c!s:5s}: {len(v):2d} layers z {min(v):.1f}..{max(v):.1f}')
