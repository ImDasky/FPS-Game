extends SceneTree
var failures:Array=[]
var checks:int=0
func ck(b:bool,s:String)->void:
 if b:checks+=1
 else:failures.append(s)
func ar3(v:Vector3):return [v.x,v.y,v.z]
func color(c:Color):return [c.r,c.g,c.b,c.a]
func matrix(t:Transform3D):return [ar3(t.basis.x),ar3(t.basis.y),ar3(t.basis.z),ar3(t.origin)]
func tex(v):return v.resource_path if v and v is Texture2D else ""
func store_bytes(p:String,dat:PackedByteArray):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_buffer(dat);f.close()
func form(m):
 if not m:return {"kind":"none"}
 if m is StandardMaterial3D:
  return {"kind":"standard","resource":m.resource_path,"albedo":color(m.albedo_color),"roughness":m.roughness,"metallic":m.metallic,"specular":m.metallic_specular,"albedo_map":tex(m.albedo_texture),"normal_map":tex(m.normal_texture) if m.normal_enabled else "","normal_scale":m.normal_scale,"rough_map":tex(m.roughness_texture),"rough_channel":m.roughness_texture_channel,"ao_map":tex(m.ao_texture) if m.ao_enabled else "","ao_channel":m.ao_texture_channel,"metal_map":tex(m.metallic_texture),"metal_channel":m.metallic_texture_channel,"transparent":m.transparency,"uv_scale":ar3(m.uv1_scale),"uv_offset":ar3(m.uv1_offset),"triplanar":m.uv1_triplanar,"world_triplanar":m.uv1_world_triplanar,"repeat":m.texture_repeat,"vertex_color":m.vertex_color_use_as_albedo,"vertex_srgb":m.vertex_color_is_srgb,"two_sided":m.cull_mode==BaseMaterial3D.CULL_DISABLED,"emission":color(m.emission),"emission_enabled":m.emission_enabled,"emission_energy":m.emission_energy_multiplier}
 if m is ShaderMaterial:
  var u={}
  for q in m.shader.get_shader_uniform_list():
   var k=q.name;var v=m.get_shader_parameter(k)
   if v is Texture2D:u[k]=v.resource_path
   elif v is Color:u[k]=color(v)
   elif v is Vector3:u[k]=ar3(v)
   elif v is int or v is float or v is bool:u[k]=v
  return {"kind":"shader","resource":m.resource_path,"shader":m.shader.resource_path,"uniforms":u}
 return {"kind":m.get_class(),"resource":m.resource_path}
func only(room:Node3D,accept:Node,skip:Array=[])->Array[RID]:
 var exclude:Array[RID]=[]
 for n in room.find_children("*","CollisionObject3D",true,false):
  var include=accept==n or accept.is_ancestor_of(n)
  for k in skip:
   if k==n or k.is_ancestor_of(n):include=false
  if not include:exclude.append(n.get_rid())
 return exclude
func hit(room:Node3D,p:Vector3,q:Vector3,ex:Array[RID])->Dictionary:
 var ray=PhysicsRayQueryParameters3D.create(p,q,1,ex)
 return room.get_world_3d().direct_space_state.intersect_ray(ray)
func shape_same(a,b)->bool:
 if a==b:return true
 if a is ConcavePolygonShape3D and b is ConcavePolygonShape3D:return a.get_faces()==b.get_faces()
 if a is ConvexPolygonShape3D and b is ConvexPolygonShape3D:return a.points==b.points
 if a is BoxShape3D and b is BoxShape3D:return a.size==b.size
 return false
