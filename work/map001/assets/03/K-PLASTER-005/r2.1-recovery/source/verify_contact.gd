extends SceneTree
var checks={}
func ck(k:String,v:bool)->void:checks[k]=v
func _initialize()->void:main.call_deferred()
func main()->void:
 var d=OS.get_cmdline_user_args()[0];var original=load(d+"/r2-recovery/production/PF_Heathwyn_UpperFinish.tscn").instantiate();var trial=load(d+"/r2.1-recovery/production/PF_Heathwyn_CentreContactCombs.tscn").instantiate();root.add_child(original);root.add_child(trial)
 var close:MeshInstance3D=trial.get_node("Panel11CombsContact");var mid:MeshInstance3D=trial.get_node("Panel11Near");var far:MeshInstance3D=trial.get_node("Panel11Far");var given:MeshInstance3D=original.get_node("Panel11Near")
 ck("new sibling optional scene and one extra optical local tier, no collider or change globally",original.get_child_count()==19 and trial.get_child_count()==20 and not original.has_node("Panel11CombsContact") and trial.find_children("*","CollisionObject3D").is_empty())
 var originals_shared=0
 for o in original.get_children():
  var mirror=trial.get_node(NodePath(o.name))
  if mirror.mesh==o.mesh and mirror.material_override==o.material_override: originals_shared+=1
 ck("all 19 original geometry and material resources untouched and shared",originals_shared==19)
 ck("no changed color, roughness, micro normal or material between arms",close.material_override==given.material_override and close.material_override.normal_texture==given.material_override.normal_texture)
 ck("gap-free 0.85 to 2.8m range progression on same authored camera-distance box",is_equal_approx(close.visibility_range_end,.85) and is_equal_approx(mid.visibility_range_begin,.85) and is_equal_approx(mid.visibility_range_end,2.8) and is_equal_approx(far.visibility_range_begin,2.8) and close.custom_aabb==mid.custom_aabb and mid.custom_aabb==far.custom_aabb and given.visibility_range_begin==0.)
 var va:PackedVector3Array=given.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var vb:PackedVector3Array=close.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var normals0:PackedVector3Array=given.mesh.surface_get_arrays(0)[Mesh.ARRAY_NORMAL];var normals1:PackedVector3Array=close.mesh.surface_get_arrays(0)[Mesh.ARRAY_NORMAL];var old:Dictionary={};var new:Dictionary={}
 for i in va.size():old[Vector2i(roundi(va[i].x*100000.),roundi(va[i].y*100000.))]=[va[i],normals0[i]]
 for i in vb.size():new[Vector2i(roundi(vb[i].x*100000.),roundi(vb[i].y*100000.))]=[vb[i],normals1[i]]
 var border=0;var preserved=0;var changed=0;var peak=0.;var ub=0;var ups=0;var downs=0;var nerr=0.;var added_actual=0;var added_outside=0
 for k in old:
  if not new.has(k):continue
  var src:Vector3=old[k][0];var corr:Vector3=new[k][0];var z=abs(src.z-corr.z);var rad=sqrt(pow((src.x-1.040)/.185,2.)+pow((src.y-2.129)/.145,2.))
  if rad>1.0001 and z<.000001:preserved+=1
  if z>.00004:changed+=1;peak=maxf(peak,z)
  if corr.z-src.z>.00004:ups+=1
  if src.z-corr.z>.00004:downs+=1
  if abs(src.x-2./3)<.000002 or abs(src.x-4./3)<.000002 or abs(src.y-1.834)<.000002 or abs(src.y-2.417)<.000002:
   border+=1;nerr=maxf(nerr,(old[k][1] as Vector3).distance_to(new[k][1]));if z<.000001:ub+=1
 for k in new:
  if old.has(k):continue
  added_actual+=1;var qq:Vector3=new[k][0];if sqrt(pow((qq.x-1.04)/.185,2.)+pow((qq.y-2.129)/.145,2.))>1.001:added_outside+=1
 ck("original contacts match at all 300 true perimeter vertices",border==300 and ub==border and nerr<.00003)
 ck("unit moved only inside declared close ellipse; geometry actually changes in both directions",preserved>3000 and changed>100 and ups>50 and downs>50 and peak<.00040)
 ck("close skin has actual subcentimetre samples, no new vertices leaked outside footprint",added_actual>11000 and added_outside==0)
 ck("new core indexed mesh is present and all nine original farther LODs remain in scene",close.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==33964 and mid.mesh==given.mesh)
 var bad=[]
 for k in checks:if not checks[k]:bad.append(k)
 var result={"engine":Engine.get_version_info().string,"checks":checks,"passed":checks.size()-bad.size(),"total":checks.size(),"failed":bad,"actual_new_close_vertices":added_actual,"outside_old_vertices_unchanged":preserved,"registered_edges_unchanged":ub,"native_peak_moved_old_vertex_mm":peak*1000,"old_vertices_moved_over_0p04mm":[ups,downs],"original_mesh_material_pairs":originals_shared,"bad_outside":added_outside};var f=FileAccess.open("res://proof.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("HEATH CONTACT ",checks.size()-bad.size(),"/",checks.size()," ",bad);quit(0 if bad.is_empty()else 2)
