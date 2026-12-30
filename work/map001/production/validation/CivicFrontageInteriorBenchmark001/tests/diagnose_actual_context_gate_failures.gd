extends SceneTree
func _initialize():run.call_deferred()
func ray(room:Node3D,a:Vector3,b:Vector3,ex:Array[RID]=[]):
 var q=PhysicsRayQueryParameters3D.create(a,b,1,ex);q.hit_back_faces=true
 return room.get_world_3d().direct_space_state.intersect_ray(q)
func vv(v:Vector3):return [v.x,v.y,v.z]
func capsule(room:Node3D,t:Node3D,exceptions:Array[String])->Dictionary:
 var body=CharacterBody3D.new();body.collision_layer=16;body.collision_mask=1;body.floor_snap_length=.12;body.safe_margin=.001;body.max_slides=5
 var c=CollisionShape3D.new();var shape=CapsuleShape3D.new();shape.radius=.278;shape.height=1.72;c.shape=shape;body.add_child(c);room.add_child(body);body.global_position=t.to_global(Vector3(2.31,.90,-1.29))
 for k in exceptions:
  var target=room.get_node_or_null(k) as CollisionObject3D
  assert(target!=null);body.add_collision_exception_with(target)
 await physics_frame;await physics_frame
 var velocity=t.global_transform.basis*Vector3(0,0,1.24)
 var n=0;var walls=0;var contacts=[];var paths:Array[String]=[]
 for i in range(128):
  body.velocity.y=-.7 if body.is_on_floor()else maxf(-5.,body.velocity.y-9.81/60.);body.velocity.x=velocity.x;body.velocity.z=velocity.z;body.move_and_slide()
  if i>=10 and body.is_on_floor():n+=1
  if body.is_on_wall():
   walls+=1
   for j in range(body.get_slide_collision_count()):
    var x=body.get_slide_collision(j);var no=x.get_normal()
    if absf(no.y)>.6:continue
    var col=room.get_path_to(x.get_collider())
    if str(col)not in paths:paths.append(str(col))
    contacts.append({"tick":i,"collider":str(col),"actual_contact_world":vv(x.get_position()),"contact_room_local":vv(t.to_local(x.get_position())),"normal":vv(no)})
  await physics_frame
 var f=t.to_local(body.global_position);var r={"body_only_exceptions":exceptions,"grounded":n,"wall_hits":walls,"final_local":vv(f),"actual_contact_paths":paths,"actual_contacts":contacts,"pass":f.z>.99 and n>=115 and walls==0}
 body.queue_free();await physics_frame;return r
func run():
 var room=load("res://PF_Map001_CivicFrontageInteriorBenchmark001.tscn").instantiate() as Node3D;root.add_child(room);await process_frame;await physics_frame;await physics_frame
 var t=room.get_node("InnerRoom")as Node3D;var ent=room.get_node("ExistingFrontage/Context/WicklowEntry");var miss=[];var found=0
 for side in ["West","East"]:
  var lo=.956 if side=="West"else 2.713;var hi=1.332 if side=="West"else 3.023
  for i in range(9):
   for k in range(11):
    var x=lerpf(lo,hi,i/8.);var y=lerpf(.193,2.141,k/10.)
    var a=t.to_global(Vector3(x,y,.55));var b=t.to_global(Vector3(x,y,-.24));var h=ray(room,a,b)
    var good=not h.is_empty() and h.collider==ent.get_node("Glass")and absf(t.to_local(h.position).z-.0845)<.0018
    if good:found+=1;continue
    var ex:Array[RID]=[]
    if not h.is_empty():ex.append(h.rid)
    var revised=ray(room,a,b,ex);var control=not revised.is_empty()and revised.collider==ent.get_node("Glass")and absf(t.to_local(revised.position).z-.0845)<.0018
    miss.append({"side":side,"local_sample":[x,y],"actual_original_first_hit":""if h.is_empty()else str(room.get_path_to(h.collider)),"actual_original_hit_position_room_local":null if h.is_empty()else vv(t.to_local(h.position)),"read_only_ray_excluding_actual_first_hit":""if revised.is_empty()else str(room.get_path_to(revised.collider)),"actual_glass_found_with_only_ray_exclusion":control})
 var first=await capsule(room,t,[])
 var exc:Array[String]=[];for p in first["actual_contact_paths"]:exc.append(p)
 var second=await capsule(room,t,exc)
 var out={"scope":"Read-only actual unchanged full fixture; diagnostic rays exclude only directly observed non-glass collider; original strict gate remains failed. Counterfactual capsule has body-only exception to exact observed wall-contact collider, NOT a production change or actual pass.","actual_unmodified_forward_glass_hits":found,"actual_missed_original_glass_ray_diagnoses":miss,"actual_unmodified_failed_capsule":first,"diagnostic_capsule_only_local_collision_exception":second,"no_original_source_or_fixture_body_changes":true}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(out,"  ")+"\n");f.close()
 print("ACTUAL_CONTEXT_DIAGNOSIS ",found," misses ",miss," actual capsule paths ",first["actual_contact_paths"]," control ",second["pass"]);quit()
