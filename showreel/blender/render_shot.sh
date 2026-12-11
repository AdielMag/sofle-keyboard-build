#!/bin/bash
# usage: render_shot.sh shot [from]  (resumes)
cd "$(dirname "$0")/.."
s=$1; from=${2:-0}
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b ../case/v12/blender/sofle_v12_stand_fit_scene.blend -P blender/scene.py -- --shot $s --from $from --out "$(pwd)/assets/frames" --res 1920x1080 --samples 32 2>&1 | grep -E "FRAME|Error|Trace" > assets/logs/render_s$s.log
