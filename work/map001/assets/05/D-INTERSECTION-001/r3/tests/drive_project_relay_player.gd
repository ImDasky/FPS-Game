extends SceneTree
func _initialize():call_deferred("go")
func curve(north:bool,t:float,u:float)->Vector2:
 var rad=2.5-u
 return Vector2(10.5-rad*sin(t),14.5-rad*cos(t)) if north else Vector2(10.5-rad*cos(t),1.5+rad*sin(t))
func run_path(player_piece:PackedScene,points:Array,level:float)->Dictionary:
 var pl=player_piece.instantiate();pl.local_input_enabled=false;root.add_child(pl);pl.position=Vector3(points[0].x,level+.04,-points[0].y)
 for it in range(40):await physics_frame;pl.step_motion(1./60.,Vector2.ZERO)
 var start_settled=pl.is_on_floor();var hits=0;var total=0;var walls=0;var peak_error=0.;var lens=pl.get_node("Head/Camera3D").fov;var camera_height=pl.get_node("Head").position.y;var sh=pl.get_node("CollisionShape3D").shape
 for i in range(1,points.size()):
  var goal=points[i];var ct=0
  while ct<530:
   var pos=Vector2(pl.position.x,-pl.position.z);var off=goal-pos
   if off.length()<.030:break
   var input=off.normalized()*minf(1.,off.length()*4.)
   await physics_frame;pl.step_motion(1./60.,input);ct+=1;total+=1
   if pl.is_on_floor():hits+=1
   if pl.is_on_wall():walls+=1
   peak_error=maxf(peak_error,absf(pl.global_position.y-level))
  if ct>=530:break
 var error=Vector2(pl.position.x,-pl.position.z).distance_to(points[-1]);pl.queue_free();await process_frame
 return {"production_step_ticks":total,"grounded_ticks":hits,"wall_contacts":walls,"settled":start_settled,"arrival_error_m":error,"largest_floor_offset_m":peak_error,"camera_eye_above_soles_m":camera_height,"production_fov":lens,"production_capsule_radius":sh.radius,"production_capsule_height":sh.height}
func go():
 var map=load("res://calver/PF_Map001_Calver_Three_Port_Proof.tscn");var pl=load("res://player/relay_player.tscn");if not map or not pl:quit(2);return
 var kit=map.instantiate();root.add_child(kit);await physics_frame;var runs=[];var fail=[];var paths=[[Vector2(4,-2.5),Vector2(4,18.1)],[Vector2(4,2.1),Vector2(5.8,7.8),Vector2(18.2,7.8)],[Vector2(17.8,8.2),Vector2(4.1,8.2),Vector2(4.1,17.3)]]
 for north in [false,true]:
  var pts=[]
  for i in range(13):pts.append(curve(north,i*PI/24.,1.02))
  paths.append(pts)
 for i in range(paths.size()):
  var r=await run_path(pl,paths[i],.1 if i>=3 else 0.);runs.append(r)
  if not r.settled or r.grounded_ticks!=r.production_step_ticks or r.wall_contacts or r.arrival_error_m>.031 or r.largest_floor_offset_m>.004:fail.append(i)
 print("CALVER_PROJECT_CONTROLLER "+JSON.stringify({"asset":"D-INTERSECTION-001 R3","real_existing_project":ProjectSettings.get_setting("application/config/name"),"original_project_controller_scene":pl.resource_path,"runs":runs,"failures":fail,"limits":"Unmodified actual local production pilot controller in an isolated copy of its real project. Not a multiplayer session or a target GPU test."}));quit(0 if fail.is_empty()else 1)
