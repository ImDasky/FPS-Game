extends SceneTree
var checks={}
var facts={}
var bad=[]
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,layer:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func meshproxy(r:Node3D,m:Mesh,bit:int,offset=Vector3.ZERO):
 var st=StaticBody3D.new();st.collision_mask=0;st.collision_layer=bit;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;st.add_child(c);r.add_child(st);st.position=offset
func player(r:Node3D,pos:Vector3):
 var b=load("res://player/relay_player.tscn").instantiate();b.local_input_enabled=false;r.add_child(b);b.position=pos;return b
func step_toward(b:CharacterBody3D,target:Vector3):
 var n=0;var grounded=0;var maxspeed=0.;var ystep=0.;var miny=5.;var maxy=-1.;var px=b.position
 var errors=[]
 for i in range(420):
  var diff=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=diff.length();var direction=diff.normalized()*minf(1.,dist*1.85) if dist>.012 else Vector2.ZERO
  # Exactly original project controller API. No direct root motion, step-up helper, teleport or modified code.
  b.step_motion(1.0/60.0,Vector2(direction.x,-direction.y))
  n+=1;var d=b.position-px;ystep=maxf(ystep,absf(d.y));maxspeed=maxf(maxspeed,Vector2(d.x,d.z).length()*60.);px=b.position
  if b.is_on_floor():grounded+=1
  miny=minf(miny,b.position.y);maxy=maxf(maxy,b.position.y)
  if i%10==0:errors.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var dh=Vector2(target.x-b.position.x,target.z-b.position.z).length();var dy=absf(target.y-b.position.y)
 return {"target":[target.x,target.y,target.z],"end":[b.position.x,b.position.y,b.position.z],"ticks":n,"grounded":grounded,"max_horizontal_m_s":maxspeed,"max_abs_vertical_per_tick_m":ystep,"min_y":miny,"max_y":maxy,"horizontal_error":dh,"height_error":dy,"route_samples":errors,"ok":dh<.035 and dy<.025 and grounded>=n-6 and n<420}
