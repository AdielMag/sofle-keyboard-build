"""Slice every V14 printed part with print3d (Bambu A1, 0.4, PLA, supports OFF) and report time/grams/advice."""
import subprocess, json, sys, os, shutil
P = os.environ.get('PRINT3D') or shutil.which('print3d') or os.path.expanduser(r'~\.local\bin\print3d.exe')
parts = {'right_keyplate': 'sofle_v14_onepiece_right_keyplate', 'left_keyplate': 'sofle_v14_onepiece_left_keyplate',
         'left_case': 'sofle_v14_onepiece_left_case', 'right_case': 'sofle_v14_onepiece_right_case',
         'cover': 'sofle_v14_right_trackpad_cover_PRINT_skin_down'}
for k, f in parts.items():
    r = subprocess.run([P, 'slice', f'one-piece/{f}.stl', '--prompt', f'sofle v14 {k.replace("_", " ")}'], capture_output=True, text=True, encoding='utf-8')
    try: d = json.loads(r.stdout)
    except Exception: print(k, 'SLICE FAILED', r.stdout[-300:], r.stderr[-300:]); continue
    sm = d.get('slice_metrics', {})
    print(k, d['severity'], sm.get('estimated_time'), sm.get('filament_g'), 'g', sm.get('layer_count'), 'layers', d['job_dir'])
    for a in d.get('advice', []): print('    ', a['severity'], a['message'][:160])
    sys.stdout.flush()
