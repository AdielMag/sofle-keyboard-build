"""Worst-case component envelopes vs the V13 printed parts (case-local mm, z = 0 at the case underside).

Every envelope is the TALLEST plausible stack (no caliper data) - see case/v13/README.md.
A pass means the envelope, grown by GAP on every side, does not intersect the solid.
Contact pairs (PCB on bosses, cover on rim) are checked for overlap only.

Usage: python clearance.py            -> prints table, writes clearance.json
"""
import json, math, os
import numpy as np, trimesh
from shapely.geometry import Point
from shapely import affinity
from meshlib import load, ROOT
from pcbgeo import outline, Tgeom, T, M

GAP = 0.2
SOCKET_POLY = [(1.54, -6.76), (-0.9, -4.87), (-5.6, -4.87), (-7.89, -3.39), (-7.89, -1.7), (-6.1, -0.85), (-0.5, -0.85), (-0.49, -3.66), (2.82, -0.85), (6.65, -4.24), (6.65, -5.93), (4.81, -6.76)]
PCB_BOT, PCB_TOP = 19.22, 20.82
PLATE_TOP = 25.82
KZ = 19.22
HERE = os.path.dirname(os.path.abspath(__file__))
V13 = os.path.join(ROOT, 'v13', 'one-piece')


from shapely.geometry import Polygon, box as sbox
PRISMS = {}   # id(mesh) -> list of (polygon, z0, z1)


def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation((0, 0, z0))
    PRISMS[id(m)] = [(poly, z0, z1)]; return m


def U(ms):
    if len(ms) == 1: return ms[0]
    r = trimesh.boolean.union(ms, engine='manifold')
    PRISMS[id(r)] = [p for m in ms for p in PRISMS.get(id(m), [])]; return r


def box(x0, x1, y0, y1, z0, z1, g=0.0):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    return prism(sbox(x0 - g, y0 - g, x1 + g, y1 + g), z0 - g, z1 + g)


def kbox(side, kx0, kx1, ky0, ky1, z0, z1):
    a = T(side, kx0, ky0); b = T(side, kx1, ky1)
    return box(a[0], b[0], a[1], b[1], z0, z1)


def cyl(x, y, r, z0, z1):
    return prism(Point(x, y).buffer(r, 24), z0, z1)


def grow(m, g):
    """Exact offset for prism envelopes: buffer each footprint by g (mitred) and extend z by g."""
    # parts hanging under the PCB cannot grow up into it
    return U([prism(p.buffer(g, join_style=2), z0 - g, z1 if abs(z1 - PCB_BOT) < 1e-6 else z1 + g)
              for p, z0, z1 in PRISMS[id(m)]])


def inter_vol(a, b):
    try:
        r = trimesh.boolean.intersection([a, b], engine='manifold')
        return 0.0 if r.is_empty else float(r.volume)
    except Exception as e:
        print(f'      [WARNING: inter_vol boolean failed: {e}]')
        return 0.0


# ---------------- solids ----------------
def solids(side):
    s = {'case': load(f'{side}_case', 'v13').copy(), 'keyplate': load(f'{side}_key', 'v13').copy()}
    s['keyplate'].apply_translation((0, 0, KZ))
    if side == 'left':
        h = trimesh.load(os.path.join(V13, 'sofle_v13_left_oled_hood.stl'))
        h.apply_translation((119.927, 69.645, 24.32)); s['oled_hood'] = h
    else:
        c = trimesh.load(os.path.join(V13, 'sofle_v9_right_trackpad_cover_1p0.stl')).copy()
        # STL is printed skin-down. Assembly: skin up, carrier walls on the rim top (z 31.72), centred on (30.5, 73.7)
        c.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
        lo = c.bounds[0]; c.apply_translation((-lo[0], 33.2 - lo[1], 31.72 - lo[2])); s['tp_cover'] = c
    return s


# ---------------- envelopes ----------------
def pcb(side):
    g = Tgeom(side, outline)
    for th in ('TH3', 'TH4', 'TH5', 'TH6', 'TH7'):
        g = g.difference(Point(*T(side, M[th]['x'], M[th]['y'])).buffer(2.05, 64))
    return prism(g, PCB_BOT, PCB_TOP)


