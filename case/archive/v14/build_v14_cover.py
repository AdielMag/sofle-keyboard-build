"""V14 trackpad cover: V9 assembled cover, dropped 3.30 mm (+0.02 flush on rim), with screw posts
moved to the V14 keyplate screw holes so cover, keyplate ledge and M2x5 screws actually meet."""
import zipfile, xml.etree.ElementTree as ET, numpy as np, trimesh
from pathlib import Path
H = Path(__file__).parent
DROP, FLUSH = 3.30, 0.02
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
posts = [cyl(x, y, 2.2, LEDGE_TOP, RIM_BOT + 0.3) for x, y in HOLES]
m = trimesh.boolean.union([m] + fill + posts, engine='manifold')
m = trimesh.boolean.difference([m] + [cyl(x, y, 0.95, LEDGE_TOP - 0.1, 29.6) for x, y in HOLES], engine='manifold')
# raise skin so cover top is flush with released Tai-Hao keycap tops (z 32.72)
from shapely.geometry import Polygon
sec = m.section(plane_origin=[0, 0, 32.1], plane_normal=[0, 0, 1])
poly = max((Polygon(l[:, :2]) for l in sec.discrete if len(l) > 3), key=lambda q: q.area).buffer(0).simplify(0.01)
cap = trimesh.creation.extrude_polygon(poly, 32.72 - 31.9); cap.apply_translation((0, 0, 31.9)); print('cap volume', cap.is_volume)
m = trimesh.boolean.union([m, cap], engine='manifold')
# the union leaves zero-area slivers that break manifoldness after the float32 STL round trip:
# snap to 1 um, drop degenerate faces, then verify on the re-loaded file.
m = trimesh.Trimesh(np.round(m.vertices, 3), m.faces, process=True)
m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
out = H / 'one-piece/sofle_v14_right_trackpad_cover.stl'
m.export(out)
chk = trimesh.load(out); assert chk.is_watertight and chk.is_volume and len(chk.split(only_watertight=False)) == 1, 'cover not clean'
# print copy: skin-down on the bed (printed flipped, no supports needed)
pr = chk.copy(); pr.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
pr.apply_translation(-pr.bounds[0]); pr.export(H / 'one-piece/sofle_v14_right_trackpad_cover_PRINT_skin_down.stl')
print('cover watertight', chk.is_watertight, chk.bounds.round(2).tolist(), 'print size', pr.extents.round(2).tolist())
