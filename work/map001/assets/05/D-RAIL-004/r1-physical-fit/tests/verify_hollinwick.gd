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
 s=load("res://hollinwick/PF_Map001_Hollinwick_Original_Sidewalk_Terminals.tscn").instantiate();root.add_child(s);await physics_frame;await physics_frame
 var src=JSON.parse_string(FileAccess.get_file_as_string("res://hollinwick/Hollinwick-source-register.json"));var dep=JSON.parse_string(FileAccess.get_file_as_string("res://hollinwick/shared-dependencies.json"));var counts={};var excluded:Array[RID]=[];var roles_seen={};var actual_materials={}
 for i in range(4):
  var node=s.get_node("RailGrid"+str(i))if i<3 else s.get_node("StartCaps");var part=("Terminal"if i==2 else"Panel")if i<3 else"StartCaps"
  if i<3:
   excluded.append(node.get_node("SimplifiedStaticArtCollider").get_rid());ck(node.global_position.distance_to(Vector3(1.65,.1,-.25-i*2))<.00001,"exact actual original sidewalk grid placement")
  else:ck(node.global_transform==s.get_node("RailGrid0").global_transform and node.find_children("*","StaticBody3D",true,false).is_empty(),"actual matching start caps exact native transformed placement; no extra collider")
  if i<2:ck(node.get_node("NextSharedPost").global_position.distance_to(s.get_node("RailGrid"+str(i+1)).global_position)<.00001,"shared post marker matches actual next physical receiver")
  for T in ["Near","Far"]:
   var found=node.get_node(T).find_children("*","MeshInstance3D",true,false);var expect=src.all_actual_geometry_roles[part+T].actual_native;ck(found.size()==expect.size(),"actual native physical material roles");var total=0
   for m:MeshInstance3D in found:
    var name=String(m.name);var role="CastFittingZinc"if name.begins_with("CastFittingZinc")else("HardwareZinc"if name.begins_with("HardwareZinc")else"TubeZinc")
    var ct=0;ck(m.visibility_range_begin==(16. if T=="Far"else 0.) and m.visibility_range_end==(16. if T=="Near"else 0.),"exclusive authored near/far visibility selection")
    ck(m.custom_aabb.size.length()>0.,"actual native common LOD culling bound")
    for q in m.mesh.get_surface_count():
     var a=m.mesh.surface_get_arrays(q);var n=a[Mesh.ARRAY_VERTEX].size();ct+=int(a[Mesh.ARRAY_INDEX].size()/3)
     ck(n==a[Mesh.ARRAY_NORMAL].size() and n==a[Mesh.ARRAY_TEX_UV].size() and n==a[Mesh.ARRAY_TEX_UV2].size() and 4*n==a[Mesh.ARRAY_TANGENT].size(),"native actual normals both UVs and tangents")
     var mat:StandardMaterial3D=m.get_surface_override_material(q);var profile=dep.material_profiles[role];var tint=profile.albedo_tint
     ck(mat is StandardMaterial3D and mat.albedo_texture!=null and mat.metallic_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,"actual true five-role original shared zinc textures")
     ck(mat.albedo_color.is_equal_approx(Color(tint[0],tint[1],tint[2],1)) and absf(mat.normal_scale-float(profile.normal_scale))<.00001 and absf(mat.roughness-float(profile.roughness_multiplier))<.00001 and mat.metallic==1.0,"actual local authored material response")
     ck(mat.albedo_texture.resource_path.ends_with("TEX_URB_Zinc_Weathered_001_BaseColor.png") and mat.normal_texture.resource_path.ends_with("TEX_URB_Zinc_Weathered_001_NormalGL.png") and mat.roughness_texture.resource_path.ends_with("TEX_URB_Zinc_Weathered_001_Roughness.png") and mat.metallic_texture.resource_path.ends_with("TEX_URB_Zinc_Weathered_001_Metallic.png") and mat.ao_texture.resource_path.ends_with("TEX_URB_Zinc_Weathered_001_AO.png"),"actual original registered texture references")
     if roles_seen.has(role):ck(roles_seen[role]==mat,"same native material instance across actual modular pieces and LODs")
     else:roles_seen[role]=mat
     actual_materials[role]={"resource":mat.resource_path,"native_normal_scale":mat.normal_scale,"native_roughness":mat.roughness,"native_metallic":mat.metallic}
    ck(ct==int(expect[role].triangles),"exact actual emitted native triangle count");total+=ct
   counts[part+T]=total
 var supports=0;var worst=0.
 for i in range(3):
  var p=s.get_node("RailGrid"+str(i)).global_position
  for x in [-.055,0.,.055]:
   for z in [-.055,0.,.055]:
    var h=ray(p+Vector3(x,.2,z),p+Vector3(x,-.2,z),excluded)
    var good=not h.is_empty() and absf(h.position.y-p.y)<.0002
    ck(good,"actual stock native grade support beneath real flange");supports+=int(good)
    if not h.is_empty():worst=maxf(worst,absf(h.position.y-p.y))
 var barriers=0
 for z in [-.84,-1.6,-2.82,-3.77]:
  var h=ray(Vector3(1.12,.65,z),Vector3(2.3,.65,z));var hit=not h.is_empty() and h.collider.name=="SimplifiedStaticArtCollider"
  ck(hit,"explicit static decorative prop collision proxy only");barriers+=int(hit)
 var walks=[];var ticks=0;var grounded=0
 for dir in [1.,-1.]:
  var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;s.add_child(player);player.position=Vector3(.82,.17,1.5 if dir>0 else -6.5);await physics_frame
  for i in range(25):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var start=player.position;var floor=0;var walls=0
  for i in range(117):
   player.step_motion(1./60.,Vector2(0.,dir));await physics_frame;floor+=int(player.is_on_floor());walls+=int(player.is_on_wall())
  var dist=absf(player.position.z-start.z)
  ck(floor==117 and walls==0 and dist>7.3,"actual original controller passes real modular decorative rail")
  walks.append({"distance_m":dist,"grounded_ticks":floor,"ticks":117,"wall_hits":walls});grounded+=floor;ticks+=117;player.free();await physics_frame
 var out={"engine":Engine.get_version_info().string,"passed":ok,"failures":errors,"actual_native_triangle_counts":counts,"actual_shared_native_material_parameters":actual_materials,"original_stock_grade_support_rays":supports,"worst_native_grade_m":worst,"simplified_static_colliding_prop_rays":barriers,"actual_original_controller_walks":walks,"grounded":grounded,"ticks":ticks,"scope":"Actual fictional inert environment art, native simple static collision proxy, no real safety/design/structural claim, native GPU, projectile, multiplayer or whole art grade."}
 var f=FileAccess.open("res://hollinwick-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close();print("HOLLINWICK ",ok," failures ",errors.slice(0,10));quit(int(not errors.is_empty()))
func _initialize()->void:call_deferred("run")
