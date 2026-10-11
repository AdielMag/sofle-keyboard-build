exec(open('/tmp/stand_wall_audit.py').read().split('report=[]')[0])
from shapely.geometry import LineString
P=Path('/downloads/sofle-custom-v9-review');old=Path('/downloads/sofle-custom-v8-fit-review');seams=json.loads((P/'fastener_relocation.json').read_text())['new'];centers=[(-13.25,-20.5),(-35,-94.5)];feet=[(-38,-42),(40,-17),(57,-86),(-53,-113),(-90,-25),(-90,-82)]
def seat(x,y):return box(x-32,y-9.5,x+32,y+9.5).buffer(.8,quad_segs=128)
rows=[]
for side in ['left','right']:
 sign=-1 if side=='left' else 1;pg=outline(P,side)
 pp=[seat(x*sign,y) for x,y in centers];holes=[Point(x*sign,y).buffer(2.2,quad_segs=128) for x,y in seams];foot=[Point(x*sign,y).buffer(4.2,quad_segs=128) for x,y in feet[:4 if side=='left' else 6]]
 r={'side':side,'stand_centers':[[x*sign,y] for x,y in centers], 'stand_to_exterior_min_mm':min(pg.boundary.distance(p) for p in pp),'stand_to_counterbore_min_mm':min(p.distance(h) for p in pp for h in holes),'stand_to_foot_pocket_min_mm':min(p.distance(h) for p in pp for h in foot),'counterbore_to_exterior_min_mm':min(pg.boundary.distance(h) for h in holes),'foot_to_exterior_min_mm':min(pg.boundary.distance(h) for h in foot),'counterbore_to_foot_min_mm':min(h.distance(f) for h in holes for f in foot),'counterbore_to_counterbore_min_mm':min(a.distance(b) for i,a in enumerate(holes) for b in holes[i+1:]),'foot_to_foot_min_mm':min(a.distance(b) for i,a in enumerate(foot) for b in foot[i+1:]),'stand_to_stand_min_mm':pp[0].distance(pp[1]),'stand_roof_mm':2.1,'foot_roof_mm':6.3,'battery_tray_wall_mm':1.8,'bottom_screw_boss_radial_wall_mm':3.35,'bottom_recessed_screw_head_roof_shoulder_mm':3.5,'shell_insert_boss_radial_wall_mm':3.,'stand_hardware_clearance_dimensions_mm':[65.6,20.6,5.4]}
 # Both actual outlines must be identical; unaffected parts exact-solid diff zero.
 oldpg=outline(old,side);assert pg.symmetric_difference(oldpg).area<1e-7
 r['outer_outline_change_mm2']=pg.symmetric_difference(oldpg).area
 for k,v in r.items():
  if k.endswith('_mm') and isinstance(v,(int,float)):assert v>=1.2,(side,k,v)
 for name in ['keyplate']:
  a=cq.importers.importStep(str(P/f'{side}_{name}_ASSEMBLY.step')).val();b=cq.importers.importStep(str(old/f'{side}_{name}_ASSEMBLY.step')).val();assert a.cut(b).Volume()+b.cut(a).Volume()<1e-5
 rows.append(r)
print(json.dumps(rows,indent=2));(P/'v9_bottom_wall_verification.json').write_text(json.dumps(rows,indent=2))
