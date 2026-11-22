"""V20 trackpad cover (V14 + right side grown by SHIFT for the controller board)
V14 trackpad cover: V9 assembled cover, dropped 3.30 mm (+0.02 flush on rim), with screw posts
moved to the V14 keyplate screw holes so cover, keyplate ledge and M2x5 screws actually meet."""
import zipfile, xml.etree.ElementTree as ET, numpy as np, trimesh
from pathlib import Path
H = Path(__file__).parent
DROP, FLUSH = 3.30, 0.02
SHIFT, STRETCH_X0 = 2.44, 56.0   # outer face 60.96 -> 63.4: leaves a 1.2 mm side wall (x 62.2..63.0) outside the controller board edge (61.98 + 0.2 gap)   # V20: right bar outer face moves +x by SHIFT (controller board edge x 61.98 hit the x 61.0 rim bar)
ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
with zipfile.ZipFile(H.parent / 'v9/print/sofle_v9_assembled_all_7_parts.3mf') as z:
    name = next(n for n in z.namelist() if n.endswith('.model'))
    root = ET.fromstring(z.read(name))
obj = next(o for o in root.findall('.//m:object', ns) if o.attrib['id'] == '7')
v = np.array([[float(a.attrib[k]) for k in 'xyz'] for a in obj.findall('.//m:vertex', ns)])
f = np.array([[int(t.attrib[k]) for k in ('v1', 'v2', 'v3')] for t in obj.findall('.//m:triangle', ns)])
v += [106.2, 125.2, -DROP + FLUSH]
m = trimesh.Trimesh(v, f)

LEDGE_TOP, RIM_BOT = 26.22, 28.42
HOLES = [(3.6, 37.7), (3.6, 109.7), (30.5, 36.7), (30.5, 110.7)]   # V14 keyplate screw holes (corner axes moved 1.0 mm in)
OLD = [(3.2, 37.7), (3.2, 109.7), (57.8, 37.7), (57.8, 109.7)]      # V9 pockets, now filled
def cyl(x, y, r, z0, z1):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=48); c.apply_translation((x, y, (z0 + z1) / 2)); return c
def box(x, y, w, z0, z1):
    b = trimesh.creation.box(extents=(w, w, z1 - z0)); b.apply_translation((x, y, (z0 + z1) / 2)); return b
fill = [box(x, y, 2.6, RIM_BOT, 30.4) for x, y in OLD]
INSERT_R, INSERT_DEPTH, POST_R = 1.60, 3.8, 2.5   # V20: cover insert hole d3.2 (printed d3.3 came out too wide for the M2 insert -> a touch narrower), 3.8 deep for the 3 mm insert, post 5
posts = [cyl(x, y, POST_R, LEDGE_TOP, RIM_BOT + 0.3) for x, y in HOLES]
m = trimesh.boolean.union([m] + fill + posts, engine='manifold')
m = trimesh.boolean.difference([m] + [cyl(x, y, INSERT_R, LEDGE_TOP - 0.1, LEDGE_TOP + INSERT_DEPTH) for x, y in HOLES], engine='manifold')
# raise skin so cover top is flush with released Tai-Hao keycap tops (z 32.72)
from shapely.geometry import Polygon
sec = m.section(plane_origin=[0, 0, 32.1], plane_normal=[0, 0, 1])
poly = max((Polygon(l[:, :2]) for l in sec.discrete if len(l) > 3), key=lambda q: q.area).buffer(0).simplify(0.01)
cap = trimesh.creation.extrude_polygon(poly, 32.72 - 31.9); cap.apply_translation((0, 0, 31.9)); print('cap volume', cap.is_volume)
m = trimesh.boolean.union([m, cap], engine='manifold')
# V20: thinner touch skin. The TPS65 is glued to the underside of the skin and the guide wants a 1.0 mm skin (Azoteq: 1 mm optimum), but V14 left 1.5 mm (z 31.22..32.72).
# Raise the trackpad pocket ceiling to 31.72 -> 1.0 mm skin, top stays flush with the keycaps (z 32.72). Cutter = the pocket outline itself (2nd loop of a z 31.0 section).
SKIN_T = 1.0
_s = m.section(plane_origin=[0, 0, 31.0], plane_normal=[0, 0, 1])
_loops = sorted((Polygon(l[:, :2]).buffer(0) for l in _s.discrete if len(l) > 3), key=lambda q: -q.area)
_pocket = _loops[1].buffer(0.01, join_style=2)
_cut = trimesh.creation.extrude_polygon(_pocket, (32.72 - SKIN_T) - 31.1, engine='triangle'); _cut.apply_translation((0, 0, 31.1))
m = trimesh.boolean.difference([m, _cut], engine='manifold')
print('touch skin', SKIN_T, 'mm: pocket ceiling z', 32.72 - SKIN_T, 'pocket bounds', [round(float(v), 2) for v in _pocket.bounds])
# V20: stretch the right bar. Vertices at x >= STRETCH_X0 move +x by SHIFT (inner bar face at x 55.76 stays, trackpad pocket unchanged).
v = m.vertices.copy(); v[v[:, 0] >= STRETCH_X0, 0] += SHIFT
m = trimesh.Trimesh(v, m.faces, process=True)
# the union leaves zero-area slivers that break manifoldness after the float32 STL round trip:
# snap to 1 um, drop degenerate faces, then verify on the re-loaded file.
m = trimesh.Trimesh(np.round(m.vertices, 3), m.faces, process=True)
m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
# V20: extend the top edge over the PCB end / USB-C pocket (outline from usb_geom: follows the case lip edge, r 2.2 left, r 3.8 right corner).
# The extension is stacked from slabs so it carries the same edge profile as the old edge: vertical wall to z 31.5, round shoulder to z 32.1 (0.38 in), top skin.
import sys; sys.path.insert(0, str(H))
import usb_geom
EXT = usb_geom.extension_outline()
PROFILE_Z = [28.42, 31.5, 31.664, 31.868, 31.99, 32.1, 32.72]; PROFILE_D = [0, 0, 0.038, 0.138, 0.238, 0.38, 0.38]   # measured on the old edge at x 50
zs = [28.42, 31.5] + list(np.round(np.arange(31.55, 32.101, 0.05), 3)) + [32.72]
slabs = []
for z0, z1 in zip(zs[:-1], zs[1:]):
    d = float(np.interp((z0 + z1) / 2, PROFILE_Z, PROFILE_D)); sh = EXT.buffer(-d, join_style=1) if d > 0 else EXT
    for q in getattr(sh, 'geoms', [sh]):
        if q.geom_type == 'Polygon' and q.area > 1.0:
            from shapely.geometry.polygon import orient
            sl = trimesh.creation.extrude_polygon(orient(q, 1.0).simplify(0.002), z1 - z0, engine='triangle'); sl.apply_translation((0, 0, z0)); sl.merge_vertices(); slabs.append(sl)
