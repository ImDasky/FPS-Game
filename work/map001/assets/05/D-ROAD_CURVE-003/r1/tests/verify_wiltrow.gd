extends SceneTree
var checks=0
var fails=[]
var host:Node3D
func ck(ok:bool,msg:String)->void:
 if ok:checks+=1
 else:fails.append(msg)
func slope(q:float)->float:
 return (30*q*q-60*q*q*q+30*q*q*q*q)/12.
func profile(t:float)->Array:
 var q=clampf(t/12.,0.,1.)
 var shift=10*pow(q,3.)-15*pow(q,4.)+6*pow(q,5.)
 var dx=slope(q);var theta=atan(dx)
 return [shift,cos(theta),sin(theta)]
func bend(x:float,t:float)->Vector2:
 var p=profile(t)
 return Vector2(4.+float(p[0])+(x-4.)*float(p[1]),-t+(x-4.)*float(p[2]))
func project(xz:Vector2)->Vector2:
 var t=-xz.y
 for i in range(9):
  var q=clampf(t/12.,0.,1.);var p=profile(t)
  var dx=slope(q);var d2=(60*q-180*q*q+120*q*q*q)/144.
  t-=((xz.x-4.-float(p[0]))*dx-(xz.y+t))/((xz.x-4.-float(p[0]))*d2-dx*dx-1.)
 var f=profile(t);return Vector2(4.+(xz.x-4.-float(f[0]))*float(f[1])+(xz.y+t)*float(f[2]),t)
func ray(p:Vector2)->Dictionary:
 return host.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x,.43,p.y),Vector3(p.x,-.21,p.y),1))
