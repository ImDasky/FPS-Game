extends SceneTree
const P="res://assets/map001/architecture/A-WALL-008/"
func _initialize():run.call_deferred()
func inter(x:float,z:float,layer:int,length:float):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,length*.72+.013,z),Vector3(x,-length*.28+.013,z),layer);q.hit_back_faces=true
 var h=root.world_3d.direct_space_state.intersect_ray(q);return h.position.y if not h.is_empty() else -100.
func run():
 var a=load(P+"PF_WicklowEntranceThreshold_008.tscn").instantiate();root.add_child(a)
 var all={}
 for tier in ["Near","Far"]:
  var m=a.get_node(tier).mesh as ArrayMesh;var probe=StaticBody3D.new();probe.collision_layer=2;probe.collision_mask=0;var sh=CollisionShape3D.new();var model=m.create_trimesh_shape();model.backface_collision=true;sh.shape=model;probe.add_child(sh);root.add_child(probe)
  await physics_frame;await physics_frame
  var tests={}
  for length in [.09,.30,.90,2.5,5.,25.,75.]:
   var data={}
   for off in [0.,.00008,.00021,-.00021]:
    var ok=0;var miss=0;var ymin=10.;var ymax=-10.
    for k in range(25):
     var x=lerpf(1.46,2.54,k/24.)
     for z in [.221,.236]:
      var y=inter(x,z+off,2,length);var lo=inter(x,z-.0023,2,length);var hi=inter(x,z+.0023,2,length)
      var dep=((lo+hi)*.5-y)*1000; ymin=minf(ymin,dep);ymax=maxf(ymax,dep)
      if minf(y,minf(lo,hi))<.003:miss+=1
      if dep>.90 and dep<1.9:ok+=1
    data[str(off)]={"positive_stations":ok,"samples":50,"one_or_more_rays_missed_top":miss,"actual_range_mm":[ymin,ymax]}
   tests[str(length)]=data
  all[tier]=tests;probe.queue_free();await process_frame;await physics_frame
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(all,"  ")+"\n");f.close();print("REAL_DEBUG_NATIVE_FINISHED");quit()
