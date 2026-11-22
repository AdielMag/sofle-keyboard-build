"""Swap only the left keyplate (lowered knob platform) into the V20 scene and save."""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(bpy.data.filepath))
src = open(os.path.join(os.path.dirname(bpy.data.filepath), 'swap_v20.py'), encoding='utf-8').read().split("kp = swap(")[0]
exec(src)
swap('GEO-Left_Keyplate', 'sofle_v20_onepiece_left_keyplate.stl')
bpy.ops.wm.save_mainfile()
