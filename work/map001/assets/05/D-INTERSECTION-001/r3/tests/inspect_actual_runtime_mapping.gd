extends SceneTree
func _initialize():call_deferred("run")
func run():
 var j=load("res://calver/PF_URB_Calver_Yard_T_Junction.tscn").instantiate();root.add_child(j);await process_frame;var rows=[];var failures=[]
 for t in ["Near","Far"]:
  for side in ["South","North"]:
   var obj=j.get_node("Core/"+t).find_child(side+"WalkBody",true,false)as MeshInstance3D;var m=obj.get_active_material(0)as StandardMaterial3D
   var prop={"tier":t,"side":side,"production_material_path":m.resource_path,"world_mapped":m.uv1_world_triplanar,"triplanar":m.uv1_triplanar,"actual_world_scale":[m.uv1_scale.x,m.uv1_scale.y,m.uv1_scale.z],"normal_scale":m.normal_scale,"actual_base_color_image":m.albedo_texture.resource_path,"actual_normal_map_image":m.normal_texture.resource_path}
   if not m.uv1_world_triplanar or not m.uv1_triplanar or not m.uv1_scale.is_equal_approx(Vector3.ONE/1.4):failures.append(prop)
   rows.append(prop)
 print(JSON.stringify({"actual_material_assignments":rows,"failures":failures,"meaning":"The real Godot material samples a fixed 1.4 m world-space triplanar projection; the imported primary UV is not the active surface mapping. Any R3 repair observed in primary UV arrays is portability-only, not a runtime visual correction."}));quit(0 if failures.is_empty()else 1)
