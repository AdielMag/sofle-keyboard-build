# Sofle Touch showreel

36.6 s, 1920x1080, 30 fps: `out/sofle-showreel.mp4`

| Stage | Tool | Where |
| --- | --- | --- |
| 5 hero shots (orbit, key press wave, trackpad macro, tenting stands, layer explode) | Blender 5.2 headless, V12 CAD parts + generated keycaps | `blender/scene.py` |
| Music (ElevenLabs Music v2.5), voiceover (Text to Speech V2 / ElevenLabs, voice Arthur), SFX (Mirelo) | Higgsfield CLI | `assets/*.mp3`, copies in `hf/assets/` |
| Titles, counters, captions, cuts, audio mix, render | HyperFrames | `hf/` |

Re-render shots: `blender/render_shot.sh <1-5>`; encode `ffmpeg -framerate 30 -i assets/frames/sN/%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p hf/assets/sN.mp4`; then `cd hf && npx hyperframes render -o ../out/sofle-showreel.mp4`.
Keycaps are visual stand-ins (the STL set has none); OLED and electronics are not modelled.

Only the final video and the scripts are in git. Rendered frames, shot clips and the music/voice files are not (size and licensing), so a re-render needs them regenerated first.
