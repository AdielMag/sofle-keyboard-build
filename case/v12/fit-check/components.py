"""Real-size component meshes for the V13 Blender fit scene (case-local mm, z = 0 at the case underside).

Heights are the same WORST-CASE stack that clearance.py proves (no caliper data). The visual
detail is simplified (boxes/cylinders), but the outer dimensions are the real or worst-case ones.

Usage: python components.py [outdir]   -> <outdir>/<side>__<name>__<material>.stl + manifest.json
"""
import json, math, os, sys
import numpy as np, trimesh
from shapely.geometry import Point, Polygon, box as sbox
from shapely import affinity
import kicad
from pcbgeo import outline, Tgeom, T, M
from clearance import SOCKET_POLY, PCB_BOT, PCB_TOP, PLATE_TOP

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('TEMP', '/tmp'), 'sofle', 'comp')
os.makedirs(OUT, exist_ok=True)
KEYS = [r for r in M if r.startswith('SW') and r != 'SW25']


def prism(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(poly, z1 - z0); m.apply_translation((0, 0, z0)); return m


def frustum(cx, cy, w0, w1, z0, z1, rot=0.0, r0=0.0):
    """Tapered box (keycap / top housing): w0 at z0, w1 at z1, rotated by rot (deg) about the centre."""
    b0 = affinity.rotate(sbox(cx - w0 / 2, cy - w0 / 2, cx + w0 / 2, cy + w0 / 2), rot, origin=(cx, cy))
    b1 = affinity.rotate(sbox(cx - w1 / 2, cy - w1 / 2, cx + w1 / 2, cy + w1 / 2), rot, origin=(cx, cy))
    p0 = np.array(b0.exterior.coords[:-1]); p1 = np.array(b1.exterior.coords[:-1])
    v = np.vstack([np.c_[p0, np.full(4, z0)], np.c_[p1, np.full(4, z1)]])
    return trimesh.convex.convex_hull(v)


def cyl(x, y, r, z0, z1, n=48):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=n); c.apply_translation((x, y, (z0 + z1) / 2)); return c


def kbox(side, kx0, kx1, ky0, ky1, z0, z1):
    a = T(side, kx0, ky0); b = T(side, kx1, ky1)
    return prism(sbox(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), z0, z1)


def local_to_case(side, m, lx, ly, mirror=False):
    a = math.radians(-m['rot']); lx = -lx if mirror else lx
    return T(side, m['x'] + lx * math.cos(a) - ly * math.sin(a), m['y'] + lx * math.sin(a) + ly * math.cos(a))


def cat(ms):
    return trimesh.util.concatenate(ms)


