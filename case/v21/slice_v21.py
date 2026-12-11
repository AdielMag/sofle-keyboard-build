"""Slice every V21 print part with the Bambu Studio CLI (A1 0.4, 0.20 Standard, PLA Basic, 15 %, 2 walls, seam back).
Orientation is NOT changed (no --orient): the STLs are already in print orientation. Left keyplate (hood lid) gets
normal supports on the build plate only. Usage: python slice_v21.py

Paths: BAMBU_STUDIO = bambu-studio executable, PRINT3D_PROFILES = folder with the A1 0.4 machine/process/filament JSON
(the 'a1-0.4' profile set of the print3d tool). Both fall back to the default Windows install locations."""
import json, os, subprocess, sys, shutil, zipfile, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; OP = HERE / 'one-piece'; SL = HERE / 'slicer'; SL.mkdir(exist_ok=True)
STUDIO = os.environ.get('BAMBU_STUDIO', r'C:\Program Files\Bambu Studio\bambu-studio.exe')
PROF = Path(os.environ.get('PRINT3D_PROFILES') or
            Path(os.environ.get('APPDATA', '.')) / 'uv' / 'tools' / 'print3d' / 'Lib' / 'site-packages' / 'print3d' / 'profiles' / 'a1-0.4')
base = json.loads((PROF / 'process.json').read_text())
base['seam_position'] = 'back'
SUP = dict(enable_support='1', support_type='normal(auto)', support_on_build_plate_only='1')
# Trackpad cover, finger face UP on Textured PEI, mirror-smooth top by ironing. The cavity under the lid is bridged by
# build-plate-only supports (hidden inside the cover). Skin over the sensor well is 1.0 mm -> 0.12 mm layers = 8 solid layers.
IRON = dict(base, **SUP,
    layer_height='0.12', initial_layer_print_height='0.2',
    top_shell_layers='8', top_shell_thickness='1.0', bottom_shell_layers='4',
    top_surface_pattern='monotonic', top_surface_speed=['45'], bridge_flow='0.95', bridge_speed=['30'], enable_support_ironing='1', support_ironing_pattern='zig-zag', support_ironing_speed='20', support_ironing_flow='12%', support_ironing_spacing='0.1', support_ironing_inset='0.0', support_interface_speed=['40'], top_surface_acceleration=['2000'],
    ironing_type='topmost', ironing_flow='12%', ironing_spacing='0.1', ironing_speed='20', ironing_inset='0.21',
    ironing_pattern='zig-zag', ironing_direction='45',
    outer_wall_speed=['60'], outer_wall_acceleration=['2500'], slow_down_layers='2',
    support_top_z_distance='0.12', support_bottom_z_distance='0.2', support_interface_top_layers='4', support_interface_bottom_layers='0',
    support_interface_spacing='0', support_interface_pattern='rectilinear', support_base_pattern='rectilinear', support_object_xy_distance='0.4',
    brim_type='no_brim', name='0.12mm Fine @BBL A1', inherits='0.12mm Fine @BBL A1')
proc = {'nosup': dict(base), 'sup': dict(base, **SUP), 'iron': IRON}
for k, p in proc.items():
    (SL / f'_process_{k}.json').write_text(json.dumps(p, indent=1))
JOBS = [('left_case', 'sofle_v21_left_case.stl', 'nosup'), ('right_case', 'sofle_v21_right_case.stl', 'nosup'),
        ('left_keyplate_hood', 'sofle_v21_left_keyplate_PRINT.stl', 'sup'), ('right_keyplate', 'sofle_v21_right_keyplate_PRINT.stl', 'nosup'),
        ('right_trackpad_cover_FACEDOWN', 'sofle_v21_right_trackpad_cover_PRINT_skin_down.stl', 'nosup'),
        ('right_trackpad_cover_IRONING', 'sofle_v21_right_trackpad_cover_PRINT_ironing.stl', 'iron'), ('plate_spacers_x12', 'sofle_v21_plate_spacers_x12_PRINT.stl', 'nosup')]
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
    if ok and pk == 'iron':   # mark every overridden key as 'modified vs system preset' so Bambu Studio shows them
        tmp = SL / (out + '.tmp')
        with zipfile.ZipFile(SL / out) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
            for it in zi.infolist():
                d = zi.read(it.filename)
                if it.filename == 'Metadata/project_settings.config':
                    c = json.loads(d)
                    c['print_settings_id'] = '0.12mm Fine @BBL A1'
                    c['different_settings_to_system'] = [';'.join(sorted(k for k in IRON if k not in ('name', 'inherits') and IRON[k] != base.get(k))), '', '']
                    d = json.dumps(c, indent=4).encode()
                zo.writestr(it, d)
        tmp.replace(SL / out)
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
    res[name] = dict(ok=ok, supports=pk in ('sup', 'iron'), **info)
    print(name, json.dumps(res[name]), '' if ok else r.stdout[-1500:] + r.stderr[-1500:], flush=True)
(SL / 'slice_report.json').write_text(json.dumps(res, indent=1))
