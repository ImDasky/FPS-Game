extends SceneTree
var checks=0
func req(ok:bool,msg:String):
 if not ok:push_error(msg);quit(2);assert(ok,msg)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func rgb(v:Color):return [v.r,v.g,v.b,v.a]
func mat(v:Transform3D):return [ar(v.basis.x),ar(v.basis.y),ar(v.basis.z),ar(v.origin)]
func dump(p,v):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(v,"  ")+"\n");f.close()
func env_snapshot(v:Environment):
 var out={}
 for P in v.get_property_list():
  if int(P.usage)&PROPERTY_USAGE_STORAGE==0:continue
  var k=P.name;var x=v.get(k)
  if x is bool or x is int or x is float or x is String:out[k]=x
  elif x is Color:out[k]=rgb(x)
  elif x is Vector3:out[k]=ar(x)
  elif x is Vector2:out[k]=[x.x,x.y]
  elif x is Resource:out[k]=[x.get_class(),x.resource_path]
  elif x==null:out[k]=null
 return out
func light(L:Light3D):
 var a={"type":L.get_class(),"energy":L.light_energy,"color":rgb(L.light_color),"world":mat(L.global_transform),"cast_shadows":L.shadow_enabled,"visible":L.visible}
 if L is OmniLight3D:
  a["range"]=L.omni_range;a["attenuation"]=L.omni_attenuation;a["size"]=L.light_size
 elif L is DirectionalLight3D:
  a["max_shadow_distance"]=L.directional_shadow_max_distance;a["angular_distance"]=L.light_angular_distance
 return a
func cam(C:Camera3D):return {"transform":mat(C.global_transform),"fov_vertical":C.fov,"near":C.near,"far":C.far,"projection":C.projection,"keep_aspect":C.keep_aspect}
func ray(space,A,B):
 var p=space.intersect_ray(PhysicsRayQueryParameters3D.create(A,B))
 return null if p.is_empty()else [ar(p.position),str(p.collider.name)]
