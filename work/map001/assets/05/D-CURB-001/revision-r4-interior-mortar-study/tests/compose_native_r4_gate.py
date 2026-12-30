from pathlib import Path
import sys,json,hashlib,subprocess
r,r3,a,out=map(lambda p:Path(p).resolve(),sys.argv[1:5]);j=json.loads((r/'source/existing-R3-dependency.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();p=r3/'tests/compose_native_gate.py';assert sha(p)==j['existing_R3_compose_native_gate_sha256'];assert sha(r3/'source/existing-assembly-dependency.json')==j['existing_R3_assembly_dependency_sha256']
subprocess.run(['python3',str(p),str(r3),str(a),str(out)],check=True)
s=out.read_text();s=s.replace('res://curb-lip-r3/PF_Map001_CivicStreetMixed001_R3CenterLip.tscn','res://curb-lip-r4/PF_Map001_CivicStreetMixed001_R4InteriorLip.tscn',1)
s=s.replace('for zz in [-2.0028,-2.0015,-2.0,-1.9985,-1.9972]:','for zz in [-1.0028,-1.0015,-1.0,-.9985,-.9972,-2.0028,-2.0015,-2.0,-1.9985,-1.9972,-3.0028,-3.0015,-3.0,-2.9985,-2.9972]:',1)
s=s.replace('if zz==-2.0:samples.append({"x":xx,','if zz in [-1.0,-2.0,-3.0]:samples.append({"z":zz,"x":xx,',1)
old='''  for zz in [-1.,-3.,0.,-4.]:
   var actual=imported_top(cm,.0002,zz,1)
   ck(absf(actual)<.001,"original unrelated mortar lip visual intentionally unchanged")
  direct_candidate[t]={"actual_imported_native_samples":gaps.size(),"minmax_remaining_gap_mm":[gaps.min(),gaps.max()],"exact_center_profile":samples}'''
new='''  var ports=[]
  for zz in [0.,-4.]:
   var actual=imported_top(cm,.0002,zz,1);var orig_collider=y(a,.0002,zz)
   ck(absf(actual)<.001 and orig_collider>.060,"original exact external port lip and unchanged raised native collider explicitly preserved")
   ports.append({"z":zz,"actual_original_external_port_lip_mm":actual*1000,"unchanged_native_collider_mm":orig_collider*1000,"unchanged_visual_collider_gap_mm":(orig_collider-actual)*1000})
  direct_candidate[t]={"actual_imported_native_samples":gaps.size(),"minmax_remaining_gap_mm":[gaps.min(),gaps.max()],"actual_three_interior_profiles":samples,"original_external_port_diagnosis":ports}'''
assert old in s;s=s.replace(old,new,1).replace('actual_r3_visual_to_unchanged_native_collider','actual_r4_interior_visual_to_unchanged_native_collider',1).replace('separate corrected imported center visual compared directly above','separate corrected actual interior visual compared directly above; original external ports remain unchanged',1)
out.write_text(s)
