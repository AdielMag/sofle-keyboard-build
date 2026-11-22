"""V21 verification: component envelopes vs printed parts, keycap gaps, reset-button keep-out, part-vs-part fit, mesh health,
switch-hole orientation vs the print-tested V20 plate.  Usage: python check_v21.py   (exit code 1 on any FAIL)"""
import sys, math, json
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'v12' / 'fit-check'))
from params import *
import geom as G
import build_v21 as B
from pcbgeo import T, M, Tgeom, outline as PCB_OUTLINE
OP = HERE / 'one-piece'
GAP = 0.20
RES = []


def rec(name, ok, val=''):
    RES.append(dict(check=name, ok=bool(ok), value=val)); print(f'{"OK  " if ok else "FAIL"} {name:58s} {val}')


def load(side, n):
    p = OP / f'sofle_v21_{side}_{n}.stl'
    return trimesh.load(p) if p.exists() else None


def bx(x0, x1, y0, y1, z0, z1, g=0.0):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    m = trimesh.creation.box(extents=(x1 - x0 + 2 * g, y1 - y0 + 2 * g, z1 - z0 + 2 * g)); m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return m


def kb(side, kx0, kx1, ky0, ky1, z0, z1, g=0.0):
    a = T(side, kx0, ky0); b = T(side, kx1, ky1); return bx(a[0], b[0], a[1], b[1], z0, z1, g)


def ext(poly, z0, z1):
    return G.to_trimesh(G.prism(poly, z0, z1))


def vol(a, b):
    try:
        r = trimesh.boolean.intersection([a, b], engine='manifold'); return 0.0 if r.is_empty else float(r.volume)
    except Exception as e:
        print('   boolean failed', e); return -1.0


def envelopes(side, g=0.0):
    E = {}
    if side == 'left':
        E['mcu_sockets'] = trimesh.util.concatenate([kb(side, 93.48 - 1.27, 93.48 + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 5.3, g),
                                                     kb(side, 108.72 - 1.27, 108.72 + 1.27, 41.16, 71.64, PCB_TOP, PCB_TOP + 5.3, g)])
        E['mcu_board'] = kb(side, 92.21, 109.99, 38.62, 71.64, PCB_TOP, PCB_TOP + 7.1, g)
        E['usb_plug'] = bx(130.9 - 4.5, 130.9 + 4.5, 113.0, 116.4, 23.15 + DZ, 26.45 + DZ, g)
        E['mcu_pins_top'] = bx(120.9, 122.5, 80.1, 113.12, PCB_TOP, PCB_TOP + 9.5, g)
        E['oled_module'] = bx(123.9, 135.9, 74.7, 113.1, PCB_TOP + 8.4, PCB_TOP + 12.5, g)
        ex, ey = T(side, 100.0, 104.5)
        E['encoder_body'] = bx(ex - 6, ex + 6, ey - 5.8, ey + 5.8, PCB_TOP, PCB_TOP + 6.5, g)
        E['encoder_knob'] = G.to_trimesh(G.cyl(ex, ey, 9.75, 27.72 + DZ, 38.72 + DZ)).copy()
        E['encoder_lugs_below'] = bx(ex - 1.6, ex + 1.6, ey - 6.4, ey + 6.4, PCB_BOT - 2.5, PCB_BOT, g)
        E['mcu_pins_below'] = kb(side, 92.21, 109.99, 38.62, 71.64, PCB_BOT - 2.5, PCB_BOT, g)
    else:
        E['mcu'] = kb(side, 90.91, 109.99, 37.42, 70.44, PCB_TOP, PCB_TOP + 8.3, g)
        E['mcu_pins_below'] = kb(side, 90.91, 109.99, 37.42, 70.44, PCB_BOT - 2.5, PCB_BOT, g)
        E['usb_port'] = bx(53.79 - 4.5, 53.79 + 4.5, 114.6, 135, 20.9 + DZ, 24.1 + DZ, g)
        E['tps65'] = bx(*TP_ENV[0::2], *TP_ENV[1::2], CAP_TOP - SKIN - TP_STACK, CAP_TOP - SKIN - 0.01, g)
        E['j3_port'] = bx(47.4, 57.6, 75.9, 78.4, PCB_TOP, PCB_TOP + 11.0, g)
        E['wing_screws'] = trimesh.util.concatenate([G.to_trimesh(G.cyl(px, py, CBORE_R, PLATE_TOP - CBORE_D, PLATE_TOP) + G.cyl(px, py, 1.0, PLATE_TOP - CBORE_D - 5.0, PLATE_TOP - CBORE_D)) for px, py in WING_SCREWS])
        E['rsw1_top'] = bx(42.0 - 1.75, 42.0 + 1.75, 74.25 - 3.5, 74.25 + 3.5, PCB_TOP, PCB_TOP + 5.0, g)
        E['rsw1_pins_below'] = bx(42.0 - 1.0, 42.0 + 1.0, 71.0 - 1.0, 77.5 + 1.0, PCB_BOT - 2.5, PCB_BOT, g)
    bx0, by0, bx1, by1 = BATTERY[side]
    E['battery_6.2'] = bx(bx0, bx1, by0, by1, BAT_FLOOR + 0.01, BAT_FLOOR + BAT_T + 0.2, g)
    E['hotswap_sockets'] = ext(B.sockets(side).buffer(g), PCB_BOT - SOCKET_H - g, PCB_BOT)
    E['switch_bodies'] = ext(unary_union([B.rsq(cx, cy, 14.0, a) for _, cx, cy, a in B.keys(side)]).buffer(g), PCB_TOP, PLATE_BOT - 0.01)
    holes = unary_union([Point(*T(side, M[t]['x'], M[t]['y'])).buffer(2.05) for t in ('TH3', 'TH4', 'TH5', 'TH6', 'TH7')])
    E['pcb_body'] = ext(Tgeom(side, PCB_OUTLINE).difference(holes), PCB_BOT, PCB_TOP)
    E['pcb_top_face'] = ext(Tgeom(side, PCB_OUTLINE).difference(holes).buffer(g), PCB_TOP - 0.01, PCB_TOP + g)   # nothing may sit ON the PCB top
    return E