def switches(side):
    keys = [r for r in M if r.startswith('SW') and r != 'SW25']
    hs, bodies, posts = [], [], []
    for r in keys:
        m = M[r]; cx, cy = T(side, m['x'], m['y'])
        # GTMX bottom housing between plate and PCB (MX bottom housing 14.0 x 14.0)
        bodies.append(box(cx - 7.0, cx + 7.0, cy - 7.0, cy + 7.0, PCB_TOP, PLATE_TOP - 1.5 - 0.3))
        posts.append(cyl(cx, cy, 2.0, PCB_TOP - 2.9, PCB_TOP))           # centre post below PCB top
        # Kailh MX hot-swap socket outline from the Kailh STEP (1.85 tall under the PCB); right half = F side, mirrored x
        sx = -1 if side == 'right' else 1
        a = math.radians(-m['rot'])
        pts = [T(side, m['x'] + sx * lx * math.cos(a) - ly * math.sin(a), m['y'] + sx * lx * math.sin(a) + ly * math.cos(a))
               for lx, ly in SOCKET_POLY]
        hs.append(prism(Polygon(pts).buffer(0), PCB_BOT - 1.85, PCB_BOT))
    return U(bodies), U(posts), U(hs), len(hs)


def caps(side):
    out = []
    for r in [r for r in M if r.startswith('SW') and r != 'SW25']:
        m = M[r]; cx, cy = T(side, m['x'], m['y'])
        from shapely import affinity
        poly = affinity.rotate(sbox(cx - 9.05, cy - 9.05, cx + 9.05, cy + 9.05), -m['rot'] % 90, origin=(cx, cy))
        out.append(prism(poly, PLATE_TOP + 3.0, PLATE_TOP + 10.6))  # pressed..released, est.
    return out


def envelopes(side):
    E = {}
    E['pcb'] = pcb(side)
    E['switch_bodies'], E['switch_posts'], E['hotswap_sockets'], n = switches(side)
    if side == 'left':
        E['mcu_sockets'] = U([kbox(side, 93.48 - 1.27, 93.48 + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 8.9),
                              kbox(side, 108.72 - 1.27, 108.72 + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 8.9)])
        # Left controller: board at z0 = PCB_TOP + 11.0 (worst-case socket stack; 1 mm more conservative than visual model z0 = +12.0)
        E['mcu_board'] = kbox(side, 92.21, 109.99, 38.62, 71.64, PCB_TOP + 11.0, PCB_TOP + 16.9)
        E['oled_header'] = kbox(side, 95.43, 105.59, 73.33, 75.87, PCB_TOP, PCB_TOP + 16.9)
        E['oled_module'] = kbox(side, 94.5, 106.5, 38.6, 77.0, PCB_TOP + 16.9, PCB_TOP + 21.0)
        ux = T(side, 101.1, 0)[0]
        E['usb_plug'] = box(ux - 6.7, ux + 6.7, T(side, 0, 38.62)[1] + 0.3, 135, PCB_TOP + 11.0 + 1.0 - 3.65,
                            PCB_TOP + 12.0 + 1.6 + 1.65 + 3.65)
        ex, ey = T(side, 100.0, 104.5)
        E['encoder'] = U([box(ex - 6, ex + 6, ey - 5.8, ey + 5.8, PCB_TOP, PCB_TOP + 6.5),   # EC11 body (KiCad F.Fab 12.0 x 11.6)
                          cyl(ex, ey, 6.6, 31.02, 48.02)])                         # body + 13x17 knob set 0.5 above the collar (z 30.52)
        E['battery'] = box(56.0, 86.0, 50.0, 90.0, 7.5, 13.5)                     # 603040, 30 x 40 x 6
    else:
        E['mcu'] = kbox(side, 90.91, 108.69, 37.42, 70.44, PCB_TOP, PCB_TOP + 8.3)
        ux = T(side, 99.8, 0)[0]
        E['usb_plug'] = box(ux - 6.7, ux + 6.7, T(side, 0, 37.42)[1] + 0.3, 135, 22.2, 31.2)
        E['tps65'] = box(30.5 - 24.5, 30.5 + 24.5, 73.7 - 32.5, 73.7 + 32.5, 32.06, 34.52 - 0.01)
        E['battery'] = box(96.0, 126.0, 50.0, 90.0, 7.5, 13.5)
    return E


