"""Sofle custom v9 review, development assembly, mm. Source: Hills8 CC BY 4.0.
Provisional hardware stack and bores. Check real parts before full printing.
"""
from pathlib import Path
import cadquery as cq
OUT=Path(__file__).parent
SRC=OUT/'source_sofle_topkeyplate.step'
plate=cq.importers.importStep(str(SRC)).val()
faces=[f for f in plate.Faces() if f.geomType()=='PLANE' and f.BoundingBox().zlen<1e-5 and abs(f.BoundingBox().zmin)<1e-5 and f.Area()>1000]
outer=faces[0].outerWire()
# Work around exact source switch geometry. Existing plate kept at 1.8mm.
poly=cq.Face.makeFromWires(outer)
def slab(w,z,h):return cq.Workplane('XY').add(w).toPending().extrude(h).translate((0,0,z)).val()
def box(x,y,w,d,z,h):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
def cylinder(x,y,r,z,h):return cq.Workplane('XY').center(x,y).circle(r).extrude(h).translate((0,0,z)).val()
def union(a,b):return a.fuse(b).clean()
# Outer footprint +5mm, PCB cavity +0.8mm.
outerw=outer.offset2D(5,'arc')[0];innerw=outer.offset2D(.8,'arc')[0]
mounts=[(-51.246,-92.409),(-24.246,-70.909),(-24.246,-30.409),(51.754,-34.909),(51.754,-73.409)]
# V7 lower joints relocated within rounded outer shell; no external ears.
seams=[(-43.399, -35.41), (24.44, -9.494), (71.348, -27.992), (71.37, -88.992), (-20.713, -108.902), (-72.19, -101.628)]
TP=(-75.743,-51.462) # V5 shifted5mm away from adjacent keys
WING=(-73.243,-51.462) # extended upper plate only, original shell/bottom kept
OLD_TP=(-70.743,-51.462)
# All stack values are editable development targets, NOT measured hardware.
KEYTOP_Z=31.5
SENSOR_PCB_THICKNESS=1.0
SENSOR_ADHESIVE_THICKNESS=.13 # included in full option-A stack, not added twice
SENSOR_FULL_STACK_NOMINAL=2.03
SENSOR_FULL_STACK_MAX=SENSOR_FULL_STACK_NOMINAL*1.10 #2.233mm
SENSOR_WELL_BOTTOM=27.7 # minimum0.367mm margin for1.2mm skin
MAGNET_FACE_Z=28.4
MAGNET_THICKNESS=1.0
MAGNET_GLUE_RADIAL=.1 #2.2mm bore for2mm magnet, glue at sides not beneath
MAGNET_POCKET_DEPTH=MAGNET_THICKNESS
LOCATOR_CEILING=28.5 #0.1mm clearance above boss prevents plastic blocking faces
STAND_W=65.6; STAND_D=20.6; STAND_DEPTH=5.4
STAND_CENTERS=[(-13.25,-20.5),(-35,-94.5)]
FEET=[(-38,-42),(40,-17),(57,-86),(-53,-113)]

def rounded_wire(w,r):
 from OCP.BRepTools import BRepTools_WireExplorer
 from shapely.geometry import Polygon
 import math
 ex=BRepTools_WireExplorer(w.wrapped); pts=[]
 while ex.More():
  e=cq.Edge(ex.Current());v=cq.Vertex(ex.CurrentVertex()).Center()
  rev=(v-e.startPoint()).Length>1e-5
  n=max(1,math.ceil(e.Length()/1.0))
  for i in range(n):
   t=i/n;p=e.positionAt(1-t if rev else t)
   pts.append((p.x,p.y))
  ex.Next()
 pg=Polygon(pts)
 assert pg.is_valid
 sm=pg.buffer(-r,quad_segs=16).buffer(r-.05,quad_segs=16).simplify(.15,preserve_topology=True)
 assert sm.geom_type=='Polygon'
 return cq.Workplane('XY').polyline(list(sm.exterior.coords)[:-1]).close().val()
