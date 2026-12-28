extends SceneTree
func _initialize():call_deferred("go")
func all(o:Node,kind:String)->Array:
 var a=[]
 if o.is_class(kind):a.append(o)
 for c in o.get_children():a.append_array(all(c,kind))
 return a
func go():
 var j=load("res://calver/PF_URB_Calver_Yard_T_Junction.tscn").instantiate();root.add_child(j);await process_frame
 var observed={};var fail=[]
 for which in ["Near","Far"]:
  var geometry=0;var unique={};var faces=0;var surfaces=0;var mats={};var data_bytes=0;var tri_unique=0;var bitmap={}
  for m in all(j,"MeshInstance3D"):
   var p=m.get_parent()
   while p!=null and String(p.name)!="Near"and String(p.name)!="Far":p=p.get_parent()
   if not p or String(p.name)!=which:continue
   geometry+=1;var id=m.mesh.get_instance_id();var first=not unique.has(id);unique[id]=true
   for i in range(m.mesh.get_surface_count()):
    var arr=m.mesh.surface_get_arrays(i);var num=int(arr[Mesh.ARRAY_INDEX].size()/3);faces+=num;surfaces+=1
    var mat=m.get_surface_override_material(i);mats[mat.resource_path]=1
    for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
     if tex:bitmap[tex.resource_path]=[tex.get_width(),tex.get_height()]
    if first:
     tri_unique+=num
     for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]:
      if arr[k]!=null:data_bytes+=arr[k].to_byte_array().size()
  if unique.size()!=15 or geometry!=37 or surfaces!=49 or bitmap.size()!=12:fail.append([which,unique.size(),geometry,surfaces,bitmap.size()])
  observed[which]={"geometry_instances":geometry,"unique_mesh_resources":unique.size(),"instantiated_triangles":faces,"unique_stored_triangles":tri_unique,"material_surface_instances_before_renderer_batching":surfaces,"unique_actual_material_resources":mats.size(),"unique_expanded_CPU_readable_vertex_normal_tangent_UV_index_bytes":data_bytes,"original_image_dimensions":bitmap}
 var bodies=all(j,"StaticBody3D").size();var shapes=all(j,"CollisionShape3D").size();if bodies!=17 or shapes!=23:fail.append([bodies,shapes])
 print(JSON.stringify({"asset":"D-INTERSECTION-001 R1","failures":fail,"actual_native_tiers":observed,"actual_static_physics_bodies":bodies,"actual_collision_shapes":shapes,"note":"Engine-readable CPU array bytes and material surface instances, not live video RAM or actual draw calls. No renderer/time/network budget claimed."}));quit(0 if fail.is_empty()else 1)
