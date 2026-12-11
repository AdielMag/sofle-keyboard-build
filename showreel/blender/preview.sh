#!/bin/bash
# usage: preview.sh shot f1 f2 f3 ... -> contact sheet assets/frames/prev/sheet_s<shot>_<ts>.png
cd "$(dirname "$0")/.."
shot=$1; shift
rm -rf assets/frames/pv; mkdir -p assets/frames/pv
i=0
for f in "$@"; do
 "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b ../case/v12/blender/sofle_v12_stand_fit_scene.blend -P blender/scene.py -- --shot $shot --out "$(pwd)/assets/frames/pv" --from $f --to $f --res 960x540 --samples 16 2>&1 | grep -E "Error|Trace|line [0-9]"
 mv assets/frames/pv/s$shot/$(printf %04d $f).png assets/frames/pv/p$i.png; i=$((i+1))
done
ts=$(date +%s)
ffmpeg -y -v error -i assets/frames/pv/p%d.png -filter_complex "tile=${#}x1" -frames:v 1 assets/frames/prev/sheet_s${shot}_$ts.png
echo assets/frames/prev/sheet_s${shot}_$ts.png
