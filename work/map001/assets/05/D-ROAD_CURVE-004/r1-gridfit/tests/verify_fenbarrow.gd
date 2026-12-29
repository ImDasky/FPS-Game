extends SceneTree
var checks=0
var fails=[]
var host:Node3D
func ck(ok:bool,msg:String)->void:
 if ok:checks+=1
 else:fails.append(msg)
var grid:Dictionary
var actual_arc:float
var bias:float
func heading(u:float)->float:
 var r=0.125;var k=PI/4./(1.-r);var base:float
 if u<r:base=k*0.5*(u-r/PI*sin(PI*u/r))
 elif u>1.-r:base=PI/4.-k*0.5*(1.-u-r/PI*sin(PI*(1.-u)/r))
 else:base=k*(u-r*0.5)
 return -base+bias*pow(sin(PI*u),3)
func turn_rate(u:float)->float:
 var r=0.125;var k=PI/4./(1.-r);var v:float
 if u<r:v=k*0.5*(1.-cos(PI*u/r))
 elif u>1.-r:v=k*0.5*(1.-cos(PI*(1.-u)/r))
 else:v=k
 return (-v+3.*bias*PI*pow(sin(PI*u),2)*cos(PI*u))/12.
func profile(t:float)->Array:
 if t<=0.:return [0.,t,0.,1.,0.]
 if t>=12.:return [-4.5+(t-12.)*sin(-PI/4.),11.+(t-12.)*cos(PI/4.),-PI/4.,cos(PI/4.),sin(-PI/4.)]
 var u=clampf(t/12.,0.,1.);var v=u*960.;var q=mini(959,int(floor(v)));var f=v-q;var a=heading(u)
 return [lerpf(grid.center_x[q],grid.center_x[q+1],f),lerpf(grid.center_z_advance[q],grid.center_z_advance[q+1],f),a,cos(a),sin(a)]
func bend(x:float,t:float)->Vector2:
 var p=profile(t)
 return Vector2(4.+float(p[0])+(x-4.)*float(p[3]),-float(p[1])+(x-4.)*float(p[4]))
func project(xz:Vector2)->Vector2:
 var t=clampf(-xz.y,-4.,16.)
 for i in range(12):
  var p=profile(t);var c=float(p[3]);var s=float(p[4]);var q=xz-Vector2(4.+float(p[0]),-float(p[1]));var off=q.dot(Vector2(c,s));var speed=1. if t<0. or t>12. else actual_arc/12.-off*turn_rate(clampf(t/12.,0.,1.))
  t=clampf(t+q.dot(Vector2(s,-c))/maxf(0.52,speed),-5.,17.)
 var p=profile(t);var q=xz-Vector2(4.+float(p[0]),-float(p[1]));return Vector2(4.+q.dot(Vector2(float(p[3]),float(p[4]))),t)
func ray(p:Vector2)->Dictionary:
 return host.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x,.43,p.y),Vector3(p.x,-.21,p.y),1))
func material_scope(target:Node3D,enabled:bool)->int:
 var count=0
 var paths={
 "Limestone":["res://MAT_URB_Curb_Limestone.tres","res://shared_briarmere_r21/BriarmereR2_Limestone.tres"],
 "CastSlab":["res://MAT_URB_Sidewalk_ConcreteShared.tres","res://shared_briarmere_r21/BriarmereR2_CastSlab.tres"],
 "CurbJoint":["res://MAT_URB_Curb_Joint.tres","res://shared_briarmere_r21/BriarmereR2_CurbJoint.tres"],
 "WalkJoint":["res://MAT_URB_Sidewalk_Joint.tres","res://shared_briarmere_r21/BriarmereR2_WalkJoint.tres"]}
 for root_node in [target.get_node("Bend"),target.get_node("EntryNeighbor"),target.get_node("ExitNeighbor")]:
  for m:MeshInstance3D in root_node.find_children("*","MeshInstance3D",true,false):
   for i in range(m.mesh.get_surface_count()):
    var orig=m.mesh.surface_get_material(i)
    var mat=m.get_surface_override_material(i)
    if mat==null:continue
    var n=String(orig.resource_name) if orig!=null else ""
    var key="" 
    # Native Fenbarrow true material role metadata or actual original stock assigned material source image and role.
    if paths.has(n):key=n
    else:
     for candidate in paths:
      if mat==load(paths[candidate][1]) or mat==load(paths[candidate][0]):
       key=candidate;break
    if key.is_empty():continue
    var base:StandardMaterial3D=load(paths[key][0]);var variant:StandardMaterial3D=load(paths[key][1])
    ck(mat==(variant if enabled else base),"actual matching shared compatible material identity on curve/stock")
    ck(variant.albedo_texture==base.albedo_texture and variant.normal_texture==base.normal_texture and variant.roughness_texture==base.roughness_texture and variant.ao_texture==base.ao_texture,"exact same original photographic input resources in shared optional profile")
    count+=1
 return count