m = trimesh.boolean.union([m] + slabs, engine='manifold')
print('cover: USB end extension', len(slabs), 'slabs, top edge now y', round(usb_geom.y_top(usb_geom.XR), 2), '..', round(usb_geom.y_top(usb_geom.XL), 2))
m = trimesh.Trimesh(np.round(m.vertices, 3), m.faces, process=True)
m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
# V20: the V9 cover has a 0.8 mm underside relief (z 28.42 -> 29.22, ~7 x 7 mm) around each of the four corner posts. It reaches the outer wall and showed up as a
# slit between cover and rim. Fill it (clipped to the cover's own outline, final coordinates) so the wall runs flush down to the rim like everywhere else.
from shapely.geometry import box as sbox_
_sec = m.section(plane_origin=[0, 0, 30.5], plane_normal=[0, 0, 1]); _p2, _ = _sec.to_planar(to_2D=np.eye(4))
_outline = max(_p2.polygons_full, key=lambda q: q.area).buffer(0)   # exact outline: the fill is part of the wall, no step
_relief = [sbox_(-0.1, 34.0, 7.5, 41.5), sbox_(-0.1, 106.0, 7.5, 113.5), sbox_(54.0, 34.0, 64.0, 41.5), sbox_(54.0, 106.0, 64.0, 113.5)]
from shapely.geometry.polygon import orient as _orient
_rf = []
for r_ in _relief:
    q_ = r_.intersection(_outline)
    for g_ in getattr(q_, 'geoms', [q_]):
        if g_.geom_type == 'Polygon' and g_.area > 1.0:
            e_ = trimesh.creation.extrude_polygon(_orient(g_, 1.0), 29.3 - RIM_BOT, engine='triangle'); e_.apply_translation((0, 0, RIM_BOT)); e_.merge_vertices(); _rf.append(e_)
m = trimesh.boolean.union([m] + _rf, engine='manifold')
print('cover: corner relief filled', len(_rf))
m = trimesh.boolean.difference([m] + [cyl(x, y, INSERT_R, LEDGE_TOP - 0.1, LEDGE_TOP + INSERT_DEPTH) for x, y in HOLES if x < 10], engine='manifold')   # re-cut the two left insert holes
out = H / 'one-piece/sofle_v20_right_trackpad_cover.stl'
m.export(out)
chk = trimesh.load(out); assert chk.is_watertight and chk.is_volume and len(chk.split(only_watertight=False)) == 1, 'cover not clean'
# print copy: skin-down on the bed (printed flipped, no supports needed)
pr = chk.copy(); pr.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
pr.apply_translation(-pr.bounds[0]); pr.export(H / 'one-piece/sofle_v20_right_trackpad_cover_PRINT_skin_down.stl')
print('cover watertight', chk.is_watertight, chk.bounds.round(2).tolist(), 'print size', pr.extents.round(2).tolist())