# Shell is open at bottom for cell service. Separate lower plate recessed screw heads.
import os
for side in ([os.environ['BUILD_SIDE']] if 'BUILD_SIDE' in os.environ else ['right','left']):
 print('stage footprint',flush=True)
 # One common plan silhouette for shell, plate and bottom.
 mainwire=rounded_wire(outerw,6)
 if side=='right':
  from shapely.geometry import Polygon,box as sbox
  pg=Polygon([(v.X,v.Y) for v in mainwire.Vertices()])
  wp=sbox(TP[0]-30.5+4.2,TP[1]-40.5+4.2,TP[0]+30.5-4.2,TP[1]+40.5-4.2).buffer(4.2,quad_segs=16)
  pg=pg.union(wp)
  footprint=cq.Workplane('XY').polyline(list(pg.exterior.coords)[:-1]).close().val()
 else:footprint=mainwire
 outline=slab(footprint,0,1)
 if side=='left':outline=outline.mirror('YZ')
 cq.exporters.export(outline,str(OUT/f'{side}_COMMON_OUTLINE.step'))
 print("stage shell",flush=True)
 shell=slab(footprint,3.5,16.5).cut(slab(innerw,5.1,16))
 shell=shell.cut(box(5,-56,35.8,47.8,3.4,2))
 bottom=slab(footprint,0,3.5)
 print("stage top",flush=True)
 top=slab(footprint,20,1.8)
 for w in faces[0].innerWires():
  top=top.cut(slab(w,19.9,2.1))
 if side=='right':
  # close unused encoder window, extend the inner wing. Keep all source key holes.
  top=union(top,box(-54.25,-78.36,16,13,20,1.8))
  top=top.cut(box(TP[0],TP[1],50.6,66.6,19.9,3))
  shell=shell.cut(box(TP[0],TP[1],53.8,69.8,3.4,17))
 print("stage mounts",flush=True)
 # Plate mounts. 0.7mm washer pads give 2.5mm effective grip under M2x5 heads.
 for x,y in mounts:
  shell=union(shell,cylinder(x,y,3.5,3.5,16.5))
  shell=shell.cut(cylinder(x,y,1.5,16,5)) # UNVERIFIED 3.0mm pilot x4mm deep: exact insert drawing/coupon mandatory
  top=union(top,cylinder(x,y,2.8,21.8,.7))
  top=top.cut(cylinder(x,y,1.7,19.9,4))
 print("stage seams",flush=True)
 # Six joints per half, shoulder grip3.5mm after recessed underside pocket.
 for x,y in seams:
  shell=union(shell,cylinder(x,y,4.5,3.5,8))
  shell=shell.cut(cylinder(x,y,1.5,5.2,4.1))
  shell=shell.cut(cylinder(x,y,4.55,3.4,1.8))
  bottom=union(bottom,cylinder(x,y,4.5,0,5.2))
  bottom=bottom.cut(cylinder(x,y,1.15,-.1,6))
  bottom=bottom.cut(cylinder(x,y,2.2,-.1,1.8))
 print("stage tray",flush=True)
 # Nominal603040 compartment on bottom, with open lead exit. No retention clamps.
 tray=box(5,-56,35.6,47.6,3.5,8)
 tray=tray.cut(box(5,-56,32,44,3.5,9))
 tray=tray.cut(box(5,-31.5,10,7,3.5,9))
 bottom=union(bottom,tray)
 # Add4mm below original datum for closed5mm stands without moving electronics.
 extension=slab(footprint,-4,4)

 bottom=union(bottom,extension)
 # Extend screw clearance and counterbores to new underside; internal engagement unchanged.
 for x,y in seams:
  bottom=bottom.cut(cylinder(x,y,1.15,-4.1,10))
  bottom=bottom.cut(cylinder(x,y,2.2,-4.1,5.8))
 for x,y in STAND_CENTERS:
  seat=box(x,y,STAND_W,STAND_D,-4.1,STAND_DEPTH+.1)
  seat=cq.Workplane(obj=seat).edges('|Z').fillet(.8).val()
  bottom=bottom.cut(seat)
 for x,y in FEET+([(-90,-25),(-90,-82)] if side=='right' else []):
  bottom=bottom.cut(cylinder(x,y,4.2,-4.1,1.3))
 # Left/right USB and power access are deliberately roomy for prototype measurements.
 # Both sides keep USB charging. Source MCU inner edge x near-65.
 shell=shell.cut(box(-58,-8,18,14,12,8.1))
 shell=shell.cut(box(-70,-57,15,12,12,5))
 # Cable passthrough between right wing and MCU area; no TRRS required by wireless build.
 if side=='right':shell=shell.cut(box(-52,-49,20,8,14,6.1))
 # V5 round exterior plan corners, without touching bottom or inner cavities.
 # Round exposed upper perimeter edge in Z as well as plan silhouette.
 def round_top(obj,z,r):
  ff=max([f for f in obj.Faces() if f.geomType()=='PLANE' and abs(f.BoundingBox().zmin-z)<1e-6 and f.BoundingBox().zlen<1e-6],key=lambda f:f.Area())
  return obj.fillet(r,ff.outerWire().Edges()).clean()
 # Shared seam is exact; avoid rounding away contact at shell top.
 # Plan-rounded shared perimeter; no Z fillet at compound wing junction.
 # Mirror all matching parts together for the left hand.
 for name,obj in [('shell',shell),('bottom',bottom),('keyplate',top)]:
  if side=='left':obj=obj.mirror('YZ')
  # normalized print elevations, retained XY assembly alignment
  bz=obj.BoundingBox().zmin;printobj=obj.translate((0,0,-bz))
  cq.exporters.export(printobj,str(OUT/f'{side}_{name}_DEV.stl'),tolerance=.035,angularTolerance=.08)
  cq.exporters.export(obj,str(OUT/f'{side}_{name}_ASSEMBLY.step'))
  print(side,name,'solids',len(obj.Solids()),'volume',round(obj.Volume()))
 if side=='right':
  # Continuous solid skin, no perimeter ledge beneath sensor bonding face.
  cx,cy=TP
  holes=[(cx-27.3,cy-36),(cx+27.3,cy-36),(cx-27.3,cy+36),(cx+27.3,cy+36)]
  def make_cover(skin):
   carrier=box(cx,cy,61,81,SENSOR_WELL_BOTTOM,KEYTOP_Z-SENSOR_WELL_BOTTOM)
   carrier=cq.Workplane(obj=carrier).edges('|Z').fillet(4.2).val()
   carrier=cq.Workplane(obj=carrier).faces('>Z').edges().fillet(.8).val()
   # Sensor bonds to uniform skin; full2.233mm stack already includes0.13 adhesive.
   carrier=carrier.cut(box(cx,cy,50.6,66.6,SENSOR_WELL_BOTTOM-.1,KEYTOP_Z-skin-(SENSOR_WELL_BOTTOM-.1)))
   for x,y in holes:
    carrier=carrier.cut(cylinder(x,y,3.7,SENSOR_WELL_BOTTOM-.1,LOCATOR_CEILING-(SENSOR_WELL_BOTTOM-.1)))
    carrier=carrier.cut(cylinder(x,y,1.1,MAGNET_FACE_Z,MAGNET_POCKET_DEPTH))
   return carrier
  carrier=make_cover(1.0)
  print("stage cover made",flush=True)
  # Continuous perimeter enclosure, covers module edges.
  rim=box(cx,cy,61,81,21.7,SENSOR_WELL_BOTTOM-21.7)
  rim=cq.Workplane(obj=rim).edges('|Z').fillet(4.2).val()
  rim=rim.cut(box(cx,cy,50.6,66.6,21.7,7))
  print("stage rim made",flush=True)
  top=union(top,rim)
  print("stage rim joined",flush=True)
  for x,y in holes:
   print("stage boss",x,y,flush=True)
   support=cylinder(x,y,3.5,20,8.4)
   support=support.cut(cylinder(x,y,1.1,MAGNET_FACE_Z-MAGNET_POCKET_DEPTH,MAGNET_POCKET_DEPTH+.1))
   top=union(top,support)
  top=top.intersect(slab(footprint,19.9,20)).clean()
  # Recut blind seats through joined rim, nominal1mm depth.
  for x,y in holes:top=top.cut(cylinder(x,y,1.1,27.4,1.1))
  # Relieve inward boss corners for maximum sensor outline plus0.1mm/side.
  top=top.cut(box(cx,cy,50.6,66.6,SENSOR_WELL_BOTTOM-.1,3.1)).clean()
  cq.exporters.export(top.translate((0,0,-20)),str(OUT/'right_keyplate_DEV.stl'),tolerance=.035)
  cq.exporters.export(top,str(OUT/'right_keyplate_ASSEMBLY.step'))
  cq.exporters.export(carrier.translate((0,0,-SENSOR_WELL_BOTTOM)),str(OUT/'right_trackpad_cover_1p0_DEV.stl'),tolerance=.035)
  cq.exporters.export(carrier,str(OUT/'right_trackpad_cover_1p0_ASSEMBLY.step'))
  for thickness,label in [(.8,'0p8'),(1.0,'1p0'),(1.2,'1p2')]:
   variant=make_cover(thickness)
   cq.exporters.export(variant.translate((0,0,-SENSOR_WELL_BOTTOM)),str(OUT/f'test_cover_{label}_DEV.stl'),tolerance=.035)
   cq.exporters.export(variant,str(OUT/f'test_cover_{label}_ASSEMBLY.step'))
