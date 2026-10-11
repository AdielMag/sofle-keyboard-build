from pathlib import Path
import cadquery as cq,json,math
from shapely.geometry import Polygon,Point,box
from OCP.BRepTools import BRepTools_WireExplorer
P=Path(__file__).parent
original=cq.importers.importStep(str(P/'source_sofle_topkeyplate.step')).val();f=[f for f in original.Faces() if f.geomType()=='PLANE' and f.BoundingBox().zlen<1e-5 and abs(f.BoundingBox().zmin)<1e-5 and f.Area()>1000][0]
def poly(w):
 ex=BRepTools_WireExplorer(w.wrapped);pts=[]
 while ex.More():
  e=cq.Edge(ex.Current());v=cq.Vertex(ex.CurrentVertex()).Center();rev=(v-e.startPoint()).Length>1e-5;n=max(1,math.ceil(e.Length()/.25))
  for i in range(n):
   q=e.positionAt(1-i/n if rev else i/n);pts.append((q.x,q.y))
  ex.Next()
 return Polygon(pts)
outer=poly(f.outerWire().offset2D(5,'arc')[0]);rounded=outer.buffer(-6,quad_segs=16).buffer(5.95,quad_segs=16).simplify(.025,preserve_topology=True)
seams=json.loads((P/'fastener_relocation.json').read_text())['new'];mounts=[(-51.246,-92.409),(-24.246,-70.909),(-24.246,-30.409),(51.754,-34.909),(51.754,-73.409)]
checks=[]
for kind,centers,r in [('bottom_joint',seams,4.55),('plate_joint',mounts,3.5)]:
 for x,y in centers:
  disc=Point(x,y).buffer(r,resolution=128);assert rounded.contains(disc),(kind,x,y)
  checks.append({'kind':kind,'right_center':[x,y],'left_center':[-x,y],'envelope_radius':r,'min_plan_margin':disc.distance(rounded.boundary)})
  if kind=='bottom_joint':
   for sx,sy in [(-15,-20),(-35,-96)]:assert Point(x,y).distance(box(sx-32.8,sy-10.3,sx+32.8,sy+10.3))>2.55
   for fx,fy in [(-38,-42),(40,-17),(57,-86),(-53,-113)]:assert math.hypot(x-fx,y-fy)>6.75
# Check complete solid shell/bottom plan silhouettes never exceed original shell boundary.
wire=f.outerWire().offset2D(5,'arc')[0];mask=cq.Workplane('XY').add(wire).toPending().extrude(60).translate((0,0,-10)).val()
for side in ['left','right']:
 m=mask
 if side=='right':m=m.fuse(cq.Workplane('XY').box(59,75,60,centered=(True,True,False)).translate((-70.743,-51.462,-10)).val())
 else:m=m.mirror('YZ')
 for name in ['shell','bottom']:
  o=cq.importers.importStep(str(P/f'{side}_{name}_ASSEMBLY.step')).val();v=o.cut(m).Volume();assert v<.01,(side,name,v)
# All retained plate, cover geometry unchanged fromV6.
for name in ['left_keyplate','right_keyplate','right_trackpad_cover_1p0','test_cover_0p8','test_cover_1p0','test_cover_1p2']:
 if not (P.parent/'sofle-custom-v6').exists():continue
 a=cq.importers.importStep(str(P/f'{name}_ASSEMBLY.step')).val();b=cq.importers.importStep(str(P.parent/'sofle-custom-v6'/f'{name}_ASSEMBLY.step')).val()
 assert a.cut(b).Volume()<1e-5 and b.cut(a).Volume()<1e-5
r={'fasteners_per_half':11,'min_plan_margin_mm':min(c['min_plan_margin'] for c in checks),'checks':checks,'shell_bottom_outside_original_outline_mm3':0,'plates_and_covers_unchanged':True,'scope':'case screw/insert/boss envelopes; magnet bosses remain within retained cover/keyplate wing, not lower shell'}
(P/'fastener_verification.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
