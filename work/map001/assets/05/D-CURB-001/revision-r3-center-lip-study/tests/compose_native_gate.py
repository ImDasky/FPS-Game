"""Reuse previous exact 900-check native original assembly gate and add direct imported source/collider comparison for only the separate R3 scene candidate."""
from pathlib import Path
import sys,json,hashlib
r,assembly,out=map(lambda p:Path(p).resolve(),sys.argv[1:4]);p=assembly/'tests/verify_native.gd';j=json.loads((r/'source/existing-assembly-dependency.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==j['existing_native_test_sha256'];s=p.read_text()
s=s.replace('res://assembly/PF_Map001_CivicStreetMixed001.tscn','res://curb-lip-r3/PF_Map001_CivicStreetMixed001_R3CenterLip.tscn',1)
fn='''
func imported_top(m:MeshInstance3D,x:float,z:float,surface:int)->float:
 var arr=m.mesh.surface_get_arrays(surface)
 var vs:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
 var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
 var best=-999.0
 for i in range(0,ix.size(),3):
  var a:Vector3=m.global_transform*vs[ix[i]]
  var b:Vector3=m.global_transform*vs[ix[i+1]]
  var c:Vector3=m.global_transform*vs[ix[i+2]]
  var e=Vector2(b.x-a.x,b.z-a.z);var f=Vector2(c.x-a.x,c.z-a.z);var q=Vector2(x-a.x,z-a.z)
  var det=e.cross(f)
  if absf(det)<0.000000000001:continue
  var u=q.cross(f)/det;var v=e.cross(q)/det
  if u>=-.000005 and v>=-.000005 and u+v<=1.000005:
   best=maxf(best,a.y+(b.y-a.y)*u+(c.y-a.y)*v)
 return best
'''
s=s.replace('func run()->void:',fn+'\nfunc run()->void:',1)
toggle='''
 var direct_candidate={}
 for t in ["Near","Far"]:
  var old_meshes=original_curb.meshes(original_curb.get_node(t))
  var current=a.get_node("CurbCenter").meshes(a.get_node("CurbCenter/"+t))
  ck(old_meshes.size()==1 and current.size()==1,"one original and corrected actual curb mesh per tier")
  var oldm:MeshInstance3D=old_meshes[0];var cm:MeshInstance3D=current[0]
  ck(oldm.mesh.surface_get_arrays(0)==cm.mesh.surface_get_arrays(0),"exact actual imported original stone arrays unchanged")
  ck(cm.mesh.get_surface_count()==oldm.mesh.get_surface_count() and cm.mesh.surface_get_array_len(1)==oldm.mesh.surface_get_array_len(1) and cm.mesh.surface_get_array_index_len(1)==oldm.mesh.surface_get_array_index_len(1),"original actual central mortar topology/array sizes unchanged")
  ck(cm.mesh.surface_get_arrays(1)[Mesh.ARRAY_INDEX]==oldm.mesh.surface_get_arrays(1)[Mesh.ARRAY_INDEX],"exact imported original mortar indices retained")
  ck(cm.get_surface_override_material(0)==load("res://MAT_URB_Curb_Limestone.tres") and cm.get_surface_override_material(1)==load("res://MAT_URB_Curb_Joint.tres"),"original shared photo stone and mortar overrides retained")
  ck(cm.visibility_range_begin==(20. if t=="Far"else 0.) and cm.visibility_range_end==(0. if t=="Far"else 20.),"exact original curb LOD visibility bounds")
  ck(cm.transform.is_equal_approx(oldm.transform),"same original imported curb visual transforms")
  var gaps=[];var samples=[]
  for xx in [.0002,.001,.006,.007,.015,.027,.10,.1998]:
   for zz in [-2.0028,-2.0015,-2.0,-1.9985,-1.9972]:
    var actual=imported_top(cm,xx,zz,1);var collider=y(a,xx,zz);var gap=collider-actual
    ck(actual>-900 and collider>-900 and gap>=.0055 and gap<=.0105,"corrected actual imported native visual vs unchanged stock collider has intended narrow physical mortar recess")
    if zz==-2.0:samples.append({"x":xx,"actual_imported_mortar_mm":actual*1000,"original_native_collider_mm":collider*1000,"remaining_source_vs_collider_mm":gap*1000})
    gaps.append(gap*1000.)
  # Original unmodified joints and endpoints still match actual imported original source topology, keeping known old discrepancy away from targeted study.
  for zz in [-1.,-3.,0.,-4.]:
   var actual=imported_top(cm,.0002,zz,1)
   ck(absf(actual)<.001,"original unrelated mortar lip visual intentionally unchanged")
  direct_candidate[t]={"actual_imported_native_samples":gaps.size(),"minmax_remaining_gap_mm":[gaps.min(),gaps.max()],"exact_center_profile":samples}
'''
s=s.replace(' original_walk.free();original_curb.free();original_road.free()',toggle+'\n original_walk.free();original_curb.free();original_road.free()',1)
s=s.replace('"original_curb_visual_collision_difference":direct_joint','"original_curb_visual_collision_difference":direct_joint,"actual_r3_visual_to_unchanged_native_collider":direct_candidate',1)
s=s.replace('same original stock collider remains raised even where exact original visual front mortar joint falls to zero at the lip','same original stock collider remains raised; separate corrected imported center visual compared directly above',1)
out.write_text(s)
