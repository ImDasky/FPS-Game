extends SceneTree
# Actual native-source geometric assembly proof. Physics ray proxies only; no game/runtime performance or optical claim.
var tests:Dictionary={}
var fail:Array=[]
var rows:Dictionary={}
func check(n:String,yes:bool):
 tests[n]=yes
 if not yes:fail.append(n)
func _initialize():run.call_deferred()
func proxy(root_node:Node3D,n:MeshInstance3D,bit:int):
 var b=StaticBody3D.new()
 b.collision_layer=bit;b.collision_mask=0
 var s=CollisionShape3D.new()
 var shape=n.mesh.create_trimesh_shape();shape.backface_collision=true
 s.shape=shape;b.add_child(s);root_node.add_child(b);b.global_transform=n.global_transform
func ray(a:Vector3,b:Vector3,bit:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func front(x:float,y:float,bit:int):return ray(Vector3(x,y,.8),Vector3(x,y,-.35),bit)
func same_hit(a:Dictionary,b:Dictionary,t:float=.000001):
 return a.is_empty()==b.is_empty()and(a.is_empty() or a.position.distance_to(b.position)<=t)
func group_bounds(root_node:Node3D,children:Array):
 var first=true;var b=AABB()
 for path in children:
  var m=root_node.get_node(path)as MeshInstance3D
  var q=m.global_transform*m.get_aabb()
  b=q if first else b.merge(q)
  first=false
 return b
func bounds_pair(a:AABB,b:AABB):
 return [a.position,a.end,b.position,b.end]
func minmax(v:Array):return [v.min(),v.max()]
func run():
 var r=load("res://PF_RidgemereMixedTrimShutterAssembly001.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var walls=[r.get_node("BayWest"),r.get_node("BayEast")]
 var bands=[r.get_node("BandWest0"),r.get_node("BandWest1"),r.get_node("BandEast0"),r.get_node("BandEast1")]
 var shutters=[r.get_node("ShuttersWest"),r.get_node("ShuttersEast")]
 var expected=[-4.,0.]
 for i in range(2):
  check("exact unchanged old wall root and fixture placement %d"%i,walls[i].position==Vector3(expected[i],0,0)and walls[i].scene_file_path.contains("A-WALL-007"))
  check("exact muted shutter fixture source and same bay origin %d"%i,shutters[i].position==walls[i].position and shutters[i].scene_file_path.contains("MutedPair"))
 for i in range(4):
  check("exact 2m accessory-grid origin and source %d"%i,bands[i].position==Vector3(-4.+2.*i,0,0)and bands[i].scene_file_path.contains("Kingsgate"))
 var source_counts={}
 for tier in [0,1]:
  var g="Near" if tier==0 else "Far"
  var counts=[0,0,0]
  for w in walls:
   for m in w.get_node(g).get_children():
    counts[0]+=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
    if m.name=="FourRealPaneLights":proxy(r,m,8<<tier)
    elif m.name=="PiercedRenderedShell":proxy(r,m,2<<tier)
    elif m.name in ["TwinRebatedLiners","SetbackSashLeaves"]:proxy(r,m,32<<tier)
  for b in bands:
   var st=b.get_node(g+"/Stone")
   counts[1]+=st.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
   proxy(r,st,128<<tier)
   for m in b.get_node("Common").get_children():counts[1]+=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
  for s in shutters:
   for m in s.get_node(g).get_children():
    counts[2]+=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
    proxy(r,m,1024<<tier)
   counts[2]+=s.get_node("Common/SeatPads").mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
  source_counts[g]=counts
 for b in bands:
  for m in b.get_node("Common").get_children():proxy(r,m,512)
 for s in shutters:proxy(r,s.get_node("Common/SeatPads"),4096)
 await physics_frame;await physics_frame
 var pane_deltas=[]
 var seat_gaps=[]
 var open_mid=[]
 var bound_min=[]
 var seam_depths=[]
 var receiver_bound_overlap=[]
 var original_front=[]
 var accessory_rays=0
 # Exact mesh AABB separation between all band and shutter tiers, including common meshes.
 for bt in ["Near","Far"]:
  for st in ["Near","Far"]:
   for i in range(4):
    for j in range(2):
     var a=group_bounds(bands[i],[bt+"/Stone","Common/Backing","Common/Joint"])
     var b=group_bounds(shutters[j],[st+"/Timber",st+"/Slats",st+"/Hardware","Common/SeatPads"])
     var margin=b.position.y-a.end.y
     bound_min.append(margin*1000.)
     check("mixed tier %s %s band %d shutter %d nonintersecting actual geometric AABBs"%[bt,st,i,j],margin>.20 and not a.intersects(b))
 # Four actual 2m segments at 8m fixture, including the actual original 4m receiver junction.
 for k in [-2.,0.,2.]:
  for lt in [128,256]:
   for rt in [128,256]:
    for y in [.58,.644,.707]:
     var l=front(k-.012,y,lt);var h=front(k+.012,y,rt)
     var lm=front(k-.002,y,lt);var hm=front(k+.002,y,rt)
     var lb=front(k-.002,y,512);var rb=front(k+.002,y,512)
     var good=not l.is_empty()and not h.is_empty()and lm.is_empty()and hm.is_empty()and not lb.is_empty()and not rb.is_empty()
     if good:
      seam_depths.append(minf(l.position.z-lb.position.z,h.position.z-rb.position.z)*1000.)
      good=absf(lb.position.z-rb.position.z)<.00035 and l.position.z-lb.position.z>.003 and h.position.z-rb.position.z>.003
     check("mixed-Lod real open and backed join %.0f %.3f %d %d"%[k,y,lt,rt],good)
 # Actual original window fields and original sash separations, all combinations with both accessory LODs.
 # Each near and far wall is sampled separately, preserving the actually loaded original field.
 for origin in [-4.,0.]:
  for y in [1.14,1.37,1.78,2.11]:
   for localx in [1.15,1.33,1.58,1.69,2.31,2.53,2.75]:
    var x=origin+localx
    for wt in [0,1]:
     var p=front(x,y,8<<wt)
     var f=front(x,y,32<<wt)
     var correct=(not f.is_empty()and p.is_empty())if absf(localx-1.69)<.00001 else not p.is_empty()
     check("original selected pane/sash %f %.2f tier %d"%[x,y,wt],correct)
     for bt in [0,1]:
      for st in [0,1]:
       var mask=(128<<bt)|512|(1024<<st)|4096
       var q=front(x,y,mask)
       accessory_rays+=1
       check("no accessory in original selected window ray %f %.2f %d%d%d"%[x,y,wt,bt,st],q.is_empty() and correct)
       var oldmask=(8<<wt)|(32<<wt)
       var base=front(x,y,oldmask)
       var combined=front(x,y,oldmask|mask)
       check("actual original pane/frame surface unchanged by accessories %f %.2f %d%d%d"%[x,y,wt,bt,st],same_hit(base,combined))
       if not base.is_empty()and not combined.is_empty():pane_deltas.append(base.position.distance_to(combined.position)*1000.)
 # Both original bays; roof and below/above accessories remain unchanged, open mid-gap is not filled by either.
 for origin in [-4.,0.]:
  for x in [.12,.84,1.85,3.23,3.87]:
   for y in [.82,.85,.875]:
    for bt in [0,1]:
     for st in [0,1]:
      var q=front(origin+x,y,(128<<bt)|512|(1024<<st)|4096)
      check("actual accessory-free mid-gap %f %.3f %d%d"%[origin+x,y,bt,st],q.is_empty())
      accessory_rays+=1
 # Verify actual native collision only: nearest surface of band vs shutter at sample locations and original unaffected face between.
 for origin in [-4.,0.]:
  for x in [.83,1.96]:
   var t=front(origin+x,.644,1);var s=front(origin+x,1.61,1);var old=front(origin+x,.865,1)
   var ok=not t.is_empty()and not s.is_empty()and not old.is_empty()
   if ok:
    ok=t.position.z>.30 and t.position.z<.34 and s.position.z>.33 and s.position.z<.35 and old.position.z<.26
    original_front.append(old.position.z)
   check("actual native static layer samples distinct band/shutter/old face %.2f"%[origin+x],ok)
 # Whole count is the actual loaded authored array accumulation (not draw call/frame performance).
 check("four trim instances use exact expected total triangles",source_counts.Near[1]==11304*4 and source_counts.Far[1]==3424*4)
 check("two shutter instances use exact expected total triangles",source_counts.Near[2]==2552*2 and source_counts.Far[2]==1424*2)
 var result={"scope":"Actual independent combined two 4m Ridgemere wall bays + 4 Kingsgate bands + 2 Aldwych R1.1 shutters. No new baseline assets, changes to original mesh, gameplay pathing, optical/render parity or performance assertion.","engine":Engine.get_version_info().string,"checks":tests,"failed":fail,"metrics":{"counts_source_tris_each_tier":source_counts,"actual_band_shutter_min_aabb_y_separation_mm":bound_min.min(),"mixed_lod_binder_setback_minmax_mm":minmax(seam_depths),"actual_accessory_window_or_gap_probe_count":accessory_rays,"original_pane_frame_change_mm_max":pane_deltas.max(),"actual_old_midgap_native_collider_front_z_m_range":minmax(original_front)}}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
 print("RIDGEMERE_MIXED ",tests.size()-fail.size(),"/",tests.size()," ",fail," ",result.metrics)
 quit(0 if fail.is_empty()else 6)
