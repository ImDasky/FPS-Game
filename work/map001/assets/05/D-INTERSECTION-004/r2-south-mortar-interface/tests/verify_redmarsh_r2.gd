extends SceneTree
var checks=0
var fails=[]
var host:Node3D
func ck(ok:bool,msg:String)->void:
 if ok:checks+=1
 else:fails.append(msg)
func vv(a:Array)->Vector2:return Vector2(float(a[0]),float(a[1]))
func profile(pts:Array)->Array:
 var d=[0.]
 for j in range(1,pts.size()):d.append(d[-1]+vv(pts[j-1]).distance_to(vv(pts[j])))
 return d
func point_at(pts:Array,ds:Array,t:float)->Vector2:
 t=clampf(t,0.,ds[-1])
 for j in range(1,ds.size()):
  if t<=ds[j]:return vv(pts[j-1]).lerp(vv(pts[j]),(t-ds[j-1])/(ds[j]-ds[j-1]))
 return vv(pts[-1])
func project(pts:Array,ds:Array,p:Vector2)->Vector2:
 var best=1.e10;var s=0.
 for j in range(1,pts.size()):
  var x=vv(pts[j-1]);var y=vv(pts[j]);var e=y-x;var f=clampf((p-x).dot(e)/e.length_squared(),0.,1.);var d=p.distance_to(x+e*f)
  if d<best:best=d;s=lerpf(ds[j-1],ds[j],f)
 return Vector2(s,best)
func ray(p:Vector2)->Dictionary:
 return host.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x,.43,p.y),Vector3(p.x,-.21,p.y),1))
func material_scope(target:Node3D,enabled:bool)->int:
 var count=0
 var paths={
 "Limestone":["res://MAT_URB_Curb_Limestone.tres","res://shared_briarmere_r21/BriarmereR2_Limestone.tres"],
 "CastSlab":["res://MAT_URB_Sidewalk_ConcreteShared.tres","res://shared_briarmere_r21/BriarmereR2_CastSlab.tres"],
 "CurbJoint":["res://MAT_URB_Curb_Joint.tres","res://shared_briarmere_r21/BriarmereR2_CurbJoint.tres"],
 "WalkJoint":["res://MAT_URB_Sidewalk_Joint.tres","res://shared_briarmere_r21/BriarmereR2_WalkJoint.tres"]}
 for root_node in [target.get_node("Junction"),target.get_node("EntryNeighbor"),target.get_node("ExitNeighbor"),target.get_node("ObliqueNeighbor")]:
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
func v3(v:Array)->Vector3:return Vector3(float(v[0]),float(v[1]),float(v[2]))
func physical_contact(h:Node3D)->Array:
 var q=JSON.parse_string(FileAccess.get_file_as_string("res://redmarsh_r2/native-original-physical-contact-probes.json"));var out=[]
 for item in q:
  var d=h.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(v3(item.actual_query_from),v3(item.actual_query_to),1));var hit=not d.is_empty();out.append({"joint":item.joint,"y":item.actual_query_from[1],"actual_hit":hit,"position":[] if not hit else [d.position.x,d.position.y,d.position.z],"normal":[] if not hit else [d.normal.x,d.normal.y,d.normal.z]})
 return out
