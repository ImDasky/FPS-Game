extends SceneTree
var ok=0
var errors=[]
var s:Node3D
func ck(b:bool,msg:String)->void:
 if b:ok+=1
 else:errors.append(msg)
func ray(a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:
 return s.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func run()->void:
 s=load("res://larkspur/PF_Map001_Larkspur_Real_Aligned_Courtyard_Sidewalk.tscn").instantiate();root.add_child(s);await physics_frame;await physics_frame
 var src=JSON.parse_string(FileAccess.get_file_as_string("res://larkspur/Larkspur-original-source-register.json"));var counts={};var excluded:Array[RID]=[]
 for i in range(3):
  var p=s.get_node("RailGrid"+str(i));var part="TerminalPost"if i==2 else"Panel";excluded.append(p.get_node("SimplifiedStaticPlayerBarrier").get_rid())
  ck(p.global_position.distance_to(Vector3(1.65,.1,-.25-i*2))<.00001,"actual registered grid and ground placement")
  if i<2:ck(p.get_node("NextSharedPost").global_position.distance_to(s.get_node("RailGrid"+str(i+1)).global_position)<.00001,"shared post exact terminal")
  for T in ["Near","Far"]:
   var found=p.get_node(T).find_children("*","MeshInstance3D",true,false);ck(found.size()==3,"three native physical material roles");var total=0
   for m:MeshInstance3D in found:
    var txt=String(m.name);var role="ZincHardware"if txt.begins_with("ZincHardware")else("WeldEnamel"if txt.begins_with("WeldEnamel")else"RailEnamel");var ct=0
    ck(m.visibility_range_begin==(14. if T=="Far"else 0.) and m.visibility_range_end==(14. if T=="Near"else 0.),"exclusive native LOD")
    for q in range(m.mesh.get_surface_count()):
     var a=m.mesh.surface_get_arrays(q);var n=a[Mesh.ARRAY_VERTEX].size();ct+=int(a[Mesh.ARRAY_INDEX].size()/3)
     ck(n==a[Mesh.ARRAY_NORMAL].size() and n==a[Mesh.ARRAY_TEX_UV].size() and n==a[Mesh.ARRAY_TEX_UV2].size() and 4*n==a[Mesh.ARRAY_TANGENT].size(),"actual tangent and both UVs")
     var mat=m.get_surface_override_material(q)
     if role=="ZincHardware":
      ck(mat is StandardMaterial3D and mat.albedo_texture!=null and mat.metallic_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,"true canonical authored zinc PBR")
     else:
      ck(mat is ShaderMaterial and mat.shader!=null and Color(mat.get_shader_parameter("binder_colour")).is_equal_approx(Color(.2,.255,.22,1)),"actual stock enamel compiled shader instance")
      ck(absf(float(mat.get_shader_parameter("roughness_bias"))-(.033 if role=="WeldEnamel"else .015))<.00001,"distinct actual weld coating roughness")
    ck(ct==int(src.physical_structural_roles[part+T].actual_native[role].triangles),"actual emitted native role triangle count");total+=ct
   counts[part+T]=total
 var seats=0;var worst=0.
 for i in range(3):
  var p=s.get_node("RailGrid"+str(i)).global_position
  for x in [-.048,0,.048]:
   for z in [-.048,0,.048]:
    var h=ray(p+Vector3(x,.23,z),p+Vector3(x,-.2,z),excluded);var good=not h.is_empty() and absf(h.position.y-p.y)<.0002;ck(good,"actual original sidewalk seat");seats+=int(good)
    if not h.is_empty():worst=maxf(worst,absf(h.position.y-p.y))
 var barriers=0
 for z in [-.84,-1.6,-2.82,-3.77]:
  var h=ray(Vector3(1.12,.65,z),Vector3(2.3,.65,z));var hit=not h.is_empty()and h.collider.name=="SimplifiedStaticPlayerBarrier";ck(hit,"explicit continuous player collision proxy");barriers+=int(hit)
 var runs=[];var ticks=0;var grounded=0
 for dir in [1.,-1.]:
  var p=load("res://player/relay_player.tscn").instantiate();p.local_input_enabled=false;s.add_child(p);p.position=Vector3(.82,.17,1.5 if dir>0 else-6.5);await physics_frame
  for i in range(25):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var from=p.position;var floor=0;var walls=0
  for i in range(117):
   p.step_motion(1./60.,Vector2(0.,dir));await physics_frame;floor+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var dist=absf(p.position.z-from.z);ck(floor==117 and walls==0 and dist>7.3,"actual original controller sidewalk path remains clear");runs.append({"actual_distance":dist,"grounded":floor,"ticks":117,"walls":walls});ticks+=117;grounded+=floor;p.free();await physics_frame
 var o={"engine":Engine.get_version_info().string,"passed":ok,"failures":errors,"actual_native_triangles":counts,"seated_original_stock_grade_rays":seats,"worst_native_grade_m":worst,"simplified_player_barrier_rays":barriers,"actual_original_controller_walks":runs,"actual_grounded":grounded,"ticks":ticks,"scope":"Actual decorative rail assembly, native material, collision and original stock sidewalk; no projectile or safety claim, native GPU or overall art grade."};var f=FileAccess.open("res://larkspur-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close();print("LARKSPUR ",ok,errors.slice(0,6));quit(int(not errors.is_empty()))
func _initialize()->void:call_deferred("run")