func _initialize():run.call_deferred()
func run():
 var args=OS.get_cmdline_user_args();var dat=args[0];DirAccess.make_dir_recursive_absolute(dat)
 var room=load("res://PF_Map001_CivicFrontageBenchmark001.tscn").instantiate() as Node3D;root.add_child(room)
 ck(room.get_node_or_null("Context/WicklowEntry/OriginalOpenDoorFrame")!=null,"actual inherited original Wicklow door frame runtime instance exists")
 for c in room.find_children("*","Camera3D",true,false):c.look_at(c.get_meta("aim"),Vector3.UP)
 await process_frame;await physics_frame;await physics_frame
 var sub=SubViewport.new();sub.world_3d=World3D.new();root.add_child(sub)
 var base=load("res://walk-surface-study/PF_Map001_CivicStreetMixed001_R5WalkSurfaceStudy.tscn").instantiate();sub.add_child(base);await process_frame
 var current=room.get_node("Street");var stock_mesh=0;var stock_surfaces=0;var stock_shapes=0
 for m:MeshInstance3D in current.find_children("*","MeshInstance3D",true,false):
  var p=current.get_path_to(m);var n=base.get_node_or_null(p) as MeshInstance3D
  ck(n!=null and n.transform==m.transform and n.global_transform==m.global_transform and n.custom_aabb==m.custom_aabb,"original native street ancestry, transform and bounds "+str(p))
  if n==null:continue
  ck(m.mesh.get_surface_count()==n.mesh.get_surface_count(),"original street surface count")
  for s in range(m.mesh.get_surface_count()):
   ck(m.mesh.surface_get_arrays(s)==n.mesh.surface_get_arrays(s),"original actual native street arrays exact")
   ck(form(m.get_active_material(s))==form(n.get_active_material(s)),"exact unchanged native street material")
   stock_surfaces+=1
  ck(m.visible==n.visible and m.visibility_range_begin==n.visibility_range_begin and m.visibility_range_end==n.visibility_range_end,"original actual visibility/LOD")
  stock_mesh+=1
 for c:CollisionShape3D in current.find_children("*","CollisionShape3D",true,false):
  var b=base.get_node_or_null(current.get_path_to(c)) as CollisionShape3D
  ck(b!=null and b.global_transform==c.global_transform and shape_same(c.shape,b.shape),"original actual street collider shape and transform")
  stock_shapes+=1
 sub.queue_free();await physics_frame
 var wallrows=[];var ground_ex=only(room,current)
 for bay in ["RidgemereSouth","WicklowEntry","RidgemereNorth"]:
  var w=room.get_node("Context/"+bay) as Node3D;var ex=only(room,w,[w.get_node_or_null("Seal"),w.get_node_or_null("Lamp")].filter(func(x):return x!=null))
  var pos=w.position;var hits=[];var point_gaps=[]
  for u in [.25,.5,3.5,3.75]:
   var z=pos.z+u;var rr=hit(room,Vector3(1.75,.112,z),Vector3(2.36,.112,z),ex)
   ck(not rr.is_empty() and absf(rr.position.x-2.)<.025,"actual original wall toe front contact "+bay)
   if not rr.is_empty():hits.append(rr.position.x)
   var grade=hit(room,Vector3(1.999,.5,z),Vector3(1.999,-.17,z),ground_ex)
   ck(not grade.is_empty() and absf(grade.position.y-.1)<.0003,"actual original sidewalk outer grade at the visual toe "+bay)
   if not grade.is_empty():point_gaps.append((pos.y-grade.position.y)*1000.)
  w.position.y+=.025;await physics_frame;await physics_frame
  var negative=0
  for u in [.25,.5,3.5,3.75]:
   var z=pos.z+u;var rr=hit(room,Vector3(1.75,.112,z),Vector3(2.36,.112,z),ex)
   ck(rr.is_empty(),"raised 25mm actual facade toe gap negative "+bay);negative+=int(rr.is_empty())
  w.position=pos;await physics_frame;await physics_frame
  for u in [.25,.5,3.5,3.75]:
   var rr=hit(room,Vector3(1.75,.112,pos.z+u),Vector3(2.36,.112,pos.z+u),ex)
   ck(not rr.is_empty(),"original exact toe restored "+bay)
  wallrows.append({"bay":bay,"original_native_wall_contact_x":hits,"native_grade_at_wall_toe_gap_mm":point_gaps,"raised_gap_negative_misses":negative,"source_wall_footing_behind_sidewalk_not_supported_by_original_fixture":true})
 # Actual original controller routes, without moving or hiding contextual props.
 var controllers=[]
 for x in [1.26,-2.0]:
  for d in [1.,-1.]:
   var p=load("res://player/relay_player.tscn").instantiate()
   p.local_input_enabled=false;room.add_child(p);p.position=Vector3(x,.25,2. if d>0 else -6.);await physics_frame
   for k in range(25):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var z0=p.position.z;var grounded=0;var walls=0
   for k in range(123):
    p.step_motion(1./60.,Vector2(0,d));await physics_frame;grounded+=int(p.is_on_floor());walls+=int(p.is_on_wall())
   var delta=absf(p.position.z-z0);var valid=grounded==123 and walls==0 and delta>7.75 and absf(p.position.x-x)<.005
   ck(valid,"actual original controller unchanged on contextual fixture "+str(x)+" "+str(d)+" "+str(delta));controllers.append({"x":x,"direction":d,"ticks":123,"grounded":grounded,"wall_hits":walls,"advance_m":delta});p.free();await physics_frame
 var all_objects=[];var meshes={};var ids={};var mtls={};var cams={};var viewcounts={}
 for cam:Camera3D in room.find_children("*","Camera3D",true,false):
  cams[cam.name]={"transform":matrix(cam.global_transform),"vertical_fov":cam.fov,"near":cam.near,"far":cam.far}
  viewcounts[cam.name]=0
 for node:MeshInstance3D in room.find_children("*","MeshInstance3D",true,false):
  if not(node.mesh and node.is_visible_in_tree()):continue
  var m=node.mesh;var drawn:Array=[];var dists={};var center=node.global_transform*m.get_aabb().get_center()
  for cam:Camera3D in room.find_children("*","Camera3D",true,false):
   var d=cam.global_position.distance_to(center)
   if node.visibility_range_begin>0 and d<node.visibility_range_begin:continue
   if node.visibility_range_end>0 and d>=node.visibility_range_end:continue
   drawn.append(str(cam.name));dists[cam.name]=d;viewcounts[cam.name]+=1
  if drawn.is_empty():continue
  var labels=[]
  for s in m.get_surface_count():
   if m is ArrayMesh and m.surface_get_primitive_type(s)!=Mesh.PRIMITIVE_TRIANGLES:continue
   var k=str(m.get_instance_id())+"/"+str(s);var id=""
   if ids.has(k):id=ids[k]
   else:
    id="native_%03d"%meshes.size();ids[k]=id;var a=m.surface_get_arrays(s)
    var v=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var n=a[Mesh.ARRAY_NORMAL] as PackedVector3Array;var t=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var idx=a[Mesh.ARRAY_INDEX] as PackedInt32Array
    if idx.is_empty():idx.resize(v.size());for i in v.size():idx[i]=i
    store_bytes(dat+"/"+id+".xyz",v.to_byte_array());store_bytes(dat+"/"+id+".norm",n.to_byte_array());store_bytes(dat+"/"+id+".uv",t.to_byte_array());store_bytes(dat+"/"+id+".idx",idx.to_byte_array())
    if a[Mesh.ARRAY_COLOR]!=null:
     var colors=a[Mesh.ARRAY_COLOR] as PackedColorArray;store_bytes(dat+"/"+id+".col",colors.to_byte_array())
    meshes[id]={"resource":m.resource_path,"name":m.resource_name,"surface":s,"vertices":v.size(),"tris":idx.size()/3,"vertex_color":a[Mesh.ARRAY_COLOR]!=null,"actual_aabb":[ar3(m.get_aabb().position),ar3(m.get_aabb().size)]}
   var mat=node.get_active_material(s);var info=form(mat);var mh=JSON.stringify(info).sha256_text().left(16);mtls[mh]=info;labels.append([id,mh])
  var path=str(room.get_path_to(node));all_objects.append({"path":path,"world":matrix(node.global_transform),"selected_views":drawn,"range_m_from_camera":dists,"parts":labels,"context":path.begins_with("Context/")})
 var report={"status":"PASS" if failures.is_empty()else"HOLD","checks_passed":checks,"failures":failures,"native_engine":Engine.get_version_info().string,"exact_original_street_mesh_instances":stock_mesh,"exact_original_street_surfaces":stock_surfaces,"exact_original_street_collision_shapes":stock_shapes,"physical_wall_toe_grade_diagnostic":wallrows,"actual_original_controller_runs":controllers,"actual_visible_lod_placement_counts":viewcounts,"scope":"Original source closure and detached actual native geometry, collision, route and matched eye transforms. No structural foundation or real building approval; seat probes are native proxy tests only, optional props separate independent QA. Actual CPU geometry later photographed, not native GPU."}
 var f=FileAccess.open(dat+"/native-validation.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close()
 var out={"scope":"Actual Godot 4.8 loaded current detached scene native decoded source geometry, authored UV/color and material references, cameras and selected LOD; not native game pixels.","engine":Engine.get_version_info().string,"materials":mtls,"meshes":meshes,"objects":all_objects,"cameras":cams}
 var fo=FileAccess.open(dat+"/native-geometry-manifest.json",FileAccess.WRITE);fo.store_string(JSON.stringify(out,"  ")+"\n");fo.close()
 print("FRONTAGE_ACTUAL ",checks," failures ",failures," meshes ",meshes.size()," placements ",all_objects.size());quit(int(not failures.is_empty()))
