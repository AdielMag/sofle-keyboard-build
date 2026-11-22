"""Small exact-geometry kit for V21: shapely 2D -> manifold3d solids, lofted round/chamfer edges, STL export."""
import numpy as np
import manifold3d as m3
import trimesh
from shapely.geometry import Polygon, MultiPolygon, box as sbox, Point
from shapely.geometry.polygon import orient

SEG = 64


def polys(g):
    if g is None or g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon) and not p.is_empty]


def cross_section(g):
    loops = []
    for p in polys(g):
        p = orient(p, 1.0)
        loops.append(np.asarray(p.exterior.coords[:-1], dtype=np.float64))
        loops += [np.asarray(i.coords[:-1], dtype=np.float64) for i in p.interiors]
    return m3.CrossSection(loops, m3.FillRule.EvenOdd)


def prism(g, z0, z1):
    if not polys(g): return m3.Manifold()
    return m3.Manifold.extrude(cross_section(g), z1 - z0).translate((0, 0, z0))


def cyl(x, y, r, z0, z1, seg=SEG):
    return m3.Manifold.cylinder(z1 - z0, r, r, seg).translate((x, y, z0))


def box3(x0, y0, x1, y1, z0, z1):
    return prism(sbox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), z0, z1)


def union(parts):
    parts = [p for p in parts if p is not None and not p.is_empty()]
    if not parts: return m3.Manifold()
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add) if len(parts) > 1 else parts[0]


def sample_ring(p, step=0.3):
    """Uniform CCW samples of a polygon exterior."""
    p = orient(p, 1.0); ring = p.exterior
    n = max(64, int(np.ceil(ring.length / step)))
    d = np.linspace(0, ring.length, n, endpoint=False)
    return np.array([ring.interpolate(t).coords[0] for t in d])


def outward_normals(P):
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.column_stack([t[:, 1], -t[:, 0]])          # CCW ring -> outward


def round_rings(z_top, r, n=8):
    """(offset, z) rings for a quarter-round top edge of radius r (offset negative = inward)."""
    return [(-r * (1 - np.cos(a)), z_top - r + r * np.sin(a)) for a in np.linspace(0, np.pi / 2, n + 1)]


def loft(P, rings):
    """Solid from one CCW sample ring P (N x 2) and a list of (offset, z) rings bottom -> top. Caps by manifold3d.triangulate."""
    N = len(P); Nn = outward_normals(P); R = len(rings)
    V = np.vstack([np.column_stack([P + Nn * d, np.full(N, z)]) for d, z in rings])
    F = []
    i = np.arange(N); j = (i + 1) % N
    for k in range(R - 1):
        a, b, c, e = k * N + i, k * N + j, (k + 1) * N + j, (k + 1) * N + i
        F.append(np.column_stack([a, b, c])); F.append(np.column_stack([a, c, e]))
    bot = m3.triangulate([V[:N, :2].astype(np.float64)])
    top = m3.triangulate([V[(R - 1) * N:, :2].astype(np.float64)]) + (R - 1) * N
    F.append(bot[:, ::-1]); F.append(top)
    F = np.vstack(F).astype(np.uint32)
    mesh = m3.Mesh(vert_properties=V.astype(np.float32), tri_verts=F)
    s = m3.Manifold(mesh)
    if s.status() != m3.Error.NoError or s.volume() <= 0:
        raise RuntimeError(f'loft failed: {s.status()} vol {s.volume()}')
    return s


def rounded_prism(g, z0, z1, r_top=0.0, ch_bot=0.0, step=0.3, P=None):
    out = []
    for p in polys(g):
        Pp = sample_ring(p, step) if P is None else P
        rings = []
        if ch_bot > 0: rings += [(-ch_bot, z0), (0.0, z0 + ch_bot)]
        else: rings += [(0.0, z0)]
        if r_top > 0: rings += round_rings(z1, r_top)
        else: rings += [(0.0, z1)]
        s = loft(Pp, rings)
        for h in p.interiors:                               # holes: cut straight
            s = s - prism(Polygon(h), z0 - 1, z1 + 1)
        out.append(s)
    return union(out)


def smooth(g, r_convex=2.0, r_concave=2.0):
    return g.buffer(r_concave, join_style=1).buffer(-r_concave, join_style=1).buffer(-r_convex, join_style=1).buffer(r_convex, join_style=1)


def rrect(x0, y0, x1, y1, r):
    assert x1 > x0 and y1 > y0, ('rrect needs x0<x1, y0<y1', x0, y0, x1, y1)
    return sbox(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=16) if r > 0 else sbox(x0, y0, x1, y1)


def to_trimesh(s):
    mm = s.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=True)


def export(s, path, drop_to_bed=False, flip=False, tol=0.0005):
    s = s.simplify(tol)      # collapse needle triangles that would degenerate in float32 STL
    mm = s.to_mesh()
    V = np.round(np.asarray(mm.vert_properties)[:, :3].astype(np.float64), 4)   # weld at 0.1 um, then drop the zero-area needles
    t = trimesh.Trimesh(V, np.asarray(mm.tri_verts), process=False); t.merge_vertices()
    t.update_faces(t.nondegenerate_faces(height=None)); t.update_faces(t.unique_faces()); t.remove_unreferenced_vertices()
    if flip:
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    if drop_to_bed or flip:
        t.apply_translation(-t.bounds[0])
    t.export(path)
    chk = trimesh.load(path)
    ok = chk.is_watertight and chk.is_volume and len(chk.split(only_watertight=False)) == 1
    return chk, ok


def section(t, z):
    from shapely.ops import unary_union
    s = t.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return Polygon()
    p2, _ = s.to_planar(to_2D=np.eye(4))
    return unary_union([q.buffer(0) for q in p2.polygons_full])


def sphere(x, y, z, r, seg=64):
    import manifold3d
    return manifold3d.Manifold.sphere(r, seg).translate([x, y, z])
