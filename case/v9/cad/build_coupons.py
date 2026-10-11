from pathlib import Path
import cadquery as cq,trimesh
P=Path(__file__).parent
o=cq.importers.importStep(str(P/'source_sofle_topkeyplate.step')).val();f=[f for f in o.Faces() if f.geomType()=='PLANE' and f.BoundingBox().zlen<1e-5 and abs(f.BoundingBox().zmin)<1e-5 and f.Area()>1000][0]
w=[w for w in f.innerWires() if 185<cq.Face.makeFromWires(w).Area()<199][10]
c=w.Center();w=w.translate((-c.x,-c.y,0))
for h,label in [(1.5,'1p5'),(1.8,'1p8')]:
 a=cq.Workplane('XY').box(22,22,h,centered=(True,True,False)).val();a=a.cut(cq.Workplane('XY').add(w).toPending().extrude(h).val())
 cq.exporters.export(a,str(P/f'switch_plate_coupon_{label}.stl'));cq.exporters.export(a,str(P/f'switch_plate_coupon_{label}.step'))
# Exact boss/locator and magnet seating, normalized for face-down/up printing.
lo=cq.Workplane('XY').circle(3.5).extrude(3).val();lo=lo.cut(cq.Workplane('XY').circle(1.1).extrude(1.1).translate((0,0,2)).val())
hi=cq.Workplane('XY').circle(5).extrude(3).val();hi=hi.cut(cq.Workplane('XY').circle(3.7).extrude(.9).val()).cut(cq.Workplane('XY').circle(1.1).extrude(1.0).translate((0,0,.8)).val())
# lo face3 -> hi magnet face0.8 (locator floor0.9), assembly mate hi bottom2.2
assert lo.intersect(hi.translate((0,0,2.2))).Volume()<1e-5
for name,a in [('magnet_boss_coupon',lo),('magnet_cover_coupon',hi)]:
 cq.exporters.export(a,str(P/f'{name}.stl'));cq.exporters.export(a,str(P/f'{name}.step'))
for p in P.glob('*coupon*.stl'):
 m=trimesh.load(p);assert m.is_watertight and m.volume>0
print('PASS four coupon solids/watertight meshes, mating plastics zero interference')
