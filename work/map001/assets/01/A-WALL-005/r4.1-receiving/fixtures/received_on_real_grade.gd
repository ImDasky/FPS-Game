extends SceneTree
const P="res://assets/map001/architecture/A-WALL-005/PF_URB_Sablewick_Formed_Corner_Facade_005.tscn"
func _initialize():go.call_deferred()
func gethit(x:float,z:float):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,.12,z),Vector3(x,-.10,z),1);return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var facade=load(P).instantiate();root.add_child(facade);var walk=load("res://D-SIDEWALK-001.tscn").instantiate();walk.rotation=Vector3(0,-PI*.5,0);walk.position=Vector3(0,-.10,.05);root.add_child(walk);await physics_frame;await physics_frame
 var passed=0;var edge=0;var maxdelta=0.;var total=0;var no_wall=false
 for j in range(61):
  var x=.02+3.96*j/60.
  for z in [.299,.315,.45,.850,1.650]:
   var h=gethit(x,z);total+=1
   if not h.is_empty() and h.collider==walk.get_node("WalkGrade"):
    maxdelta=maxf(maxdelta,absf(h.position.y))
    if absf(h.position.y)<.000015:passed+=1
  var n=PhysicsRayQueryParameters3D.create(Vector3(x,.055,.335),Vector3(x,.055,.09),1);var hit=root.world_3d.direct_space_state.intersect_ray(n)
  var expected_z=.293 if x<=3.84 else .09+sqrt(.203*.203-(x-3.84)*(x-3.84))
  if not hit.is_empty() and hit.collider==facade.get_node("MasonryContact") and absf(hit.position.z-expected_z)<.0004:edge+=1
 # Wrong receiver transform drops pavement by 12mm, preserving every other shape; acceptance must not mistake it for a good placement.
 walk.position.y-=.012;await physics_frame;await physics_frame
 var neg=0
 for j in range(61):
  var hit=gethit(.02+3.96*j/60.,.335)
  if not hit.is_empty() and hit.collider==walk.get_node("WalkGrade") and absf(hit.position.y+.012)<.000015:neg+=1
 var d={"engine":Engine.get_version_info().string,"original_receiver":"D-SIDEWALK-001 end-to-end R4 same display GLBs, native WalkGrade 1.8x.13x4m; rotate -90deg at (0,-.1,.05), no reauthoring","real_grade_stations":total,"grade_on_original_walkplane":passed,"max_abs_grade_error_m":maxdelta,"seated_plinth_side_rays":edge,"deliberately_dropped_12mm_receiver_refused":neg,"pass":passed==305 and edge==61 and neg==61}
 var f=FileAccess.open(OS.get_environment("SABLE_WALK"),FileAccess.WRITE);f.store_string(JSON.stringify(d,"  ")+"\n");f.close();print(d);quit(0 if d["pass"] else 4)
