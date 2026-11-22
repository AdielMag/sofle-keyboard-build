"""Slice every V21 print part with the Bambu Studio CLI (A1 0.4, 0.20 Standard, PLA Basic, 15 %, 2 walls, seam back).
Orientation is NOT changed (no --orient): the STLs are already in print orientation. Left keyplate (hood lid) gets
normal supports on the build plate only. Usage: python slice_v21.py"""
import json, subprocess, sys, shutil, zipfile, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; OP = HERE / 'one-piece'; SL = HERE / 'slicer'; SL.mkdir(exist_ok=True)
STUDIO = r'C:\Program Files\Bambu Studio\bambu-studio.exe'
PROF = Path(r'C:\Users\Adiel\AppData\Roaming\uv\tools\print3d\Lib\site-packages\print3d\profiles\a1-0.4')
base = json.loads((PROF / 'process.json').read_text())
base['seam_position'] = 'back'
proc = {'nosup': dict(base), 'sup': dict(base, enable_support='1', support_type='normal(auto)', support_on_build_plate_only='1')}
for k, p in proc.items():
    (SL / f'_process_{k}.json').write_text(json.dumps(p, indent=1))
JOBS = [('left_case', 'sofle_v21_left_case.stl', 'nosup'), ('right_case', 'sofle_v21_right_case.stl', 'nosup'),
        ('left_keyplate_hood', 'sofle_v21_left_keyplate_PRINT.stl', 'sup'), ('right_keyplate', 'sofle_v21_right_keyplate_PRINT.stl', 'nosup'),
        ('right_trackpad_cover', 'sofle_v21_right_trackpad_cover_PRINT_skin_down.stl', 'nosup'), ('plate_spacers_x12', 'sofle_v21_plate_spacers_x12_PRINT.stl', 'nosup')]
only = sys.argv[1:]
res = {}
for name, stl, pk in JOBS:
    if only and name not in only: continue
    out = f'Sofle_V21_{name}.gcode.3mf'
    cmd = [STUDIO, '--datadir', str(SL / 'studio-datadir'), '--arrange', '1', '--ensure-on-bed',
           '--load-settings', f'{PROF / "machine.json"};{SL / f"_process_{pk}.json"}', '--load-filaments', str(PROF / 'filament.json'),
           '--curr-bed-type', 'Textured PEI Plate', '--slice', '0', '--outputdir', str(SL), '--export-3mf', out, str(OP / stl)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    ok = (SL / out).exists()
    info = {}
    if ok:
        with zipfile.ZipFile(SL / out) as z:
            for n in z.namelist():
                if n.endswith('slice_info.config'):
                    t = z.read(n).decode('utf8', 'ignore')
                    for key in ('prediction', 'weight'):
                        m = re.search(rf'key="{key}" value="([^"]+)"', t)
                        if m: info[key] = m.group(1)
                    info['warnings'] = re.findall(r'<warning[^>]*msg="([^"]+)"', t)
    if 'prediction' in info: info['time_min'] = round(float(info['prediction']) / 60, 1)
    res[name] = dict(ok=ok, supports=pk == 'sup', **info)
    print(name, json.dumps(res[name]), '' if ok else r.stdout[-1500:] + r.stderr[-1500:], flush=True)
(SL / 'slice_report.json').write_text(json.dumps(res, indent=1))
