extends SceneTree
func _initialize():go.call_deferred()
func ray(x:float,z:float):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.15,z),Vector3(x,-.30,z),1))
func go():
 var p=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn")
 for x in [0.,2.]:
  var f=p.instantiate();root.add_child(f);f.position.x=x
 await physics_frame;await physics_frame
 var same=FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6"
 var hit=0;var p0=[]
 for x in [.1,.4,.9,1.999,2.,2.001,2.4,3.7]:
  for z in [.1,.5,1.,1.5,1.9]:
   var q=ray(x,z);if not q.is_empty()and absf(q.position.y)<.00005:hit+=1
 var b=load("res://player/relay_player.tscn").instantiate();b.local_input_enabled=false;root.add_child(b);b.position=Vector3(.6,.03,1.);await physics_frame;await physics_frame
 for i in range(10):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
 for dest in [Vector3(3.3,0,1.),Vector3(.6,0,1.)]:
  var ticks=0;var floor=0
  for j in range(280):
   var v=Vector2(dest.x-b.position.x,dest.z-b.position.z);var dist=v.length();var d=v.normalized()*minf(1.,dist*1.85)if dist>.012 else Vector2.ZERO
   b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1;if b.is_on_floor():floor+=1
   await physics_frame
   if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
  var err=Vector2(dest.x-b.position.x,dest.z-b.position.z).length()
  p0.append({"end":[b.position.x,b.position.y,b.position.z],"ticks":ticks,"grounded":floor,"horizontal_error":err,"height_error":absf(b.position.y),"pass":err<.035 and absf(b.position.y)<.025 and floor>=ticks-6})
 var ok=same and hit==40 and p0.all(func(q):return q.pass)
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"exact_original_player_hashes":same,"nominal_actual_floor_seam_rays":hit,"total":40,"actual_original_pedestrian_baseline":p0,"pass":ok},"  ")+"\n");f.close();print("Actual original floor/controller preflight ",ok," ",p0);quit(0 if ok else 6)