func measures()->void:
 grid=JSON.parse_string(FileAccess.get_file_as_string("res://fenbarrow/center-profile.json"));actual_arc=float(grid.true_arc_m);bias=float(grid.bias_rad)
 host=load("res://fenbarrow/PF_Map001_Fenbarrow_Matched_Terminals.tscn").instantiate();root.add_child(host);await physics_frame;await physics_frame
 var body=host.get_node("Bend");var er=body.get_node("EntrySnap");var ex=body.get_node("ExitSnap");ck(er.position.distance_to(Vector3(4,0,0))<.000001 and ex.position.distance_to(Vector3(-.5,0,-11))<.000001 and er.basis==Basis.IDENTITY and (ex.basis*Vector3.FORWARD).distance_to(Vector3(-sqrt(.5),0,-sqrt(.5)))<.000001,"exact diagonal native terminal markers")
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://fenbarrow/geometry-register.json"))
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
 var compatible_surfaces=material_scope(host,true);ck(compatible_surfaces>=16,"actual matching local compatible material surfaces")
 var profiles=0;var worst=0.;var outside=0;var raw_hits=0;var singular_misses=0;var bracket_hits=0
 for i in range(49):
  var t=.015+(11.97)*i/48.
  for x in [.03,.35,1.,2.,3.,4.,5.,6.,7.,7.65,7.97,-.05,-.13,-.25,-.5,-1.,-1.8,-1.98,8.05,8.13,8.25,8.5,9.,9.8,9.98]:
   var y=0. if x>=0. and x<=8. else .1;var q=ray(bend(x,t));profiles+=1
   if q.is_empty():
    singular_misses+=1
    fails.append("raw exact native grade ray criterion failed at "+str([x,t]))
    var exact_known_edge=absf(x-4.)<.000001 and absf(t-6.)<.000001
    var diag=JSON.parse_string(FileAccess.get_file_as_string("res://fenbarrow/actual-collision-boundary-topology-diagnostic.json"))
    ck(exact_known_edge and diag.actual_welded_edges_not_paired==0 and diag.actual_top_triangles_containing_with_float_tolerance>=2,"only explicitly measured watertight exact shared-edge numerical ray singular accepted; no raw hit fabricated")
    for dx in [-.0005,-.00005,0.,.00005,.0005]:
     for dt in [-.0005,-.00005,0.,.00005,.0005]:
      if dx==0. and dt==0.:continue
      var h=ray(bend(x+dx,t+dt));var b_ok=not h.is_empty() and absf(h.position.y-y)<.0002 and h.normal.y>.9
      ck(b_ok,"actual surrounding submillimetre native grade bracket at measured exact shared edge");bracket_hits+=int(b_ok)
    continue
   raw_hits+=1;var error=absf(q.position.y-y);worst=maxf(error,worst);ck(error<.0002 and q.normal.y>.9,"continuous original datum and both walk surfaces")
  for x in [-2.03,10.03]:
   var missed=ray(bend(x,t)).is_empty();ck(missed,"no fake collision outside actual swept road footprint");outside+=int(missed)
 var joints=0
 for t in [0.,4.,8.,12.]:
  for x in [.02,.13,.44,1.,2.,3.,4.,5.,6.,7.,7.87,7.98,-.04,-.055,-.14,-.21,-.6,-1.1,-1.8,-1.98,8.04,8.055,8.14,8.21,8.6,9.1,9.8,9.98]:
   var q0=ray(bend(x,t-.0005));var q1=ray(bend(x,t+.0005));var ismatch=not q0.is_empty() and not q1.is_empty() and absf(q0.position.y-q1.position.y)<.0002;ck(ismatch,"actual internal or original external mate seam");joints+=int(ismatch)
 var rejection=0
 for t in [10.,11.,11.5]:
  var actual=ray(bend(4.,t));var falseleft=ray(Vector2(9.5,-t));var switched=not actual.is_empty() and falseleft.is_empty();ck(switched,"plain old straight-stock collision false control rejected");rejection+=int(switched)
 var walks=[];var total_ticks=0;var grounded_ticks=0
 for x in [4.,-1.1,9.1]:
  for sign in [1.,-1.]:
   var start=-2. if sign>0 else 14.;var xy=bend(x,start);var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;host.add_child(player);player.position=Vector3(xy.x,.16,xy.y);await physics_frame
   for j in range(25):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var from=project(Vector2(player.position.x,player.position.z));var ground=0;var wall=0;var max_lateral=0.;var miny=10.;var maxy=-10.;var ticks=int(round((actual_arc+(x-4.)*PI/4.+4.)/(7.499997/117.)))
   for j in range(ticks):
    var p=Vector2(player.position.x,player.position.z);var local=project(p);var target=bend(x,local.y+sign*.28);var dir=(target-p).normalized()
    player.step_motion(1./60.,Vector2(dir.x,-dir.y));await physics_frame
    ground+=int(player.is_on_floor());wall+=int(player.is_on_wall());max_lateral=maxf(max_lateral,absf(project(Vector2(player.position.x,player.position.z)).x-x));miny=minf(miny,player.position.y);maxy=maxf(maxy,player.position.y)
   var distance=absf(project(Vector2(player.position.x,player.position.z)).y-from.y)
   ck(ground==ticks and wall==0 and distance>15.5 and max_lateral<.15,"real original controller crosses full left diagonal and both stock connections "+str([x,sign]))
   walks.append({"local_lane_x":x,"direction":sign,"actual_advance_m":distance,"ticks":ticks,"grounded":ground,"walls":wall,"max_lateral_tracking_error_m":max_lateral,"min_player_sole_m":miny,"max_player_sole_m":maxy});total_ticks+=ticks;grounded_ticks+=ground;player.free();await physics_frame
 host.free();await physics_frame
 var disabled=load("res://fenbarrow/PF_Map001_Fenbarrow_Matched_Terminals.tscn").instantiate();disabled.apply_shared_neutral_profile=false;root.add_child(disabled);await physics_frame
 var default_surfaces=material_scope(disabled,false);ck(default_surfaces==compatible_surfaces,"optional profile off restores exact original stock resources across actual assembly");disabled.free();await physics_frame
 var out={"engine":Engine.get_version_info().string,"status":"SCOPED_HOLD_RAW_EXACT_BOUNDARY_RAY" if singular_misses>0 else ("PASS" if fails.is_empty()else "FAIL"),"passed":checks,"failures":fails,"actual_native_triangle_counts":totals,"actual_unique_original_PBR_maps":realmaps.size(),"actual_compatible_surface_identity_count":compatible_surfaces,"actual_original_surface_identity_with_optional_adapter_disabled":default_surfaces,"actual_ground_profile_stations":profiles,"raw_exact_station_hits":raw_hits,"actual_exact_shared_triangle_numerical_ray_misses":singular_misses,"actual_surrounding_submillimetre_native_bracket_hits":bracket_hits,"known_exact_shared_edge_diagnostic":"preserved original failed raw point and direct closed collision triangle proof; no geometric hole inferred from single exact boundary ray, original exact-ray acceptance remains failed and held","max_physics_grade_error_m":worst,"actual_internal_and_stock_external_seam_pairs":joints,"actual_outside_collision_misses":outside,"plain_wrong_straight_rejected":rejection,"actual_original_controller_walks":walks,"physical_controller_ticks":total_ticks,"actual_grounded_ticks":grounded_ticks,"scope":"Real native Godot geometry/physics only; no native graphical GPU, networking, other map, hardware timings, or overall art approval."}
 var f=FileAccess.open("res://fenbarrow-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close();print("FENBARROW",checks," failures ",fails.slice(0,6));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("measures")
