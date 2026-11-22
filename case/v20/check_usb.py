"""V20 USB end: overlap + minimum gap of cap / cover / keyplate against the plug, controller board and PCB envelopes and against each other (case coords)."""
import numpy as np, trimesh
from pathlib import Path
import clearance as cl
H = Path(__file__).resolve().parent; OP = H / 'one-piece'
cov = trimesh.load(OP / 'sofle_v20_right_trackpad_cover.stl')
kp = trimesh.load(OP / 'sofle_v20_onepiece_right_keyplate.stl'); kp.apply_translation((0, 0, 20.72)); case = trimesh.load(OP / 'sofle_v20_onepiece_right_case.stl')
E = cl.envelopes('right')
def vol(a, b):
    try:
        i = trimesh.boolean.intersection([a, b], engine='manifold'); return abs(i.volume) if len(i.faces) else 0.0
    except Exception: return -1.0
def gap(a, b):
    from trimesh.proximity import ProximityQuery
    pts = a.sample(4000); return float(np.min(np.abs(ProximityQuery(b).signed_distance(pts))))
bad = 0
print(f'{"part":8s} {"vs":10s} {"overlap mm3":>12s} {"min gap mm":>11s}')
for pn, p in (('case', case), ('cover', cov), ('keyplate', kp)):
    for en in ('mcu', 'usb_plug', 'pcb'):
        if pn == 'case' and en == 'pcb': continue   # case wraps the PCB by design
        v = vol(p, E[en]); g = gap(p, E[en]) if v == 0 else 0.0
        need = 0.3 if en == 'usb_plug' else 0.15   # window = port envelope + 0.5 sides / 0.7 top+bottom
        flag = '' if (v == 0 and g >= need) else '  <-- CHECK'; bad += bool(flag)
        print(f'{pn:8s} {en:10s} {v:12.3f} {g:11.2f}{flag}')
for an, a, bn, b, allow in (('cover', cov, 'keyplate', kp, 0.0), ('keyplate', kp, 'case', case, 0.0)):
    v = vol(a, b); flag = '' if v <= allow else '  <-- OVERLAP'; bad += bool(flag)
    print(f'{an:8s} {bn:10s} {v:12.3f}  (allowed {allow}){flag}')
print('USB end problems:', bad)