func contacts(space,C):
 var s=SphereShape3D.new();s.radius=.045
 var x=PhysicsShapeQueryParameters3D.new();x.shape=s;x.transform=Transform3D(Basis.IDENTITY,C)
 return space.intersect_shape(x,32).size()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args();var study=load(args[1]).new();var source=load("res://PF_WicklowStreetRoom_008.tscn")
 var mode_names=["baseline","underfilled_negative","balanced_candidate"];var records={};var baseline_env={};var baseline_sun={};var baseline_cam={};var baseline_lights={};var baseline_physics=[];var rays=[]
 for ix in range(21):
  for iz in range(21):
   var X=.17+ix*.177;var Z=-3.83+iz*.18;rays.append([Vector3(X,2.8,Z),Vector3(X,-.21,Z)])
 for ix in range(17):
  for iy in range(17):
   var X=.2+ix*.22;var Y=.15+iy*.15;rays.append([Vector3(X,Y,1.05),Vector3(X,Y,-.5)])
 for mode in mode_names:
  var room=source.instantiate();root.add_child(room);await physics_frame;await physics_frame
  var view=room.get_node("World") as WorldEnvironment;var e=env_snapshot(view.environment)
  var sun=room.get_node("StreetSun") as DirectionalLight3D;var existing=room.get_node("PracticalRoomBounce") as OmniLight3D
  var before_existing=light(existing);req(is_equal_approx(existing.light_energy,.78),"Exact original prior practical setting")
  req(is_equal_approx(sun.light_energy,1.32)and sun.shadow_enabled,"Exact original prior sun setting")
  req(is_equal_approx(view.environment.ambient_light_energy,.39),"Original native ambient property")
  req(study.apply_to_detached_room(room,mode)==null and light(existing)==before_existing,"Fail-closed source apply without explicit detached mark")
  room.set_meta("detached_lighting_study",true)
  var room_cam=Camera3D.new();room_cam.name="DetachedDoorwaySourceEye";room.add_child(room_cam)
  room_cam.position=Vector3(1.92,1.62,.48);room_cam.look_at(Vector3(1.13,1.48,-3.55),Vector3.UP);room_cam.near=.02;room_cam.far=50.;room_cam.keep_aspect=Camera3D.KEEP_HEIGHT
  room_cam.fov=rad_to_deg(2.*atan((36./(2.*27.))/(640./384.)))
  var before_camera={"doorway_inward":cam(room_cam),"original_inside_eye":cam(room.get_node("InsideEye"))}
  var before_sun=light(sun);var num_mesh=room.find_children("*","MeshInstance3D",true,false).size();var num_col=room.find_children("*","CollisionShape3D",true,false).size();var num_lights=room.find_children("*","Light3D",true,false).size()
  var space=root.world_3d.direct_space_state;var before_ground=[]
  for X in rays:before_ground.append(ray(space,X[0],X[1]))
  if mode=="baseline":
   baseline_env=e;baseline_sun=before_sun;baseline_cam=before_camera;baseline_lights=before_existing;baseline_physics=before_ground.duplicate()
  else:
   req(e==baseline_env and before_sun==baseline_sun and before_camera==baseline_cam and before_existing==baseline_lights,"Original fresh source scene unchanged after previous detached test")
   req(before_ground==baseline_physics,"Actual plain original geometry collision data match baseline")
  req(study.apply_to_detached_room(room,"invalid_placeholder")==null,"Invalid profile fails closed")
  req(study.apply_to_detached_room(room,mode)==existing,"Actual exact selected local light settings applied")
  await physics_frame
  req(env_snapshot(view.environment)==baseline_env and light(sun)==baseline_sun,"All stored native Environment exposure/ambient fields and direct sun unchanged")
  req(cam(room_cam)==baseline_cam.doorway_inward and cam(room.get_node("InsideEye"))==baseline_cam.original_inside_eye,"Exact original source camera transforms and projection unchanged")
  req(room.find_children("*","MeshInstance3D",true,false).size()==num_mesh and room.find_children("*","CollisionShape3D",true,false).size()==num_col,"Original geometry and collision node presence unchanged")
  var cfg=study.PROFILE.profiles[mode];req(absf(existing.light_energy-float(cfg.existing_practical_energy))<.000001 and existing.light_color.is_equal_approx(study.col(cfg.existing_practical_color)),"Actual selected profile real native light getters")
  req(existing.global_transform==Transform3D(existing.global_transform.basis,Vector3(3.06,2.43,-2.75)),"Original practical position fixed")
  var result_fill=null
  if cfg.added_local_art_fill:
   var fill=room.get_node("DetachedStudySoftThresholdFill") as OmniLight3D;req(fill!=null and room.find_children("*","Light3D",true,false).size()==num_lights+1,"Actual one detached optional local fill")
   req(fill.position.is_equal_approx(study.vec(cfg.fill.position_m)) and absf(fill.light_energy-float(cfg.fill.light_energy))<.000001 and fill.light_color.is_equal_approx(study.col(cfg.fill.light_color)) and fill.shadow_enabled,"Actual fill parameters")
   req(absf(fill.omni_range-float(cfg.fill.omni_range_m))<.000001 and absf(fill.omni_attenuation-float(cfg.fill.attenuation))<.000001,"Actual range and attenuation properties")
   req(contacts(space,fill.global_position)==0,"Actual opt-in fill art datum clear of original receiver")
   req(fill.find_children("*","CollisionObject3D",true,false).is_empty() and fill.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"Pure render-only local study node")
   result_fill=light(fill)
  else:req(room.find_children("*","Light3D",true,false).size()==num_lights and room.get_node_or_null("DetachedStudySoftThresholdFill")==null,"Baseline and deliberately underfilled profile no extra source")
  for i in range(rays.size()):req(ray(space,rays[i][0],rays[i][1])==before_ground[i],"Actual original geometry query unchanged")
  records[mode]={"actual_env":env_snapshot(view.environment),"actual_sun":light(sun),"actual_practical":light(existing),"actual_optional_local_fill":result_fill,"actual_camera":before_camera,"actual_original_mesh_nodes":num_mesh,"actual_original_collision_shapes":num_col,"all_original_physics_rays_unchanged":rays.size()}
  room.queue_free();await process_frame;await physics_frame
 # Reopen original scene without opt-in, neither original environment nor native practical was modified persistently.
 var final=source.instantiate();root.add_child(final);await physics_frame
 req(env_snapshot(final.get_node("World").environment)==baseline_env and light(final.get_node("StreetSun"))==baseline_sun and light(final.get_node("PracticalRoomBounce"))==baseline_lights and final.get_node_or_null("DetachedStudySoftThresholdFill")==null,"Original reopened fixture untouched")
 dump(args[0],{"study":"R-LIGHT-003","engine":Engine.get_version_info().string,"checks":checks,"actual_original_physical_queries_per_variant":rays.size(),"variants":records,"scope":"Isolated detached source study only; real native source setting getters and original physical invariance; not native GPU, live map, new O asset, or actual real-world light installation."})
 print("WICKLOW_THRESHOLD_LIGHT_STUDY ",checks," native per independent host; ",rays.size()," original queries for each local profile");quit(0)