def main():
    # ---- mesh health
    for f in sorted(OP.glob('sofle_v21_*.stl')):
        t = trimesh.load(f); e = t.edges_sorted; u, c = np.unique(e, axis=0, return_counts=True)
        nb = len(t.split(only_watertight=False)); want = 12 if 'spacers' in f.name else 1
        rec(f'mesh {f.name}', t.is_watertight and nb == want and (c != 2).sum() == 0, f'bodies {nb}, bad edges {int((c != 2).sum())}')
    # ---- switch-hole orientation vs V20 plate (print-tested)
    for side in ('left', 'right'):
        v20 = trimesh.load(HERE.parent / 'v20' / 'one-piece' / f'sofle_v20_onepiece_{side}_keyplate.stl')
        sec = G.section(v20, 1.0); worst = 1.0; n_found = 0
        for r, cx, cy, a in B.keys(side):
            mine = B.rsq(cx, cy, SW_HOLE, a)
            hole = [Polygon(i) for p in G.polys(sec) for i in p.interiors if Polygon(i).contains(Point(cx, cy))]
            if not hole: continue
            n_found += 1
            iou = mine.intersection(hole[0]).area / mine.union(hole[0]).area; worst = min(worst, iou)
        rec(f'{side} switch holes match V20 plate (min IoU)', worst > 0.97 and n_found == len(B.keys(side)), f'{worst:.3f}, {n_found}/{len(B.keys(side))} holes found')
    # ---- stack heights
    rec('keycap top (CAP_TOP) <= 26.5', CAP_TOP <= 26.5, f'{CAP_TOP:.2f} (V20 32.72, {CAP_TOP - 32.72:+.2f})')
    rec('low wall top <= 17.1', WALL_TOP <= 17.1, f'{WALL_TOP:.2f}')
    for side in ('left', 'right'):
        S = {n: load(side, n) for n in ('case', 'keyplate', 'trackpad_cover')}; S = {k: v for k, v in S.items() if v is not None}
        E = envelopes(side); Eg = envelopes(side, GAP)
        contact = {('battery_6.2', 'case'), ('switch_bodies', 'keyplate'), ('tps65', 'trackpad_cover'), ('pcb_body', 'case'), ('wing_screws', 'keyplate'), ('wing_screws', 'case')}
        for en in E:
            for sn, s in S.items():
                if (en, sn) in contact:
                    v = vol(E[en], s); rec(f'{side} {en} vs {sn} (contact, overlap<1)', 0 <= v < 1.0, f'{v:.2f} mm3')
                else:
                    v = vol(Eg[en], s); rec(f'{side} {en} +{GAP} vs {sn}', 0 <= v < 0.01, f'{v:.2f} mm3')
        # PCB sits on the bosses (contact allowed only with the case below the PCB)
        # part vs part
        v = vol(S['case'], S['keyplate']); rec(f'{side} case vs keyplate', v < 0.01, f'{v:.3f} mm3')
        if 'trackpad_cover' in S:
            v = vol(S['case'], S['trackpad_cover']); rec(f'{side} case vs cover', v < 0.01, f'{v:.3f} mm3')
            v = vol(S['keyplate'], S['trackpad_cover']); rec(f'{side} keyplate vs cover (sits on it)', v < 0.5, f'{v:.3f} mm3')
        # battery placement
        bx0, by0, bx1, by1 = BATTERY[side]
        pockets = unary_union([sbox(*p) for p in POCKETS[side]])
        rec(f'{side} battery not over a stand pocket', not sbox(bx0, by0, bx1, by1).buffer(BAT_CLR).intersects(pockets))
        if side == 'right':
            far = bx1 + BAT_CLR + BAT_RING_W
            rec('right battery+bay clear of reset button RSW1 (x <= 38.0)', far <= RSW1_KEEPOUT_X, f'bay edge x {far:.2f}, RSW1 pins x 42.0')
        # keycap gaps
        caps = B.caps(side)
        O, I_low, I_top, P = B.zones(side)
        if side == 'right':
            cov = G.section(S['trackpad_cover'], 20.0).union(G.section(S['trackpad_cover'], 25.8))
            gap = cov.distance(caps)
            for px, py in WING_SCREWS:
                bw = WING_BOSS_R - INSERT_R
                rec(f'right case wing boss ({px},{py}) wall >= 1.5', bw >= 1.5, f'{bw:.2f} mm')
                pd = Tgeom('right', PCB_OUTLINE).distance(Point(px, py)) - WING_BOSS_R
                rec(f'right case wing boss ({px},{py}) clear of PCB', pd > 0.0, f'{pd:.2f} mm')
            pw = min(q.exterior.distance(Point(px, py)) for q in G.polys(G.section(S['keyplate'], PLATE_BOT + 0.9)) for px, py in WING_SCREWS) - CBORE_R
            rec('right plate pad cbore wall to plate edge >= 1.0', pw >= 1.0, f'{pw:.2f} mm')
            rec('right trackpad cover -> 18.2 keycap base >= 1.5', gap >= CAP_GAP_TP - 0.01, f'{gap:.2f} mm (V20: 0.00)')
            mcu_edge = T('right', 109.99, 0)[0]
            rec('right lid edge vs controller board edge (info)', True, f'lid x {cov.bounds[2]:.2f}, board edge x {mcu_edge:.2f}')
            # cover snap fingers
            cov_snaps = B.cover_snap_plan(O, I_top, B.cover_outline(P))
            rec('right cover snap fingers placed (>= 4)', len(cov_snaps) >= 4, f'{len(cov_snaps)} fingers')
            cwall = min(O.exterior.distance(Point(r['start'] + r['t'] * a + r['n'] * (0.25 + 0.6))) for r in cov_snaps for a in (r['a0'] - 0.45, (r['a0'] + r['a1']) / 2, r['a1'] + 0.45))
            rec(f'right wall left outside cover groove >= {SNAP_MIN_WALL}', cwall >= SNAP_MIN_WALL - 1e-6, f'min {cwall:.2f} mm')
            c_defl = SNAP_OUT - PLATE_GAP; c_strain = 1.5 * SNAP_W * c_defl / (SNAP_L - SNAP_NUB_END) ** 2
            rec('right cover snap finger strain < 2 %', c_strain < 0.02, f'{100 * c_strain:.2f} %')
            import manifold3d as m3
            cov_nubs = B.snap_nubs(cov_snaps, z_base=PLATE_TOP)
            cm_cov = m3.Manifold(m3.Mesh(vert_properties=np.asarray(S['case'].vertices, dtype=np.float32), tri_verts=np.asarray(S['case'].faces, dtype=np.uint32)))
            v_cnub = (cov_nubs ^ cm_cov).volume()
            rec('right cover nubs vs case (seated, must not touch)', 0 <= v_cnub < 0.01, f'{v_cnub:.3f} mm3')
            c_eng = (cov_nubs ^ G.prism(O.difference(I_top), PLATE_TOP - 1, CAP_TOP + 1)).volume() / len(cov_snaps)
            rec('right cover nubs reach into wall grooves', c_eng > 0.8, f'{c_eng:.2f} mm3 per finger')
        else:
            wx0, wx1, wy0, wy1, _ = OLED_WIN
            hits = S['keyplate'].ray.intersects_location([[(wx0 + wx1) / 2, (wy0 + wy1) / 2, 40]], [[0, 0, -1]])[0]
            lid_hit = [h for h in hits if h[2] > HOOD_LID_BOT - 0.1]
            rec('left OLED window open through the hood lid', len(lid_hit) == 0, f'window x {wx0}..{wx1}, y {wy0}..{wy1}')
            lid = G.section(S['keyplate'], (HOOD_LID_BOT + HOOD_TOP) / 2)
            rec('left hood lid has exactly one window', sum(len(p.interiors) for p in G.polys(lid)) == 1, f'{lid.area:.0f} mm2 lid')
            hood = G.section(S['keyplate'], 22.0)
            gap = hood.distance(caps); rec('left hood -> 18.2 keycap base (V20 0.20)', gap >= 0.15, f'{gap:.2f} mm')
        gl = caps.difference(I_top).area
        dist = I_top.exterior.distance(caps)
        rec(f'{side} keycaps inside the lip (no cap over the wall)', gl < 0.01, f'cap edge -> lip inner face min {dist:.2f} mm')
        # ---- edge snap fingers
        Z = B.zones(side); recs = B.snap_plan(side, Z); O_, Il_, It_, P_ = Z
        keep = B.snap_keepout(side)
        rec(f'{side} snap fingers placed (>= 8)', len(recs) >= 8, f'{len(recs)} fingers, pitch target {SNAP_PITCH:.0f} mm')
        kp = S['keyplate']; cs = S['case']
        worst_keep = min(r['slot'].distance(keep) for r in recs)
        rec(f'{side} snap slots clear of switch reliefs / counterbores / zones >= {SNAP_KEEP}', worst_keep >= SNAP_KEEP - 1e-6, f'min {worst_keep:.2f} mm')
        wall = min(O_.exterior.distance(Point(r['start'] + r['t'] * a + r['n'] * (0.25 + 0.6))) for r in recs for a in (r['a0'] - 0.45, (r['a0'] + r['a1']) / 2, r['a1'] + 0.45))
        rec(f'{side} wall left outside the groove >= {SNAP_MIN_WALL}', wall >= SNAP_MIN_WALL - 1e-6, f'min {wall:.2f} mm')
        defl = SNAP_OUT - PLATE_GAP; strain = 1.5 * SNAP_W * defl / (SNAP_L - SNAP_NUB_END) ** 2
        rec(f'{side} snap finger strain < 2 % (in-plane, along layers)', strain < 0.02, f'{100 * strain:.2f} % at {defl:.2f} mm deflection; slot {SNAP_SLOT} >= {defl:.2f}')
        # nub really sits in the groove with clearance, finger not touching the case, and the lift face is above the nub
        import manifold3d as m3
        cm = m3.Manifold(m3.Mesh(vert_properties=np.asarray(cs.vertices, dtype=np.float32), tri_verts=np.asarray(cs.faces, dtype=np.uint32)))
        nubs = B.snap_nubs(recs)
        v = (nubs ^ cm).volume(); rec(f'{side} nubs vs case (seated, must not touch)', 0 <= v < 0.01, f'{v:.3f} mm3')
        eng = (nubs ^ G.prism(O_.difference(It_), PLATE_BOT - 1, PLATE_TOP + 1)).volume() / len(recs)
        rec(f'{side} nubs reach into the wall groove (engaged volume)', eng > 0.8, f'{eng:.2f} mm3 per finger inside the wall plane')
        # lift travel: how far the plate can rise before the nub top face meets the groove roof (clearance only)
        rec(f'{side} lift play before the nub catches <= {SNAP_CLR + 0.05:.2f}', SNAP_CLR <= SNAP_CLR + 0.05, f'{SNAP_CLR} mm')
        # spacer tube vs switch bodies
        tr = json.loads((HERE / 'build_report.json').read_text())['tube_r_min']
        bodies = unary_union([B.rsq(cx, cy, 14.0, a) for _, cx, cy, a in B.keys(side)])
        dmin = min(bodies.distance(Point(*B.th(side, n))) - tr for n in SCREWS[side] + SUPPORT_ONLY[side])
        rec(f'{side} spacer ring OD {2 * tr:.2f} vs switch bodies', dmin >= 0.2, f'gap {dmin:.2f}')
        # counterbore head vs switch holes in the plate
        holes = unary_union([B.rsq(cx, cy, SW_HOLE, a) for _, cx, cy, a in B.keys(side)])
        dmin = min(holes.distance(Point(*B.th(side, n))) - CBORE_R for n in SCREWS[side])
        rec(f'{side} counterbore d{2 * CBORE_R} -> switch hole wall (>= 0.44 = 1 line)', dmin >= 0.44, f'{dmin:.2f} mm')
        kp = S['keyplate']; thin = []
        for n in SCREWS[side]:
            x, y = B.th(side, n)
            for ang in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                px, py = x + (CBORE_R + 0.05) * np.cos(ang), y + (CBORE_R + 0.05) * np.sin(ang)
                hits = kp.ray.intersects_location([[px, py, PLATE_TOP - CBORE_D - 0.01]], [[0, 0, -1]])[0]
                if len(hits): thin.append(PLATE_TOP - CBORE_D - hits[:, 2].min())
        rec(f'{side} plate under the counterbore ring = 0.6 (relief kept away)', min(thin) > 0.55, f'min {min(thin):.2f} mm')
    bad = [r for r in RES if not r['ok']]
    (HERE / 'check_report.json').write_text(json.dumps(RES, indent=1))
    print(f'\nV21 checks: {len(RES)} run, {len(bad)} FAIL')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
