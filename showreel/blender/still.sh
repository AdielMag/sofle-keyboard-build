#!/bin/bash
# usage: still.sh <shot> <frame> [extra args]
cd "$(dirname "$0")/.."
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b ../case/v12/blender/sofle_v12_stand_fit_scene.blend -P blender/scene.py -- --shot $1 --still $2 --res 1280x720 --samples 16 "${@:3}" 2>&1 | grep -E "KEYS|COVER|Saved|Error|Trace|line [0-9]|Error"
