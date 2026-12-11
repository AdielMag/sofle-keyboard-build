"""Generate compositions/captions.html from timed groups (abs seconds in the final reel)."""
G = [
    (0.78, 2.30, "Meet Sofle Touch,"), (2.46, 4.00, "a wireless split keyboard,"), (4.06, 5.30, "built from <b>scratch.</b>"),
    (6.68, 8.80, "Fifty-eight <b>low-profile</b> keys"), (8.84, 10.15, "in two halves,"), (10.2, 11.45, "with an <b>OLED</b>"),
    (11.56, 13.2, "and an encoder on the left."),
    (14.0, 16.25, "On the right, a full <b>trackpad,</b>"), (16.32, 18.1, "hidden under a <b>one-millimetre</b>"),
    (18.16, 19.6, "printed skin,"), (19.68, 21.05, "<b>no cut-out,</b>"), (21.12, 22.7, "no screws on top."),
    (23.4, 24.95, "Folding <b>stands.</b>"), (25.0, 26.45, "Three angles."), (26.5, 27.7, "Rock <b>steady.</b>"),
    (29.28, 32.2, "ZMK firmware. Bluetooth."), (32.24, 33.1, "Your keyboard,"), (33.7, 34.7, "your <b>rules.</b>"),
]
rows, tw = [], []
for i, (a, b, t) in enumerate(G):
    rows.append(f'    <div id="cap{i}" class="cap clip" data-start="{a}" data-duration="{round(b - a, 2)}"><span>{t}</span></div>')
    tw.append(f"    tl.fromTo('#cap{i}', {{opacity:0,y:18,filter:'blur(6px)'}}, {{opacity:1,y:0,filter:'blur(0px)',duration:0.18,ease:'power3.out'}}, {a});")
    tw.append(f"    tl.to('#cap{i}', {{opacity:0,duration:0.12,ease:'power2.in'}}, {round(b - 0.12, 2)});")
html = """<template>
  <style>
    #root { position: absolute; inset: 0; font-family: "Outfit", sans-serif; }
    .cap { position: absolute; left: 0; width: 1920px; bottom: 100px; text-align: center; font-size: 58px; font-weight: 700; letter-spacing: -0.015em; color: #eaf3f1; text-shadow: 0 2px 18px rgba(0,0,0,0.85), 0 0 4px rgba(0,0,0,0.6); overflow: visible; }
    .cap span { padding: 0 14px; }
    .cap b { color: #3ddbb0; font-weight: 800; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
""" + "\n".join(rows) + """
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
""" + "\n".join(tw) + """
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open("compositions/captions.html", "w", encoding="utf-8").write(html)
print("ok", len(G))
