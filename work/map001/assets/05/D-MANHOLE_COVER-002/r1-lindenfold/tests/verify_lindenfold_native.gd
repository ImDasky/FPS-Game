extends SceneTree
var checks=0
var fails=[]
func ck(ok:bool,msg:String)->void:
 if ok:checks+=1
 else:fails.append(msg)
func ray(h:Node3D,p:Vector2)->Dictionary:
 return h.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x,.42,p.y),Vector3(p.x,-.21,p.y),1))
func measures()->void:
 var host=load("res://lindenfold/PF_Map001_Lindenfold_ActualStockFixture.tscn").instantiate();root.add_child(host);await physics_frame;await physics_frame
 var replacement=host.get_node("Replacement");ck(not replacement.get_node("Near").visible and not replacement.get_node("Far").visible,"uncut original visual stock is hidden; actual new seat/face not overlaid by the old source slab")
 var orig=load("res://D-SIDEWALK-001.tscn").instantiate();var s=orig.get_node("WalkGrade/Grade");var t=replacement.get_node("WalkGrade/Grade");ck(s.shape is BoxShape3D and t.shape is BoxShape3D and s.shape.size==t.shape.size and s.position==t.position and s.shape==t.shape,"real inherited original walk proxy resource exactly unchanged");orig.free()
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://lindenfold/Lindenfold-physical-register.json"));var maps={};var counts={};var visuals=replacement.get_node("ActualFolioReceiverVisuals")
 for tier in ["Near","Far"]:
  var a=visuals.get_node(tier).find_children("*","MeshInstance3D",true,false);ck(a.size()==6,"actual six imported physical receiver/seat/rim/plate/crest roles "+tier);var totals={}
  for m:MeshInstance3D in a:
   var n=String(m.name);var role=""
   for candidate in ["ReceiverCastSlab","ReceiverWalkJoint","SeatCast","OuterCasting","CoverFace","LeafRelief"]:
    if n.begins_with(candidate):role=candidate;break
   ck(not role.is_empty(),"actual expected native role "+n);ck(m.mesh.get_surface_count()==1,"one native surface per actual source role");ck(m.visibility_range_begin==(20. if tier=="Far"else 0.) and m.visibility_range_end==(20. if tier=="Near"else 0.),"native exact exclusive near/far threshold")
   var ar=m.mesh.surface_get_arrays(0);var count=int(ar[Mesh.ARRAY_INDEX].size()/3);totals[role]=count;var expected=0
   for k in source.native_tiers[tier].source_roles:
    if String(k).begins_with(role):expected=int(source.native_tiers[tier].source_roles[k]);break
   ck(count==expected,"exact imported actual source triangle count "+n);var v=ar[Mesh.ARRAY_VERTEX];ck(v.size()==ar[Mesh.ARRAY_NORMAL].size() and v.size()==ar[Mesh.ARRAY_TEX_UV].size() and v.size()==ar[Mesh.ARRAY_TEX_UV2].size() and ar[Mesh.ARRAY_TANGENT].size()==v.size()*4,"actual native normals and UV0/UV2/tangent")
   var mat=m.get_surface_override_material(0)as StandardMaterial3D;var expected_mat=load("res://lindenfold/finish/MAT_Lindenfold_"+role+".tres" if role in ["OuterCasting","CoverFace","LeafRelief"]else ("res://MAT_URB_Sidewalk_Joint.tres" if role=="ReceiverWalkJoint"else "res://MAT_URB_Sidewalk_ConcreteShared.tres"));ck(mat==expected_mat,"exact registered runtime material for role")
   if role in ["CoverFace","OuterCasting","LeafRelief"]:
    ck(mat.albedo_texture.resource_path=="res://lindenfold/finish-r11/Lindenfold_cast_base.jpg","R11 exact cast base readback")
    ck(mat.roughness_texture.resource_path=="res://lindenfold/finish-r11/Lindenfold_cast_rough.jpg","R11 exact cast roughness readback")
    ck(mat.normal_texture.resource_path=="res://lindenfold/finish-r11/Lindenfold_cast_normal.jpg","R11 exact new physical-scale surface normal source")
    ck(mat.albedo_texture.get_width()==768 and mat.normal_texture.get_width()==768 and mat.roughness_texture.get_width()==768,"R11 imported original 768px textures")
    ck(mat.normal_scale>.50 and mat.normal_scale<.90,"R11 actual role-dependent normal response")
   for im in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]+([mat.metallic_texture]if role in ["OuterCasting","CoverFace","LeafRelief"] else []):
    ck(im!=null and im.get_width()>0 and im.get_height()>0,"actual exactly registered shared native PBR input")
    if im:maps[im.resource_path]=true
  counts[tier]=totals
 ck(maps.size()==9,"nine genuine maps: four concrete, two original zinc and three localized cast-finish maps")
 var stations=0;var worst=0.;var joints=0;var slot_proxy=0
 for iz in range(81):
  var z=3.96-11.92*iz/80.
  for x in [.23,.4,.7,1.1,1.5,1.98,-7.8,-4.,-1.,-.03,.13]:
   var expect=0. if x<0. else .1;var h=ray(host,Vector2(x,z));var ok=not h.is_empty() and absf(h.position.y-expect)<.0002 and h.normal.y>.9;ck(ok,"actual continuous original physical stock grade "+str([x,z,expect]));stations+=int(ok)
   if not h.is_empty():worst=maxf(worst,absf(h.position.y-expect))
 for z in [0.,-4.]:
  for x in [.23,.40,.7,1.1,1.5,1.98,-7.8,-4.,-1.,-.03,.13]:
   var a=ray(host,Vector2(x,z-.0005));var b=ray(host,Vector2(x,z+.0005));var good=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002;ck(good,"actual inherited receiver-mate grade seam");joints+=int(good)
 for q in source.leaf_samples:
  var h=ray(host,Vector2(float(q.x),float(q.z)));var good=not h.is_empty() and absf(h.position.y-.1)<.0002;ck(good,"original unchanged walking proxy at each real raised cast leaf");slot_proxy+=int(good)
 var negative=0
 for xy in [Vector2(2.02,-2.),Vector2(-8.02,-2.),Vector2(1.1,4.02),Vector2(1.1,-8.02)]:
  var good=ray(host,xy).is_empty();ck(good,"native absence outside original receiver fixture");negative+=int(good)
 var walks=[];var ticks_all=0;var grounded_all=0
 for x in [1.1,-2.]:
  for sign in [1.,-1.]:
   var start=2. if sign>0 else -6.;var finish=-6. if sign>0 else 2.;var p=load("res://player/relay_player.tscn").instantiate();p.local_input_enabled=false;host.add_child(p);p.position=Vector3(x,.25,start);await physics_frame
   for k in range(25):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var g=0;var ticks=0;var walls=0;var lateral=0.;var start_actual=p.position.z
   for k in range(130):
    if absf(p.position.z-finish)<.14:break
    p.step_motion(1./60.,Vector2(0,sign));await physics_frame;ticks+=1;g+=int(p.is_on_floor());walls+=int(p.is_on_wall());lateral=maxf(lateral,absf(p.position.x-x))
   var distance=absf(p.position.z-start_actual);ck(g==ticks and walls==0 and distance>7.7 and lateral<.15,"actual original stock player controller traverses untouched proxy and both actual receivers "+str([x,sign,distance,g,ticks,walls]));walks.append({"lane":x,"direction":sign,"actual_advance_m":distance,"grounded":g,"ticks":ticks,"walls":walls,"max_lateral":lateral});ticks_all+=ticks;grounded_all+=g;p.free();await physics_frame
 var results={"engine":Engine.get_version_info().string,"status":"PASS" if fails.is_empty()else "FAIL","passed":checks,"failures":fails,"actual_native_triangle_counts":counts,"actual_unique_shared_PBR_maps":maps.size(),"actual_original_physical_grade_stations":stations,"max_actual_physics_grade_error_m":worst,"actual_stock_mate_seam_pairs":joints,"actual_raised_leaf_unchanged_controller_grade_samples":slot_proxy,"actual_outside_negative_controls":negative,"actual_original_controller":walks,"actual_physical_controller_ticks":ticks_all,"actual_grounded_ticks":grounded_all,"scope":"Actual Godot native mesh/import/physics only. Real recess, relief and mating contacts independently verified on actual emitted GLBs, original walk proxy intentionally preserved. No GPU/gameplay/performance or real equipment claim."};var f=FileAccess.open("res://lindenfold-native-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(results,"  "));f.close();print("LINDENFOLD ",checks," raw failures ",fails.slice(0,10));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("measures")
