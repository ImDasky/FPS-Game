from pathlib import Path
import sys,json,hashlib,subprocess
r,r4,r3,a,out=map(lambda p:Path(p).resolve(),sys.argv[1:6]);j=json.loads((r/'source/existing-R4-dependency.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();p=r4/'tests/compose_native_r4_gate.py';assert sha(p)==j['existing_R4_native_composer_sha256'] and sha(r4/'source/existing-R3-dependency.json')==j['existing_R4_dependency_register_sha256']
subprocess.run(['python3',str(p),str(r4),str(r3),str(a),str(out)],check=True);s=out.read_text();s=s.replace('res://curb-lip-r4/PF_Map001_CivicStreetMixed001_R4InteriorLip.tscn','res://curb-lip-r5/PF_Map001_CivicStreetMixed001_R5PairedPorts.tscn',1)
old='''  var ports=[]
  for zz in [0.,-4.]:
   var actual=imported_top(cm,.0002,zz,1);var orig_collider=y(a,.0002,zz)
   ck(absf(actual)<.001 and orig_collider>.060,"original exact external port lip and unchanged raised native collider explicitly preserved")
   ports.append({"z":zz,"actual_original_external_port_lip_mm":actual*1000,"unchanged_native_collider_mm":orig_collider*1000,"unchanged_visual_collider_gap_mm":(orig_collider-actual)*1000})
  direct_candidate[t]={"actual_imported_native_samples":gaps.size(),"minmax_remaining_gap_mm":[gaps.min(),gaps.max()],"actual_three_interior_profiles":samples,"original_external_port_diagnosis":ports}'''
new='''  var ports=[]
  for zz in [0.,-4.]:
   var actual=imported_top(cm,.0002,zz,1);var orig_collider=y(a,.0002,zz);var gap=orig_collider-actual
   ck(actual>.060 and actual<.062 and orig_collider>.060 and gap>.0055 and gap<.0105,"actual paired R5 center port corrected visual front and unchanged native collider")
   ports.append({"z":zz,"actual_corrected_port_lip_mm":actual*1000,"unchanged_native_collider_mm":orig_collider*1000,"remaining_actual_visual_collider_gap_mm":gap*1000})
  direct_candidate[t]={"actual_imported_native_samples":gaps.size(),"minmax_remaining_gap_mm":[gaps.min(),gaps.max()],"actual_three_interior_profiles":samples,"paired_external_port_diagnosis":ports}
 # Both actual neighboring curb modules have exactly the R5 body (no mixed versions). Their original collision and original shared world-coordinate material remain identical.
 var actual_pair={}
 for place in ["CurbBefore","CurbCenter","CurbAfter"]:
  var curb_node=a.get_node(place)
  ck(curb_node.get_node("CurbBody/GradeProfile").shape==original_curb.get_node("CurbBody/GradeProfile").shape,"exact original unchanged native collider on ALL three paired modules")
  for tier in ["Near","Far"]:
   var cur=curb_node.meshes(curb_node.get_node(tier));var central=a.get_node("CurbCenter").meshes(a.get_node("CurbCenter/"+tier))
   ck(cur.size()==1 and central.size()==1,"exact one actual corrected visual body for each paired module")
   var m:MeshInstance3D=cur[0];var ref:MeshInstance3D=central[0]
   ck(m.mesh.surface_get_arrays(0)==ref.mesh.surface_get_arrays(0) and m.mesh.surface_get_arrays(1)==ref.mesh.surface_get_arrays(1),"same actual native R5 source on every paired module")
   var mat=m.get_surface_override_material(1);ck(mat==load("res://MAT_URB_Curb_Joint.tres") and bool(mat.get("uv1_triplanar")) and bool(mat.get("uv1_world_triplanar")) and mat.get("uv1_scale").is_equal_approx(Vector3(.7142857,.7142857,.7142857)),"same exact original world-coordinate mortar material resource on both mated halves")
   ck(m.visibility_range_begin==(20. if tier=="Far"else 0.) and m.visibility_range_end==(0. if tier=="Far"else 20.),"original actual LOD thresholds retained for every paired module")
 for seam0 in [0.,-4.]:
  var before=a.get_node("CurbBefore" if seam0==0. else "CurbCenter")
  var after=a.get_node("CurbCenter" if seam0==0. else "CurbAfter")
  for lhs in ["Near","Far"]:
   for rhs in ["Near","Far"]:
    var m1:MeshInstance3D=before.meshes(before.get_node(lhs))[0];var m2:MeshInstance3D=after.meshes(after.get_node(rhs))[0]
    var errs=[];var gaps=[]
    ck(m1.get_surface_override_material(1)==m2.get_surface_override_material(1),"actual mixed-tier paired mortar material identity")
    for x in [.0002,.001,.006,.007,.015,.027,.10,.1998]:
     var aa=imported_top(m1,x,seam0+.0002,1);var bb=imported_top(m2,x,seam0-.0002,1);var pa=imported_top(m1,x,seam0,1);var pb=imported_top(m2,x,seam0,1);var collider0=y(a,x,seam0)
     var ok=aa>-900 and bb>-900 and pa>-900 and pb>-900 and absf(aa-bb)<.00003 and absf(pa-pb)<.00003
     ck(ok,"actual paired native source top and exact port planes across selected mixed LOD tiers")
     ck(collider0-pa>.0055 and collider0-pa<.0105 and collider0-pb>.0055 and collider0-pb<.0105,"actual paired source visual vs original shared collider retains narrow mortar recess without real gap")
     errs.append(absf(pa-pb)*1000.);gaps.append((collider0-pa)*1000.)
    actual_pair[str(seam0)+"_"+lhs+"_"+rhs]={"actual_paired_exact_port_samples":errs.size(),"exact_port_visual_delta_mm_max":errs.max(),"same_original_collider_remaining_gap_mm_minmax":[gaps.min(),gaps.max()]}
'''
assert old in s;s=s.replace(old,new,1)
s=s.replace('actual_r4_interior_visual_to_unchanged_native_collider','actual_r5_interior_visual_to_unchanged_native_collider',1).replace('"actual_r5_interior_visual_to_unchanged_native_collider":direct_candidate','"actual_r5_interior_visual_to_unchanged_native_collider":direct_candidate,"actual_native_r5_paired_external_port_modes":actual_pair',1)
s=s.replace('separate corrected actual interior visual compared directly above; original external ports remain unchanged','separate actual R4 interiors and paired R5 external visual returns compared directly above; original collider unchanged',1)
out.write_text(s)
