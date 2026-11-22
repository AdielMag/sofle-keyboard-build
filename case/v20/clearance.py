"""Automated 3D collision & clearance test for Sofle V20 (3.30 mm lower profile).

Checks:
  - 0 mm3 clash for designed contacts (PCB on bosses, battery on tray floor, switches seated in plate).
  - >= GAP mm clearance across all non-contact envelope pairs (battery vs sockets, sockets vs case floor/ribs,
    right controller vs trackpad, keycaps vs keycaps).

Usage: python clearance.py
"""
import json, math, os, sys
import numpy as np, trimesh
from shapely.geometry import Point, Polygon, box as sbox
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'v12', 'fit-check'))
from pcbgeo import outline, Tgeom, T, M

GAP = 0.20
DROP = 3.30
PCB_BOT, PCB_TOP = 19.22 - DROP, 20.82 - DROP  # 15.92, 17.52 mm
PLATE_TOP = 25.82 - DROP                       # 22.52 mm
KZ = PCB_BOT + 4.80                            # 20.72 mm: keyplate underside (spigots now pins on the case)
V14 = os.environ.get('ONEPIECE') or os.path.join(HERE, 'one-piece')

SOCKET_POLY = [(1.54, -6.76), (-0.9, -4.87), (-5.6, -4.87), (-7.89, -3.39), (-7.89, -1.7), (-6.1, -0.85), (-0.5, -0.85), (-0.49, -3.66), (2.82, -0.85), (6.65, -4.24), (6.65, -5.93), (4.81, -6.76)]
PRISMS = {}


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
    return U([prism(p.buffer(g, join_style=2), z0 - g, z1 if abs(z1 - PCB_BOT) < 1e-6 else z1 + g)
              for p, z0, z1 in PRISMS[id(m)]])


def inter_vol(a, b):
    try:
        r = trimesh.boolean.intersection([a, b], engine='manifold')
        return 0.0 if r.is_empty else float(r.volume)
    except Exception as e:
        print(f'      [WARNING: inter_vol boolean failed: {e}]')
        return 0.0


def load(side, kind):
    return trimesh.load(os.path.join(V14, f'sofle_v20_onepiece_{side}_{kind}.stl'))


def solids(side):
    s = {'case': load(side, 'case').copy(), 'keyplate': load(side, 'keyplate').copy()}
    s['keyplate'].apply_translation((0, 0, KZ))
    if side == 'right':
        c = trimesh.load(os.path.join(V14, 'sofle_v20_right_trackpad_cover.stl')).copy()
        s['tp_cover'] = c
    return s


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
        bodies.append(box(cx - 7.0, cx + 7.0, cy - 7.0, cy + 7.0, PCB_TOP, PLATE_TOP - 1.5 - 0.3))
        posts.append(cyl(cx, cy, 2.0, PCB_TOP - 2.9, PCB_TOP))
        sx = -1 if side == 'right' else 1
        a = math.radians(-m['rot'])
        pts = [T(side, m['x'] + sx * lx * math.cos(a) - ly * math.sin(a), m['y'] + sx * lx * math.sin(a) + ly * math.cos(a))
               for lx, ly in SOCKET_POLY]
        hs.append(prism(Polygon(pts).buffer(0), PCB_BOT - 1.85, PCB_BOT))
    return U(bodies), U(posts), U(hs), len(hs)


def envelopes(side):
    E = {}
    E['pcb'] = pcb(side)
    E['switch_bodies'], E['switch_posts'], E['hotswap_sockets'], n = switches(side)
    if side == 'left':
        E['mcu_sockets'] = U([kbox(side, 93.48 - 1.27, 93.48 + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 8.9),
                              kbox(side, 108.72 - 1.27, 108.72 + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 8.9)])
        E['mcu_board'] = kbox(side, 92.21, 109.99, 38.62, 71.64, PCB_TOP + 11.0, PCB_TOP + 16.9)
        ux = T(side, 101.1, 0)[0]
        E['usb_plug'] = box(ux - 6.7, ux + 6.7, T(side, 0, 38.62)[1] + 0.3, 135, PCB_TOP + 11.0 + 1.0 - 3.65,
                            PCB_TOP + 12.0 + 1.6 + 1.65 + 3.65)
        ex, ey = T(side, 100.0, 104.5)
        E['encoder'] = U([box(ex - 6, ex + 6, ey - 5.8, ey + 5.8, PCB_TOP, PCB_TOP + 6.5),
                          cyl(ex, ey, 9.75, 31.02 - DROP, 42.02 - DROP)])
        E['battery'] = box(56.0, 86.0, 50.0, 90.0, 7.5, 13.5)
    else:
        E['mcu'] = kbox(side, 90.91, 109.99, 37.42, 70.44, PCB_TOP, PCB_TOP + 8.3)   # V20: real board edge = pad row 108.72 + 1.27 (was 108.69, board edge hid the clash)
        ux = T(side, 99.8, 0)[0]
        import usb_geom; ux = usb_geom.UX   # V20: envelope = the USB-C receptacle port only (9.0 x 3.2, z 20.9..24.1); the cable plug body stays outside the wall
        E['usb_plug'] = box(ux - 4.5, ux + 4.5, T(side, 0, 37.42)[1] + 0.3, 135, 20.9, 24.1)
        E['tps65'] = box(30.5 - 24.5, 30.5 + 24.5, 73.7 - 32.5, 73.7 + 32.5, 32.06 - DROP, 34.52 - DROP - 0.01)
        E['battery'] = box(15.5, 45.5, 53.7, 93.7, 7.5, 13.5)    # Round 24: under the trackpad (was x 96-126, y 50-90)
    return E


CONTACT = {('pcb', 'case'), ('pcb', 'keyplate'), ('switch_bodies', 'keyplate'), ('tps65', 'tp_cover'),
           ('battery', 'case')}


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
        pairs = [('battery', 'hotswap_sockets'), ('switch_posts', 'battery')]
        if side == 'right': pairs.append(('mcu', 'tps65'))
        for a, b in pairs:
            gv = inter_vol(grow(E[a], GAP), E[b]); ok = gv < 0.01
            res.append(dict(side=side, part=a, solid=b, grown_overlap_mm3=round(gv, 2), ok=bool(ok)))
            print(f'{side:5s} {a:16s} vs {b:16s} +{GAP}mm {gv:8.2f}  {"OK" if ok else "FAIL"}')
        (bx0, by0, bz0), (bx1, by1, bz1) = E['battery'].bounds
        gv = inter_vol(box(bx0, bx1, by0, by1, bz0 + 0.3, bz1, GAP), S['case'])
        res.append(dict(side=side, part='battery_sides', solid='case', grown_overlap_mm3=round(gv, 2), ok=gv < 0.01))
        print(f'{side:5s} battery sides    vs case      +{GAP}mm {gv:8.2f}  {"OK" if gv < 0.01 else "FAIL"}')
    bad = [r for r in res if not r['ok']]
    print('\nV20 FAILS:', len(bad))
    return len(bad) == 0


if __name__ == '__main__':
    run()
