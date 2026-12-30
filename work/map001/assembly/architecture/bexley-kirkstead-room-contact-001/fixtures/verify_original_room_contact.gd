extends SceneTree
# Existing original room fixture validation. Exact wall/roof/floor geometry and nominal static collision; no actual structural engineering.
var checks:Dictionary={}
var fail:Array=[]
var intentional_fail:Array=[]
func ck(n:String,v:bool):
 checks[n]=v
 if not v:fail.append(n)
func expected_defect(label:String,v:bool):
 ck(label,v)
 if not v:intentional_fail.append(label)
func _initialize():run.call_deferred()
func proxy(r:Node3D,n:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0
 var s=CollisionShape3D.new();var sh=n.mesh.create_trimesh_shape();sh.backface_collision=true;s.shape=sh
 b.add_child(s);r.add_child(b);b.global_transform=n.global_transform
func ray(a:Vector3,b:Vector3,bit:int):
 var p=PhysicsRayQueryParameters3D.create(a,b,bit);p.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(p)
func vertical(x:float,z:float,y0:float,y1:float,l:int):return ray(Vector3(x,y0,z),Vector3(x,y1,z),l)
func mm(a:float,b:float):return (a-b)*1000.
func yr(a:Dictionary):return a.position.y if not a.is_empty() else null
func range0(a:Array):return [a.min(),a.max()] if a.size()>0 else []
func run():
 var r=load("res://PF_BexleyOriginalRoomAndRoofStudy.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var expected_pos=[Vector3(0,-3.16,0),Vector3(2,-3.16,0),Vector3(-.15,-3.16,4),Vector3(-.15,-3.16,2),Vector3(4,-3.16,4),Vector3(2,-3.16,4)]
 var actual_walls=[]
 var visual_bounds=[]
 for i in range(6):
  var w=r.get_node("OriginalRoomPartition%d"%i)
  actual_walls.append(w)
  ck("unchanged original wall exact source and placement %d"%i,w.scene_file_path.contains("Briarwell") and w.position.distance_to(expected_pos[i])<.000001)
  var n=w.get_node("Visual/Core")as MeshInstance3D
  visual_bounds.append(n.global_transform*n.get_aabb())
  proxy(r,n,2<<i)
  # Relabel unchanged native bodies only in diagnostic world so actual collision queries isolate original roles.
  w.get_node("Collision").collision_layer=4096<<i
  w.get_node("Collision").collision_mask=0
 var floors=[]
 for x in range(2):
  for z in range(2):
   var f=r.get_node("OriginalParquet%d_%d"%[x,z]);floors.append(f)
   ck("original floor exact source and actual grid %d%d"%[x,z],f.scene_file_path.contains("Rowan")and f.position.distance_to(Vector3(2*x,-3.16,2*z))<.000001)
   for s in ["NearParquet","FarParquet","ExistingConcreteSubfloor","ReceivingBond"]:
    var bit=128 if s=="NearParquet"else 256 if s=="FarParquet"else 512
    proxy(r,f.get_node(s),bit)
   f.get_node("FloorContact").collision_layer=262144
 var bx=r.get_node("Bexley");var ks=[r.get_node("EastKirkstead"),r.get_node("NorthKirkstead")]
 ck("unchanged roof positions and original inventory",bx.position==Vector3.ZERO and ks[0].position==Vector3(4,0,0)and ks[1].position==Vector3(0,0,4)and bx.scene_file_path.contains("Bexley")and ks[0].scene_file_path.contains("Kirkstead")and ks[1].scene_file_path==ks[0].scene_file_path)
 proxy(r,bx.get_node("Common/Deck"),1024);bx.get_node("StaticBexley").collision_layer=524288
 for k in ks:
  proxy(r,k.get_node("Common/Base"),2048);k.get_node("StructuralStatic").collision_layer=1048576
 proxy(r,bx.get_node("Common/Glass"),2097152)
 await physics_frame;await physics_frame
 var top_err=[];var floor_gap=[];var finish_gap=[[],[]];var wall_col_gap=[];var floor_col_gap=[];var raw=[];var no_roof=[0,0,0,0,0,0];var no_floor=[0,0,0,0,0,0];var roof_supported=[0,0,0,0,0,0];var floor_supported=[0,0,0,0,0,0]
 for i in range(6):
  var w=actual_walls[i]
  for xloc in [.15,.39,.65,.89,1.12,1.37,1.61,1.85]:
   for zloc in [.025,.075,.105]:
    var q=w.to_global(Vector3(xloc,3.,zloc));var x=q.x;var z=q.z
    var t=vertical(x,z,-.07,-.4,2<<i)
    var rt=vertical(x,z,-.4,.04,1024)
    var wt=vertical(x,z,-.07,-.4,4096<<i)
    var rc=vertical(x,z,-.4,.04,524288)
    var wb=vertical(x,z,-3.35,-3.05,2<<i)
    var wc=vertical(x,z,-3.35,-3.05,4096<<i)
    var fc=vertical(x,z,-3.05,-3.45,262144)
    var fs=[vertical(x,z,-3.05,-3.45,128),vertical(x,z,-3.05,-3.45,256)]
    var fb=vertical(x,z,-3.05,-3.45,512)
    ck("real wall core source exact top/base at %d %.2f %.3f"%[i,xloc,zloc],not t.is_empty()and not wb.is_empty()and absf(t.position.y+.16)<.0001 and absf(wb.position.y+3.16)<.0001)
    var tr=not t.is_empty()and not rt.is_empty()and absf(t.position.y-rt.position.y)<.0005
    var tc=not wt.is_empty()and not rc.is_empty()and absf(wt.position.y-rc.position.y)<.0005
    var fl=not wc.is_empty()and not fc.is_empty()and absf(wc.position.y-fc.position.y)<.0005
    # These are explicit acceptance failures, not expected-as-pass tests.
    expected_defect("wall top physically supported by original Bexley slab %d %.2f %.3f"%[i,xloc,zloc],tr)
    expected_defect("wall top nominal installed collision meets roof %d %.2f %.3f"%[i,xloc,zloc],tc)
    expected_defect("wall foot nominal collision supported by existing floor %d %.2f %.3f"%[i,xloc,zloc],fl)
    if tr:roof_supported[i]+=1;top_err.append(absf(mm(rt.position.y,t.position.y)))
    if tc:wall_col_gap.append(absf(mm(rc.position.y,wt.position.y)))
    if fl:floor_supported[i]+=1;floor_col_gap.append(absf(mm(wc.position.y,fc.position.y)))
    if rt.is_empty():no_roof[i]+=1
    if fc.is_empty():no_floor[i]+=1
    if not fb.is_empty()and not wb.is_empty():floor_gap.append(mm(wb.position.y,fb.position.y))
    for f in range(2):
     if not fs[f].is_empty()and not wb.is_empty():finish_gap[f].append(mm(wb.position.y,fs[f].position.y))
    raw.append({"partition":i,"local_sample_m":[xloc,zloc],"world_xz":[x,z],"actual_wall_top":yr(t),"actual_slab_underside":yr(rt),"native_wall_top":yr(wt),"native_roof_underside":yr(rc),"actual_wall_bottom":yr(wb),"native_floor_top":yr(fc),"floor_near_finish":yr(fs[0]),"floor_far_finish":yr(fs[1]),"floor_bond_or_substrate_top":yr(fb)})
 var roof_join=[]
 for p in [.13,.38,.74,1.19,1.63,2.09,2.54,2.99,3.45,3.87]:
  for mode in [0,1]:
   var a=Vector2(3.997,p)if mode==0 else Vector2(p,3.997)
   var b=Vector2(4.003,p)if mode==0 else Vector2(p,4.003)
   var rb=vertical(a.x,a.y,-.3,.04,1024);var rk=vertical(b.x,b.y,-.3,.04,2048)
   var cb=vertical(a.x,a.y,-.3,.04,524288);var cc=vertical(b.x,b.y,-.3,.04,1048576)
   var ok=not rb.is_empty()and not rk.is_empty()and not cb.is_empty()and not cc.is_empty()
   if ok:
    roof_join.append(absf(mm(rb.position.y,rk.position.y)))
    ok=absf(rb.position.y-rk.position.y)<.0005 and absf(cb.position.y-cc.position.y)<.0005
   ck("actual adjacent roof deck underside matched source and installed collider %d %.2f"%[mode,p],ok)
 for x in [1.47,1.77,2.26,2.51]:
  for z in [1.21,1.74,2.34,2.79]:
   var opening=vertical(x,z,-.5,.5,1024)
   var pane=vertical(x,z,-.5,.5,2097152)
   ck("original physical roof opening remains void except original glass %.2f %.2f"%[x,z],opening.is_empty()and not pane.is_empty())
 ck("original intentionally open diagonal outside 3-roof fixture remains clear",vertical(6,6,-.3,.04,1024|2048|524288|1048576).is_empty())
 # Geometry-only alternative diagnostic: shifting only west wall +150mm would move core under roof but creates double overlap at both butt corners.
 # Compute exact imported transformed source bounds, not invented wall extents. No source or existing fixture is changed.
 var hypothetical=[]
 var roof_bound=bx.get_node("Common/Deck").global_transform*bx.get_node("Common/Deck").get_aabb()
 var foot_area=[]
 for i in range(6):
  var a=visual_bounds[i]
  var ov=a.intersection(roof_bound)
  # y touches nominally; projected XZ overlap computed independently.
  var ix=maxf(0.,minf(a.end.x,roof_bound.end.x)-maxf(a.position.x,roof_bound.position.x))
  var iz=maxf(0.,minf(a.end.z,roof_bound.end.z)-maxf(a.position.z,roof_bound.position.z))
  foot_area.append(ix*iz)
  if i in [2,3]:
   a.position.x+=.15
   ix=maxf(0.,minf(a.end.x,roof_bound.end.x)-maxf(a.position.x,roof_bound.position.x))
   iz=maxf(0.,minf(a.end.z,roof_bound.end.z)-maxf(a.position.z,roof_bound.position.z))
   var conflicts=[]
   for j in [0,1,4,5]:
    var b=visual_bounds[j]
    var v=a.intersection(b)
    if v.has_volume():conflicts.append({"other_wall":j,"overlap_m3":v.get_volume(),"intersection_size_m":v.size})
   hypothetical.append({"west_wall":i,"translated_x_m":.15,"underroof_xz_overlap_area_m2":ix*iz,"existing_corner_overlap_aabb":conflicts})
 var numerical={"source_wall_roof_contact_abs_mm_minmax":range0(top_err),"native_wall_roof_contact_abs_mm_minmax":range0(wall_col_gap),"native_wall_floor_contact_abs_mm_minmax":range0(floor_col_gap),"visual_bond_vs_wall_foot_signed_mm":range0(floor_gap),"near_floor_finish_vs_wall_foot_signed_mm":range0(finish_gap[0]),"far_floor_finish_vs_wall_foot_signed_mm":range0(finish_gap[1]),"actual_underroof_deck_seam_diff_mm":range0(roof_join),"actual_contact_samples_per_partition":24,"roof_supported_by_partition":roof_supported,"native_floor_supported_by_partition":floor_supported,"source_missing_roof_hits_by_partition":no_roof,"actual_missing_floor_collider_by_partition":no_floor,"original_projected_underroof_overlap_m2":foot_area,"hypothetical_west_translation":hypothetical}
 var result={"scope":"Independent exact existing 6-wall Bexley original room context acceptance QA; not new baseline, no geometry or fixture mutation. Native static collision masks temporarily relabeled for diagnostic queries only. Hypothetical west shift is AABB-only and NOT a validated fix. No real-world construction, gameplay, GPU or performance assertions.","engine":Engine.get_version_info().string,"checks":checks,"failed":fail,"contact_acceptance_failures":intentional_fail,"metrics":numerical,"actual_ray_measurements":raw}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
 print("ROOF_WALL_SOURCE_QA ",checks.size()-fail.size(),"/",checks.size()," ","failures ",fail.size()," ","contact acceptance failures ",intentional_fail.size()," ",numerical)
 quit(0 if fail.is_empty()else 6)