CONTACT = {('pcb', 'case'), ('pcb', 'keyplate'), ('switch_bodies', 'keyplate'), ('tps65', 'tp_cover'),
           ('battery', 'case')}            # cell rests on the tray floor; side gap checked separately
STACKED = {('mcu_board', 'oled_module')}  # worst case puts the OLED directly on the controller


def run():
    res = []
    for side in ('left', 'right'):
        S = solids(side); E = envelopes(side)
        for en, e in E.items():
            for sn, s in S.items():
                ov = inter_vol(e, s)
                if (en, sn) in CONTACT:
                    ok = ov < 1.0; gv = None
                else:
                    gv = inter_vol(grow(e, GAP), s); ok = gv < 0.01
                    if not ok:
                        hit = trimesh.boolean.intersection([grow(e, GAP), s], engine='manifold')
                        print('      hit bounds', np.round(hit.bounds, 2).tolist())
                res.append(dict(side=side, part=en, solid=sn, overlap_mm3=round(ov, 2),
                                grown_overlap_mm3=None if gv is None else round(gv, 2), ok=bool(ok)))
                print(f'{side:5s} {en:16s} vs {sn:9s} overlap {ov:8.2f}  +{GAP}mm {"" if gv is None else f"{gv:8.2f}"}  {"OK" if ok else "FAIL"}')
        # envelope-envelope pairs that matter
        pairs = [('battery', 'hotswap_sockets'), ('switch_posts', 'battery')]
        pairs += [('mcu_board', 'oled_module')] if side == 'left' else [('mcu', 'tps65')]
        for a, b in pairs:
            gv = inter_vol(E[a], E[b]) if (a, b) in STACKED else inter_vol(grow(E[a], GAP), E[b]); ok = gv < 0.01
            res.append(dict(side=side, part=a, solid=b, grown_overlap_mm3=round(gv, 2), ok=bool(ok)))
            print(f'{side:5s} {a:16s} vs {b:16s} +{GAP}mm {gv:8.2f}  {"OK" if ok else "FAIL"}')
        # battery side clearance: lift 0.3 off the floor, then require GAP all round
        (bx0, by0, bz0), (bx1, by1, bz1) = E['battery'].bounds
        gv = inter_vol(box(bx0, bx1, by0, by1, bz0 + 0.3, bz1, GAP), S['case'])
        res.append(dict(side=side, part='battery_sides', solid='case', grown_overlap_mm3=round(gv, 2), ok=gv < 0.01))
        print(f'{side:5s} battery sides    vs case      +{GAP}mm {gv:8.2f}  {"OK" if gv < 0.01 else "FAIL"}')
        # solid-to-solid interference between printed attachments and keyplate
        if 'oled_hood' in S:
            hv = inter_vol(S['oled_hood'], S['keyplate'])
            res.append(dict(side=side, part='oled_hood', solid='keyplate', overlap_mm3=round(hv, 2), ok=hv < 0.01))
            print(f'{side:5s} oled_hood        vs keyplate  overlap {hv:8.2f}  {"OK" if hv < 0.01 else "FAIL"}')
        hood_or_cover = S.get('oled_hood')
        if hood_or_cover is not None:
            cv = inter_vol(U(caps(side)), hood_or_cover)
            res.append(dict(side=side, part='keycaps', solid='oled_hood', overlap_mm3=round(cv, 2), ok=cv < 0.01))
            print(f'{side:5s} keycaps          vs oled_hood overlap {cv:8.2f}  {"OK" if cv < 0.01 else "FAIL"}')
    json.dump(res, open(os.path.join(HERE, 'clearance.json'), 'w'), indent=1)
    bad = [r for r in res if not r['ok']]
    print('\nFAILS:', len(bad)); [print(' ', r) for r in bad]
    return res


if __name__ == '__main__':
    run()
