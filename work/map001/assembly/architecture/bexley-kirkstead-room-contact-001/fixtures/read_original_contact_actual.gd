extends SceneTree
## Material, input-array, transform and camera witness of the actual opened native Godot scene.
## These are data exports (NOT a native screenshot). Blender may photograph the exact decoded geometry
## under an explicitly described corresponding lighting rig when a native hardware renderer is unavailable.
func ar3(v:Vector3):return [v.x,v.y,v.z]
func ar2(v:Vector2):return [v.x,v.y]
func color(c:Color):return [c.r,c.g,c.b,c.a]
func matrix(t:Transform3D):return [ar3(t.basis.x),ar3(t.basis.y),ar3(t.basis.z),ar3(t.origin)]
func tex(v):return v.resource_path if v and v is Texture2D else ""
func store_bytes(p:String,dat:PackedByteArray):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_buffer(dat);f.close()
func form(m):
 if not m:return {"kind":"none"}
 if m is StandardMaterial3D:
  return {"kind":"standard","resource":m.resource_path,"albedo":color(m.albedo_color),"roughness":m.roughness,"metallic":m.metallic,"albedo_map":tex(m.albedo_texture),"normal_map":tex(m.normal_texture) if m.normal_enabled else "","normal_scale":m.normal_scale,"rough_map":tex(m.roughness_texture),"rough_channel":m.roughness_texture_channel,"ao_map":tex(m.ao_texture) if m.ao_enabled else "","ao_channel":m.ao_texture_channel,"metal_map":tex(m.metallic_texture),"metal_channel":m.metallic_texture_channel,"transparent":m.transparency,"uv_scale":ar3(m.uv1_scale),"uv_offset":ar3(m.uv1_offset),"two_sided":m.cull_mode==BaseMaterial3D.CULL_DISABLED}
 if m is ShaderMaterial:
  var u={}
  for q in m.shader.get_shader_uniform_list():
   var k=q.name;var v=m.get_shader_parameter(k)
   if v is Texture2D:u[k]=v.resource_path
   elif v is Color:u[k]=color(v)
   elif v is Vector3:u[k]=ar3(v)
   elif v is Vector2:u[k]=ar2(v)
   elif v is int or v is float or v is bool:u[k]=v
  return {"kind":"shader","resource":m.resource_path,"shader":m.shader.resource_path,"uniforms":u}
 return {"kind":m.get_class(),"resource":m.resource_path}
func _initialize():go.call_deferred()
func go():
 var dat=OS.get_cmdline_user_args()[0];DirAccess.make_dir_recursive_absolute(dat);var room=load("res://PF_BexleyOriginalRoomAndRoofStudy.tscn").instantiate();root.add_child(room);await physics_frame;await physics_frame
 # Add actual diagnostic native cameras only; exact original fixture and every existing object unchanged.
 for def in [["WestRoofEdge",Vector3(-.91,.40,1.2),Vector3(-.035,-.10,2.0),50.0],["WestFloorEdge",Vector3(-.86,-3.61,1.25),Vector3(-.035,-3.18,2.0),52.0],["SouthRoofControl",Vector3(.8,.38,-.95),Vector3(1.60,-.11,.04),50.0]]:
  var cam=Camera3D.new();cam.name=def[0];room.add_child(cam);cam.position=def[1];cam.look_at(def[2]);cam.fov=def[3];cam.near=.025;cam.far=40.
 var c=room.get_node("RoomEye") as Camera3D;var objects=[];var meshes={};var ids={};var mtls={};var cams={};var name=""
 for cam in room.find_children("*","Camera3D",true,false):
  cams[cam.name]={"transform":matrix(cam.global_transform),"vertical_fov":cam.fov,"near":cam.near,"far":cam.far}
 for node in room.find_children("*","MeshInstance3D",true,false):
  if not(node.mesh and node.is_visible_in_tree()):continue
  var m=node.mesh;var center=node.global_transform*m.get_aabb().get_center();var distance=c.global_position.distance_to(center)
  if node.visibility_range_begin>0 and distance<node.visibility_range_begin:continue
  if node.visibility_range_end>0 and distance>=node.visibility_range_end:continue
  var labels=[]
  for j in m.get_surface_count():
   if m is ArrayMesh and m.surface_get_primitive_type(j)!=Mesh.PRIMITIVE_TRIANGLES:continue
   var k=str(m.get_instance_id())+"/"+str(j);var id=""
   if ids.has(k):id=ids[k]
   else:
    id="native_%03d"%meshes.size();ids[k]=id;var a=m.surface_get_arrays(j);var v=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var n=a[Mesh.ARRAY_NORMAL] as PackedVector3Array;var t=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var idx=a[Mesh.ARRAY_INDEX] as PackedInt32Array
    if idx.is_empty():idx.resize(v.size());for i in v.size():idx[i]=i
    store_bytes(dat+"/"+id+".xyz",v.to_byte_array());store_bytes(dat+"/"+id+".norm",n.to_byte_array());store_bytes(dat+"/"+id+".uv",t.to_byte_array());store_bytes(dat+"/"+id+".idx",idx.to_byte_array())
    meshes[id]={"resource":m.resource_path,"name":m.resource_name,"surface":j,"vertices":v.size(),"tris":idx.size()/3,"four_buffers":[".xyz",".norm",".uv",".idx"]}
   var mat=node.get_active_material(j);var info=form(mat);var key=JSON.stringify(info);var mh=key.sha256_text().left(16);mtls[mh]=info;labels.append([id,mh])
  objects.append({"path":str(room.get_path_to(node)),"world":matrix(node.global_transform),"range_m_from_actual_street_eye":distance,"parts":labels})
 var v={"scope":"Godot 4.8 direct headless geometry/material/camera readback, genuine scene. Not game pixels. LOD selection uses actual geometry center and the named eye; fixed selected LOD for all comparison photos.","engine":Engine.get_version_info().string,"reference_LOD_camera":"RoomEye","eye_at_m":ar3(c.global_position),"materials":mtls,"meshes":meshes,"objects":objects,"cameras":cams}
 var file=FileAccess.open(dat+"/native-geometry-manifest.json",FileAccess.WRITE);file.store_string(JSON.stringify(v,"  ")+"\n");file.close();print("ROOF_WALL_DIAGNOSTIC_ARRAYS ",objects.size()," placements ",meshes.size()," distinct surfaces ",mtls.size()," material instances ",cams.size()," actual camera contexts");quit(0)