def build(side):
    P = {}
    # --- PCB (black PandaKB board) with mount holes and switch centre holes
    g = Tgeom(side, outline)
    for th in ('TH1', 'TH2', 'TH3', 'TH4', 'TH5', 'TH6', 'TH7'):
        d = 4.1 if th not in ('TH1', 'TH2') else 2.2
        g = g.difference(Point(*T(side, M[th]['x'], M[th]['y'])).buffer(d / 2, 32))
    for r in KEYS:
        g = g.difference(Point(*T(side, M[r]['x'], M[r]['y'])).buffer(2.05, 24))
    P['pcb'] = (prism(g, PCB_BOT, PCB_TOP), 'pcb_black')

    sock, leds, bot, top, stem, caps = [], [], [], [], [], []
    mir = side == 'right'                  # right half: KiCad front side faces down
    for r in KEYS:
        m = M[r]; cx, cy = T(side, m['x'], m['y']); rot = -m['rot'] if side == 'left' else m['rot']
        sock.append(prism(Polygon([local_to_case(side, m, x, y, mir) for x, y in SOCKET_POLY]).buffer(0), PCB_BOT - 1.85, PCB_BOT))
        lx, ly = local_to_case(side, m, 0, 5.5)
        leds.append(prism(affinity.rotate(sbox(lx - 1.6, ly - 1.4, lx + 1.6, ly + 1.4), rot, origin=(lx, ly)), PCB_BOT - 0.5, PCB_TOP - 0.3))
        # Outemu GTMX: MX bottom housing below the plate, low top housing, stem 7.0 above the plate
        bot.append(frustum(cx, cy, 13.9, 13.9, PCB_TOP, PLATE_TOP - 1.5, rot))
        top.append(frustum(cx, cy, 15.4, 12.0, PLATE_TOP, PLATE_TOP + 4.2, rot))
        stem.append(cat([prism(affinity.rotate(sbox(cx - 2.0, cy - 0.6, cx + 2.0, cy + 0.6), rot, origin=(cx, cy)), PLATE_TOP + 4.2, PLATE_TOP + 7.0),
                         prism(affinity.rotate(sbox(cx - 0.6, cy - 2.0, cx + 0.6, cy + 2.0), rot, origin=(cx, cy)), PLATE_TOP + 4.2, PLATE_TOP + 7.0)]))
        # Tai-Hao THT low-profile cap: 18.1 x 18.1 base; height is an estimate (top about z 36)
        caps.append(frustum(cx, cy, 18.1, 15.6, PLATE_TOP + 4.6, PLATE_TOP + 10.2, rot))
    P['hotswap_sockets'] = (cat(sock), 'socket_white')
    P['rgb_leds'] = (cat(leds), 'led')
    P['switch_bottom'] = (cat(bot), 'switch_black')
    P['switch_top'] = (cat(top), 'switch_black')
    P['switch_stems'] = (cat(stem), 'stem_brown')
    P['keycaps'] = (cat(caps), 'keycap_darkblue')

    if side == 'left':
        P['mcu_sockets'] = (cat([kbox(side, x - 1.27, x + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 8.9) for x in (93.48, 108.72)]), 'header_black')
        P['mcu_pin_spacers'] = (cat([kbox(side, x - 1.27, x + 1.27, 41.16, 71.64, PCB_TOP + 9.4, PCB_TOP + 12.0) for x in (93.48, 108.72)]), 'header_black')
        z0 = PCB_TOP + 12.0
        P['mcu_board'] = (kbox(side, 92.21, 109.99, 38.62, 71.64, z0, z0 + 1.6), 'mcu_blue')
        P['mcu_usbc'] = (kbox(side, 101.1 - 4.47, 101.1 + 4.47, 37.9, 45.25, z0 + 1.6, z0 + 1.6 + 3.3), 'metal')
        P['mcu_module'] = (kbox(side, 96.0, 106.0, 52.0, 66.0, z0 + 1.6, z0 + 1.6 + 1.0), 'chip')
        P['oled_header'] = (kbox(side, 95.43, 105.59, 73.33, 75.87, PCB_TOP, PCB_TOP + 8.9), 'header_black')
        P['oled_pins'] = (kbox(side, 95.43, 105.59, 73.33, 75.87, PCB_TOP + 8.9, PCB_TOP + 16.9), 'metal')
        zo = PCB_TOP + 16.9
        P['oled_pcb'] = (kbox(side, 94.5, 106.5, 38.6, 77.0, zo, zo + 1.2), 'mcu_blue')
        P['oled_glass'] = (kbox(side, 94.75, 106.25, 39.5, 69.5, zo + 1.2, PCB_TOP + 21.0), 'glass')
        ex, ey = T(side, 100.0, 104.5)
        P['encoder'] = (cat([prism(sbox(ex - 6, ey - 5.8, ex + 6, ey + 5.8), PCB_TOP, PCB_TOP + 6.5),
                             cyl(ex, ey, 3.5, PCB_TOP + 6.5, PCB_TOP + 7.5), cyl(ex, ey, 3.0, PCB_TOP + 7.5, PCB_TOP + 20.0)]), 'metal')
        P['encoder_knob'] = (cyl(ex, ey, 6.5, 31.02, 48.02, 64), 'aluminium')
        P['battery'] = (prism(sbox(56.0, 50.0, 86.0, 90.0).buffer(0.8).buffer(-0.8), 7.5, 13.5), 'battery')
    else:
        P['mcu_pin_spacers'] = (cat([kbox(side, x - 1.27, x + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 2.6) for x in (92.18, 107.42)]), 'header_black')
        z0 = PCB_TOP + 3.4
        P['mcu_board'] = (kbox(side, 90.91, 108.69, 37.42, 70.44, z0, z0 + 1.6), 'mcu_blue')
        P['mcu_usbc'] = (kbox(side, 99.8 - 4.47, 99.8 + 4.47, 36.7, 44.05, z0 + 1.6, z0 + 1.6 + 3.3), 'metal')
        P['mcu_module'] = (kbox(side, 94.8, 104.8, 51.0, 65.0, z0 + 1.6, z0 + 1.6 + 1.0), 'chip')
        # Azoteq TPS65-201A-B: 49 x 65 x 1.0 PCB, black Mylar on top, bonded under the 1.0 mm cover skin (z 34.52)
        P['tps65_pcb'] = (prism(sbox(6.0, 41.2, 55.0, 106.2).buffer(3).buffer(-3), 33.19, 34.19), 'tp_green')
        P['tps65_mylar'] = (prism(sbox(6.0, 41.2, 55.0, 106.2).buffer(3).buffer(-3), 34.19, 34.52), 'mylar_black')
        P['tps65_parts'] = (cat([prism(sbox(28.0, 71.2, 33.0, 76.2), 32.29, 33.19),           # IQS550 (approx. position)
                                 prism(sbox(24.5, 41.6, 36.5, 46.0), 32.06, 33.19)]), 'chip')  # ZIF, worst-case height
        P['battery'] = (prism(sbox(96.0, 50.0, 126.0, 90.0).buffer(0.8).buffer(-0.8), 7.5, 13.5), 'battery')
    return P


if __name__ == '__main__':
    man = []
    for side in ('left', 'right'):
        for name, (mesh, mat) in build(side).items():
            fn = f'{side}__{name}__{mat}.stl'; mesh.export(os.path.join(OUT, fn))
            man.append(dict(side=side, name=name, material=mat, file=fn, bounds=np.round(mesh.bounds, 2).tolist()))
            print(f'{side:5s} {name:16s} {mat:16s} z {mesh.bounds[0][2]:6.2f}..{mesh.bounds[1][2]:6.2f}')
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
    print('wrote', len(man), 'parts to', OUT)