func measures()->void:
 host=load("res://wiltrow/PF_Map001_Wiltrow_Matched_Terminals.tscn").instantiate();root.add_child(host);await physics_frame;await physics_frame
 var body=host.get_node("Bend");var er=body.get_node("EntrySnap");var ex=body.get_node("ExitSnap");ck(er.position.distance_to(Vector3(4,0,0))<.000001 and ex.position.distance_to(Vector3(5,0,-12))<.000001 and er.basis==Basis.IDENTITY and ex.basis==Basis.IDENTITY,"exact real parallel native terminal markers")
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://wiltrow/geometry-register.json"))
 var totals={};var realmaps={}
 for T in ["Near","Far"]:
  var a=body.get_node(T).find_children("*","MeshInstance3D",true,false);ck(a.size()==5,"five actual formed roadway/stone/sidewalk roles "+T)
  var triangle_count=0
  for m:MeshInstance3D in a:
   ck(m.mesh.get_surface_count()>=1,"native mesh material faces exist")
   ck(m.visibility_range_end==(20. if T=="Near"else 0.) and m.visibility_range_begin==(20. if T=="Far"else 0.),T+" exclusive LOD")
   var expected=0;for rr in source.tiers[T][String(m.name)].surfaces:expected+=int(rr.actual_three_bays_triangles)
   var count=0
   for j in range(m.mesh.get_surface_count()):
    var native=m.mesh.surface_get_arrays(j);var v=native[Mesh.ARRAY_VERTEX];var n=native[Mesh.ARRAY_NORMAL];var uv=native[Mesh.ARRAY_TEX_UV];var uv2=native[Mesh.ARRAY_TEX_UV2];count+=int(native[Mesh.ARRAY_INDEX].size()/3)
    ck(v.size()==n.size() and v.size()==uv.size() and v.size()==uv2.size() and 4*v.size()==native[Mesh.ARRAY_TANGENT].size(),T+" genuine UV, lightmap, normal and tangent")
    var mat=m.get_surface_override_material(j)as StandardMaterial3D
    ck(mat!=null,T+" original source Godot material")
    if mat==null:continue
    for im in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
     ck(im!=null and im.get_width()>=1024 and im.get_height()>=1024,T+" real original photographic material")
     if im:realmaps[im.resource_path]=true
   ck(count==expected,T+" actual emitted triangle count "+String(m.name))
   triangle_count+=count
  totals[T]=triangle_count
 ck(realmaps.size()==12,"exact twelve original registered stock images")
 var profiles=0;var worst=0.;var outside=0
 for i in range(49):
  var t=.015+(11.97)*i/48.
  for x in [.03,.35,1.,2.,3.,4.,5.,6.,7.,7.65,7.97,-.05,-.13,-.25,-.5,-1.,-1.8,-1.98,8.05,8.13,8.25,8.5,9.,9.8,9.98]:
   var y=0. if x>=0. and x<=8. else .1;var q=ray(bend(x,t));profiles+=1
   if q.is_empty():ck(false,"native missing actual profile "+str([x,t]));continue
   var error=absf(q.position.y-y);worst=maxf(error,worst);ck(error<.0002 and q.normal.y>.9,"continuous original datum and both walk surfaces")
  for x in [-2.03,10.03]:
   var missed=ray(bend(x,t)).is_empty();ck(missed,"no fake collision outside actual swept road footprint");outside+=int(missed)
 var joints=0
 for t in [0.,4.,8.,12.]:
  for x in [.02,.13,.44,1.,2.,3.,4.,5.,6.,7.,7.87,7.98,-.04,-.055,-.14,-.21,-.6,-1.1,-1.8,-1.98,8.04,8.055,8.14,8.21,8.6,9.1,9.8,9.98]:
   var q0=ray(bend(x,t-.0005));var q1=ray(bend(x,t+.0005));var ismatch=not q0.is_empty() and not q1.is_empty() and absf(q0.position.y-q1.position.y)<.0002;ck(ismatch,"actual internal or original external mate seam");joints+=int(ismatch)
 var rejection=0
 for t in [10.5,11.,11.5]:
  var actual=ray(Vector2(10.45,-t));var falseleft=ray(Vector2(-1.45,-t));var switched=not actual.is_empty() and falseleft.is_empty();ck(switched,"plain old straight-stock collision false control rejected");rejection+=int(switched)
 var walks=[];var total_ticks=0;var grounded_ticks=0
 for x in [4.,-1.1,9.1]:
  for sign in [1.,-1.]:
   var start=-2. if sign>0 else 14.;var xy=bend(x,start);var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;host.add_child(player);player.position=Vector3(xy.x,.16,xy.y);await physics_frame
   for j in range(25):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var from=project(Vector2(player.position.x,player.position.z));var ground=0;var wall=0;var max_lateral=0.;var miny=10.;var maxy=-10.;var ticks=247
   for j in range(ticks):
    var p=Vector2(player.position.x,player.position.z);var local=project(p);var target=bend(x,local.y+sign*.28);var dir=(target-p).normalized()
    player.step_motion(1./60.,Vector2(dir.x,-dir.y));await physics_frame
    ground+=int(player.is_on_floor());wall+=int(player.is_on_wall());max_lateral=maxf(max_lateral,absf(project(Vector2(player.position.x,player.position.z)).x-x));miny=minf(miny,player.position.y);maxy=maxf(maxy,player.position.y)
   var distance=absf(project(Vector2(player.position.x,player.position.z)).y-from.y)
   ck(ground==ticks and wall==0 and distance>15.5 and max_lateral<.12,"real original controller crosses full pair of S curves and both stock connections "+str([x,sign]))
   walks.append({"local_lane_x":x,"direction":sign,"actual_advance_m":distance,"ticks":ticks,"grounded":ground,"walls":wall,"max_lateral_tracking_error_m":max_lateral,"min_player_sole_m":miny,"max_player_sole_m":maxy});total_ticks+=ticks;grounded_ticks+=ground;player.free();await physics_frame
 var out={"engine":Engine.get_version_info().string,"status":"PASS" if fails.is_empty()else "FAIL","passed":checks,"failures":fails,"actual_native_triangle_counts":totals,"actual_unique_original_PBR_maps":realmaps.size(),"actual_ground_profile_stations":profiles,"max_physics_grade_error_m":worst,"actual_internal_and_stock_external_seam_pairs":joints,"actual_outside_collision_misses":outside,"plain_wrong_straight_rejected":rejection,"actual_original_controller_walks":walks,"physical_controller_ticks":total_ticks,"actual_grounded_ticks":grounded_ticks,"scope":"Real native Godot geometry/physics only; no native graphical GPU, networking, other map, hardware timings, or overall art approval."}
 var f=FileAccess.open("res://wiltrow-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close();print("WILTROW",checks," failures ",fails.slice(0,6));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("measures")