func measures()->void:
 host=load("res://redmarsh_r2/PF_Map001_RedmarshR2_Actual_Stock_Fixture.tscn").instantiate();root.add_child(host);await physics_frame;await physics_frame
 var body=host.get_node("Junction");var er=body.get_node("MainEntry");var ex=body.get_node("MainExit");var ob=body.get_node("ObliquePort")
 ck(er.position.distance_to(Vector3(4,0,0))<.000001 and ex.position.distance_to(Vector3(4,0,-16))<.000001 and ob.position.distance_to(Vector3(14,0,-9))<.000001 and (ob.basis*Vector3.FORWARD).distance_to(Vector3(sin(deg_to_rad(70.)),0,-cos(deg_to_rad(70.))))<.000001,"three exact native terminal markers")
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://redmarsh/Redmarsh-physical-register.json"))
 var totals={};var realmaps={}
 for T in ["Near","Far"]:
  var a=body.get_node(T).find_children("*","MeshInstance3D",true,false);ck(a.size()==5,"five actual formed roadway/stone/sidewalk roles "+T)
  var triangle_count=0
  for m:MeshInstance3D in a:
   ck(m.mesh.get_surface_count()>=1,"native mesh material faces exist")
   ck(m.visibility_range_end==(22. if T=="Near"else 0.) and m.visibility_range_begin==(22. if T=="Far"else 0.),T+" exclusive LOD")
   var expected=int(source.tiers[T].native.actual_native_triangles_by_role[String(m.name)])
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
 var compatible_surfaces=material_scope(host,true);ck(compatible_surfaces==97,"96 original exact matched surfaces plus physical mortar toe shared original shader")
 var overlay=body.get_node("SouthMortarToeRepair");var mm=overlay.find_children("*","MeshInstance3D",true,false);ck(mm.size()==1,"one actual shared low-complexity South mortar toe mesh in inherited exact R1")
 var toe=mm[0] as MeshInstance3D;var arr=toe.mesh.surface_get_arrays(0);var count=int(arr[Mesh.ARRAY_INDEX].size()/3);ck(count==84 and toe.mesh.get_surface_count()==1 and arr[Mesh.ARRAY_VERTEX].size()==arr[Mesh.ARRAY_NORMAL].size() and arr[Mesh.ARRAY_TEX_UV].size()==arr[Mesh.ARRAY_VERTEX].size() and arr[Mesh.ARRAY_TEX_UV2].size()==arr[Mesh.ARRAY_VERTEX].size(),"actual 84 imported physical joint triangles with normals and both UV tiers")
 ck(toe.visibility_range_begin==0. and toe.visibility_range_end==0. and overlay.find_children("*","CollisionShape3D",true,false).is_empty(),"one actual tiny shared shape active for either original LOD; no extra or replaced collision")
 ck(toe.get_surface_override_material(0)==load("res://shared_briarmere_r21/BriarmereR2_CurbJoint.tres"),"actual exact original optional mortar profile applied")
 var original_pin=JSON.parse_string(FileAccess.get_file_as_string("res://redmarsh_r2/RedmarshR2-mortar-interface-register.json"));ck(FileAccess.get_sha256("res://redmarsh/PF_URB_Redmarsh_ObliqueT.tscn")==original_pin.original_r1_unchanged_native_collision_sha256 and FileAccess.get_sha256("res://redmarsh/PF_Map001_Redmarsh_Actual_Stock_Fixture.tscn")==original_pin.original_r1_unchanged_native_receiver_sha256,"exact original native collision and receiver scene bodies remain unchanged")
 var r2_contact=physical_contact(host)
 var raw_hits=0;var raw_fail=[];var profiles=0;var worst=0.;var bracket_hits=0
 var paths=JSON.parse_string(FileAccess.get_file_as_string("res://redmarsh/actual-test-paths.json")).paths
 for key in paths:
  var p=paths[key].points;var ds=profile(p);var y=float(paths[key].grade)
  for i in range(121):
   var station=.012+(ds[-1]-.024)*i/120.;var pos=point_at(p,ds,station);var hit=ray(pos);profiles+=1
   if hit.is_empty() or absf(hit.position.y-y)>.0002 or hit.normal.y<.9:
    var failure={"path":key,"station_m":station,"x":pos.x,"z":pos.y,"actual_hit":false if hit.is_empty() else hit.position.y,"expected_y":y};raw_fail.append(failure);fails.append("raw native grade "+str(failure))
    for dx in [-.0005,.0005]:
     for dz in [-.0005,.0005]:
      var q=ray(pos+Vector2(dx,dz));var good=not q.is_empty() and absf(q.position.y-y)<.0002 and q.normal.y>.9;ck(good,"surrounding grade bracket");bracket_hits+=int(good)
   else:raw_hits+=1;worst=maxf(worst,absf(hit.position.y-y));ck(true,"actual grade")
 var broad=0
 for i in range(41):
  for x in [.15,.5,2.,4.,6.,7.85,-.35,-.8,-1.8]:
   var z=-.017-15.966*i/40.;var y=0. if x>0. else .1;var h=ray(Vector2(x,z));var good=not h.is_empty() and absf(h.position.y-y)<.0002 and h.normal.y>.9
   ck(good,"main continuous original grade "+str([x,z]));broad+=int(good)
 var joins=0;var theta=deg_to_rad(70.);var d=Vector2(sin(theta),-cos(theta));var n=Vector2(cos(theta),sin(theta));var port=Vector2(14,-9)
 for frame in [[Vector2(4,0),Vector2(0,-1),Vector2(1,0)],[Vector2(4,-16),Vector2(0,1),Vector2(1,0)],[port,-d,n]]:
  for offset in [-5.6,-4.6,-4.1,-3.8,-1.,0.,1.,3.8,4.1,4.6,5.6]:
   var xy=frame[0]+float(offset)*frame[2];var a=ray(xy-.0005*frame[1]);var b=ray(xy+.0005*frame[1]);var ok=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002
   ck(ok,"three native external seam pair "+str([xy,offset]));joins+=int(ok)
 var neg=0
 for xy in [Vector2(-3,-8),Vector2(17,-1),Vector2(17,-16),Vector2(18,-18)]:
  var ok=ray(xy).is_empty();ck(ok,"real absent parcel or absent fourth arm "+str(xy));neg+=int(ok)
 ck(not ray(Vector2(12,-8)).is_empty(),"actual oblique road support, absent in old straight-only negative")
 var walks=[];var total_ticks=0;var grounded_ticks=0
 for key in paths:
  var pts=paths[key].points;var ds=profile(pts);var length=float(ds[-1])
  for sign in [1.,-1.]:
   var start=.10 if sign>0 else length-.10;var xy=point_at(pts,ds,start);var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;host.add_child(player);player.position=Vector3(xy.x,.25,xy.y);await physics_frame
   for j in range(25):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var from=project(pts,ds,Vector2(player.position.x,player.position.z));var ground=0;var wall=0;var max_lateral=0.;var miny=10.;var maxy=-10.;var ticks=0;var limit=int(ceil(length/(float(player.walk_speed)/60.)))+5
   for j in range(limit):
    var pos=Vector2(player.position.x,player.position.z);var s=project(pts,ds,pos)
    if (length-s.x if sign>0. else s.x)<.16:break
    ticks+=1
    var target=point_at(pts,ds,s.x+sign*.28);var direction=(target-pos).normalized();player.step_motion(1./60.,Vector2(direction.x,-direction.y));await physics_frame
    ground+=int(player.is_on_floor());wall+=int(player.is_on_wall());max_lateral=maxf(max_lateral,project(pts,ds,Vector2(player.position.x,player.position.z)).y);miny=minf(miny,player.position.y);maxy=maxf(maxy,player.position.y)
   var distance=absf(project(pts,ds,Vector2(player.position.x,player.position.z)).x-from.x)
   ck(ground==ticks and wall==0 and distance>length-.6 and max_lateral<.18,"real original controller on complete original scenery path "+str([key,sign,distance,ground,ticks,wall,max_lateral]))
   walks.append({"path":key,"direction":sign,"actual_advance_m":distance,"ticks":ticks,"grounded":ground,"walls":wall,"max_lateral_tracking_error_m":max_lateral,"min_player_sole_m":miny,"max_player_sole_m":maxy});total_ticks+=ticks;grounded_ticks+=ground;player.free();await physics_frame
 host.free();await physics_frame
 var raw_original=load("res://redmarsh/PF_Map001_Redmarsh_Actual_Stock_Fixture.tscn").instantiate();root.add_child(raw_original);await physics_frame;await physics_frame
 var r1_contact=physical_contact(raw_original);var same_physics=0
 for i in range(r1_contact.size()):
  ck(r1_contact[i].actual_hit and r1_contact[i]==r2_contact[i],"actual R1 vs R2 unchanged source collision at original seven joint physical heights");same_physics+=int(r1_contact[i].actual_hit and r1_contact[i]==r2_contact[i])
 raw_original.free();await physics_frame
 var standalone=load("res://redmarsh_r2/PF_URB_Redmarsh_ObliqueT_R2.tscn").instantiate();root.add_child(standalone);await physics_frame
 ck(standalone.find_children("SouthMortarToeRepair","Node3D",true,false).size()==1 and standalone.get_node("MainEntry").position==Vector3(4,0,0),"actual production core instantiates with repair and original grid marker");standalone.free();await physics_frame
 var disabled=load("res://redmarsh_r2/PF_Map001_RedmarshR2_Actual_Stock_Fixture.tscn").instantiate();disabled.apply_shared_neutral_profile=false;root.add_child(disabled);await physics_frame
 var default_surfaces=material_scope(disabled,false);ck(default_surfaces==compatible_surfaces,"optional profile off restores exact original stock resources across actual assembly");disabled.free();await physics_frame
 var out={"engine":Engine.get_version_info().string,"status":"PASS" if fails.is_empty()else "FAIL_OR_SCOPED_HOLD","passed":checks,"failures":fails,"actual_native_triangle_counts":totals,"actual_shared_overlay_triangles":count,"r1_r2_exact_physical_contact_same_count":same_physics,"r1_original_native_collision_contacts":r1_contact,"r2_native_collision_contacts":r2_contact,"actual_unique_original_PBR_maps":realmaps.size(),"actual_compatible_surface_identity_count":compatible_surfaces,"actual_original_surface_identity_with_optional_adapter_disabled":default_surfaces,"actual_ground_profile_stations":profiles,"raw_exact_station_hits":raw_hits,"raw_native_grade_rejections":raw_fail,"actual_surrounding_submillimetre_native_bracket_hits":bracket_hits,"max_physics_grade_error_m":worst,"actual_broad_main_grade_hits":broad,"actual_three_original_stock_external_seam_pairs":joins,"actual_absent_parcel_negative_controls":neg,"actual_original_controller_walks":walks,"physical_controller_ticks":total_ticks,"actual_grounded_ticks":grounded_ticks,"scope":"Actual imported native Godot source and physical receiver only, no GPU, no whole art or FPS performance claim. Visual-source mortar toe correction has separate direct triangle source proof; physical controller/collision unchanged. Whole art held."}
 var f=FileAccess.open("res://redmarsh-r2-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close();print("REDMARSH",checks," failures ",fails.slice(0,12));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("measures")
