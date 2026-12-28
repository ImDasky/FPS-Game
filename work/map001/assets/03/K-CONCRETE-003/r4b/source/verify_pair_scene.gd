extends SceneTree
const P="res://Map001/Materials/K-CONCRETE-003-B/PF_URB_Serrin_OriginalSecondarySpan.tscn"
func _initialize():call_deferred("run")
func run():
 var errs=[];var packed=ResourceLoader.load(P,"PackedScene",ResourceLoader.CACHE_MODE_REPLACE);if packed==null:errs.append("two-panel scene missing")
 var rootnode=packed.instantiate();root.add_child(rootnode);var a=rootnode.get_node("OriginalFormFace");var b=rootnode.get_node("SecondFormFace");var proofs=[]
 if not is_equal_approx(b.position.x-a.position.x,.768) or b.position.y!=a.position.y or b.position.z!=a.position.z:errs.append("actual scene snap")
 for tier in ["Near","Far"]:
  var ma=a.get_node(tier) as MeshInstance3D;var mb=b.get_node(tier) as MeshInstance3D
  var al=ma.get_active_material(0).albedo_texture.resource_path;var bl=mb.get_active_material(0).albedo_texture.resource_path
  if ma.mesh==mb.mesh or al==bl or not al.begins_with("res://Map001/Materials/K-CONCRETE-003/") or not bl.begins_with("res://Map001/Materials/K-CONCRETE-003-B/"):errs.append("distinct source/mesh material resolutions "+tier)
  if not is_equal_approx(ma.visibility_range_begin,mb.visibility_range_begin) or not is_equal_approx(ma.visibility_range_end,mb.visibility_range_end):errs.append("mismatched LOD cutoff "+tier)
  proofs.append({"tier":tier,"real_left_mesh":ma.mesh.resource_path,"real_right_mesh":mb.mesh.resource_path,"left_pigment":al,"right_pigment":bl,"shared_declared_near_far_limits_m":[ma.visibility_range_begin,ma.visibility_range_end]})
 var f=FileAccess.open("res://verified-actual-pair-prefab.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"source":P,"measured_transform_m":b.position.x-a.position.x,"two_native_child_prefabs":rootnode.get_child_count(),"source_resources":proofs,"errors":errs,"scope":"Actual native compound pair identity, transform, distinct meshes and shared LOD switch. No in-game map, target performance or gameplay conclusions."},"\t")+"\n");f.close();print("compound pair ",errs);quit(0 if errs.is_empty() else 1)
