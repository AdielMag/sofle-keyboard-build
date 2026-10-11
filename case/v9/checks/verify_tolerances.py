from pathlib import Path
import cadquery as cq,json
P=Path('/downloads/sofle-custom-v9-review')
# Conservative full-PCB box: datasheet max +0.30mm cavity dimensional shortfall +0.4mm total placement float.
checks={}
for skin,l in [(.8,'0p8'),(1.,'1p0'),(1.2,'1p2')]:
 z=31.5-skin-2.233
 envelope=cq.Workplane('XY').box(49.9,65.9,2.433,centered=(True,True,False)).translate((-75.743,-51.462,z-.2)).val()
 for n in ['right_shell','right_keyplate',f'test_cover_{l}']:
  o=cq.importers.importStep(str(P/f'{n}_ASSEMBLY.step')).val();v=o.intersect(envelope).Volume()
  checks[f'{l}_{n}_tolerance_box_overlap_mm3']=v
  assert v<1e-4,(n,v)
checks.update({'pcb_max_mm':[49.2,65.2],'well_mm':[50.6,66.6],'residual_side_clearance_with_pcb_max_cavity_minus_0p3_and_centering_0p2_mm':.35,'position_error_budget_radial_per_part_mm':.2,'screw_hole_nominal_mm':3.4,'screw_hole_min_assumed_mm':3.1,'m2_max_assumed_mm':2.,'minimum_radial_screw_clearance_mm':.55,'two_part_radial_axis_error_budget_mm':.4,'remaining_radial_margin_mm':.15,'cable_connector_proof':'BLOCKED missing exact dimensions/model','insert_head_proof':'BLOCKED exact hardware dimensions or fit coupon missing','seating_style':'on flat shell top, not a press-in lid pocket','physical_warp_flatness':'must be measured by printer; not proved by nominal CAD'})
(P/'fit_tolerance_verification.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