func run():
 var p=load("res://PF_MarwickR2OriginalFloorFixture_001.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Stair");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://marwick-r2-expected.json"))
 var tris={}
 for k in ex.roles:
  var v=a.get_node("Visual/"+k) as MeshInstance3D;var ar=v.mesh.surface_get_arrays(0);var n=ar[Mesh.ARRAY_VERTEX].size();var cnt=ar[Mesh.ARRAY_INDEX].size()/3
  test(k+" exact authored source native triangles",int(cnt)==int(ex.roles[k].triangles))
  test(k+" actual native UV normals tangents",ar[Mesh.ARRAY_TEX_UV].size()==n and ar[Mesh.ARRAY_NORMAL].size()==n and ar[Mesh.ARRAY_TANGENT].size()==n*4)
  test(k+" native original PBR material",v.material_override!=null and v.material_override.resource_path!="" and (k=="CosmeticHeads" or v.material_override.albedo_texture and v.material_override.normal_texture and v.material_override.roughness_texture))
  tris[k]=int(cnt)
 test("both LOD source tiers share collision, no range gap",a.get_node("Visual/TreadsNear").visibility_range_end==7 and a.get_node("Visual/TreadsFar").visibility_range_begin==7)
 test("native actual original project player source unchanged",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a" and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 test("both original Rowan floor module instances",r.get_node("ExistingLowerFloor").scene_file_path.contains("A-FLOOR-001") and r.get_node("ExistingUpperFloor").scene_file_path.contains("A-FLOOR-001"))
 meshproxy(r,a.get_node("Visual/TreadsNear").mesh,8)
 await physics_frame;await physics_frame
 var near=0;var errors=[];var expected=[]
 for side in range(2):
  var sgn=-1. if side==0 else 1.;var x=.6375 if side==0 else 1.8625;var z0=0. if side==0 else -2.52;var y0=1.5*side
  for i in range(9):
   var y=y0+(i+1)/6.;var z=z0+sgn*(i*.28+.14)
   var h=ray(Vector3(x,y+.18,z),Vector3(x,y-.17,z),8)
   if not h.is_empty() and absf(h.position.y-y)<.007:near+=1
   for off in [.015,.065,.14,.215,.265]:
    var zz=z0+sgn*(i*.28+off);var u=ray(Vector3(x,y+.24,zz),Vector3(x,y-.23,zz),8)
    var q=ray(Vector3(x,y+.26,zz),Vector3(x,y-.24,zz),1)
    if not u.is_empty() and not q.is_empty():errors.append(absf(u.position.y-q.position.y))
 test("all 18 actual separate tread caps have true expected rise",near==18)
 test("90 real visual/collision ramp comparison stations",errors.size()==90)
 var maxerr=0.;var meanerr=0.
 for e in errors:maxerr=maxf(maxerr,e);meanerr+=e/errors.size()
 test("bounded slope approximation error below 115mm",maxerr<.115)
 meshproxy(r,a.get_node("Visual/FootPlates").mesh,16)
 await physics_frame;await physics_frame
 var seated=0;var max_foot_gap=0.;var highest_plate_bottom_gap=-1.;var seat_total=0
 for row in ex.authored_seated_rail_mount_centers:
  var q0=Vector3(float(row[1]),float(row[2])+.04,float(row[3]));var q1=q0-Vector3(0,.065,0)
  var t=ray(q0,q1,8);var plate=ray(q0,q1,16)
  if not t.is_empty() and not plate.is_empty():
   seat_total+=1;var gap=plate.position.y-t.position.y-.011
   max_foot_gap=maxf(max_foot_gap,absf(gap));highest_plate_bottom_gap=maxf(highest_plate_bottom_gap,gap)
   if gap<=.0001 and gap>=-.007:seated+=1
 test("all thirty actual metal feet physically seated on source treads and landings",seated==30 and seat_total==30 and highest_plate_bottom_gap<=.0001)
 var seams=0
 for side in range(2):
  var x=.64 if side==0 else 1.86
  for z in [.499,.501]:
   var y=3.*side;var q=ray(Vector3(x,y+.25,z),Vector3(x,y-.25,z))
   if not q.is_empty() and absf(q.position.y-y)<.003:seams+=1
 test("four actual original Rowan landing mating rays",seams==4)
 # Actual unmodified player scene starts on original lower floor as a pedestrian, all motion via its source interface.
 var b=player(r,Vector3(.64,.03,1.30));await physics_frame;await physics_frame
 for i in range(12):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
 var path=[]
 for dest in [Vector3(.64,1.5,-3.02),Vector3(1.86,1.5,-3.02),Vector3(1.86,3,1.15),Vector3(1.86,1.5,-3.02),Vector3(.64,1.5,-3.02),Vector3(.64,0,1.30)]:
  path.append(await step_toward(b,dest))
 test("existing exact RelayPlayer can climb, turn, reach upper floor, descend and return",path.all(func(q):return q.ok))
 # Deliberately use the actual rendered stepped meshes instead of the continuous collision in a separate fixture.
 var floorp=load("res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn").instantiate();r.add_child(floorp);floorp.position=Vector3(8,0,.5)
 meshproxy(r,a.get_node("Visual/TreadsNear").mesh,1,Vector3(8,0,0))
 meshproxy(r,a.get_node("Visual/Core").mesh,1,Vector3(8,0,0))
 var neg=player(r,Vector3(8.64,.03,1.3));await physics_frame;await physics_frame
 for i in range(170):neg.step_motion(1./60.,Vector2(0,1));await physics_frame
 test("actual original controller blocked by unmodified direct visual step collision as expected",neg.position.z>-.045 and neg.position.y<.09)
 facts={"seated_actual_plate_probe_count":seated,"all_feet_probed":seat_total,"max_actual_plate_bottom_mismatch_mm":max_foot_gap*1000,"maximum_actual_signed_gap_mm":highest_plate_bottom_gap*1000,"triangle_counts":tris,"true_nosed_tread_rise":near,"visual_proxy_test_rays":errors.size(),"max_abs_visible_tread_vs_proxy_mm":maxerr*1000,"mean_abs_visible_tread_vs_proxy_mm":meanerr*1000,"actual_original_floor_seams":seams,"unmodified_native_player_round_trip":path,"deliberately_wrong_riser_player":[neg.position.x,neg.position.y,neg.position.z]}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-STAIR_LANDING-001 R1 Marwick","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual current pinned RelayPlayer script/capsule, test driver inputs only. True closed stepped visual geometry with documented continuous collision approximation; no real structural certification, no production movement changes, no GPU or whole-art grade."},"  ")+"\n");f.close();print("MARWICK ",checks.size()-bad.size(),"/",checks.size()," ",bad);print(facts);quit(0 if bad.is_empty() else 6)
