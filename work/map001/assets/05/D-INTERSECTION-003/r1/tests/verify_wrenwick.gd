extends SceneTree
var passed=0
var failures=[]
var host:Node3D
func ck(ok:bool,name:String)->void:
 if ok:passed+=1
 else:failures.append(name)
func ray(xz:Vector2)->Dictionary:
 return host.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(xz.x,.43,xz.y),Vector3(xz.x,-.22,xz.y),1))
var diaglen=sqrt(8.)
func north(q:float,s:float)->Vector2:
 if s<0.:return Vector2(8.+q,-s)
 var total=8.+diaglen;var a=clampf(s/(2.+diaglen),0.,1.);var width=2.-a*a*(3.-2.*a);var qq=q if q<=.2 else .2+(q-.2)*(width-.2)/1.8
 if s>total:return Vector2(16.+s-total,-4.+qq)
 var k=sqrt(2.)-1.
 if s<2.:return Vector2(8.+qq,-s+qq*k*s/2.)
 elif s<2.+diaglen:
  var f=(s-2.)/diaglen
  return Vector2(8.+2*f+qq*(1.+f*(k-1.)),-2.-2*f+qq*(k+f*(1.-k)))
 var f=(s-2.-diaglen)/6.
 return Vector2(10.+6*f+qq*k*(1.-f),-4.+qq)
func side(q:float,s:float,south=false)->Vector2:
 var p=north(q,s)
 return Vector2(p.x,-12-p.y)if south else p
func line(a:Vector2,b:Vector2,n:int)->Array:
 var p=[]
 for i in range(n+1):p.append(a.lerp(b,float(i)/n))
 return p
func follow(name:String,path:Array)->Dictionary:
 var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;host.add_child(player);player.position=Vector3(path[0].x,.20,path[0].y);await physics_frame
 for j in range(27):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
 var index=1;var ticks=0;var grounded=0;var walls=0;var dist=0.;var sole_min=100.;var sole_max=-100.
 while index<path.size() and ticks<385:
  var here=Vector2(player.position.x,player.position.z)
  while index<path.size() and here.distance_to(path[index])<.12:index+=1
  if index>=path.size():break
  var dir=(path[index]-here).normalized()
  player.step_motion(1./60.,Vector2(dir.x,-dir.y));await physics_frame
  dist+=here.distance_to(Vector2(player.position.x,player.position.z));ticks+=1;grounded+=int(player.is_on_floor());walls+=int(player.is_on_wall());sole_min=minf(sole_min,player.position.y);sole_max=maxf(sole_max,player.position.y)
 var reached=index==path.size();var left=Vector2(player.position.x,player.position.z).distance_to(path[-1]);ck(reached and ticks>100 and grounded==ticks and walls==0 and left<.14,"actual original controller "+name)
 var info={"route":name,"completed":reached,"ticks":ticks,"grounded":grounded,"walls":walls,"actual_distance_m":dist,"distance_to_destination_m":left,"min_sole_m":sole_min,"max_sole_m":sole_max};player.free();await physics_frame;return info
func run()->void:
 host=load("res://wrenwick/PF_Map001_Wrenwick_Actual_Three_Terminal_Assembly.tscn").instantiate();root.add_child(host);await physics_frame;await physics_frame
 var j=host.get_node("Junction");var fixture=host.get_node("GenuineNarrowContinuation")
 ck(j.get_node("MainEntry").position==Vector3(4,0,0) and j.get_node("MainExit").position==Vector3(4,0,-12) and j.get_node("NarrowAlleyExit").position==Vector3(16,0,-6),"three actual role snap poses")
 ck(absf(j.get_node("NarrowAlleyExit").rotation.y+PI/2)<.000001,"narrow east entrance proper forward heading")
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://wrenwick/Wrenwick-physical-register.json"))
 var totals={};var maps={}
 for T in ["Near","Far"]:
  totals[T]={}
  for key in ["primary","matched_receiver"]:
   var n=j if key=="primary"else fixture;var mlist=n.get_node(T).find_children("*","MeshInstance3D",true,false);ck(mlist.size()==(7 if key=="primary"else 5),T+" actual native five/seven road/stone/walk roles")
   var count=0
   for m:MeshInstance3D in mlist:
    var expected=int(source.tiers[T][key].roles[String(m.name)]);var ct=0
    ck(m.visibility_range_begin==(22. if T=="Far"else 0.) and m.visibility_range_end==(22. if T=="Near"else 0.),"paired exclusive actual source native LOD")
    for i in range(m.mesh.get_surface_count()):
     var a=m.mesh.surface_get_arrays(i);var v=a[Mesh.ARRAY_VERTEX];ct+=int(a[Mesh.ARRAY_INDEX].size()/3)
     ck(v.size()==a[Mesh.ARRAY_NORMAL].size() and v.size()==a[Mesh.ARRAY_TEX_UV].size() and v.size()==a[Mesh.ARRAY_TEX_UV2].size() and 4*v.size()==a[Mesh.ARRAY_TANGENT].size(),"real UV0 UV2 source normals tangents")
     var mat=m.get_surface_override_material(i) as StandardMaterial3D;ck(mat!=null,"actual native material override")
     if mat==null:continue
     for im in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
      ck(im!=null and im.get_width()>=1024 and im.get_height()>=1024,"actual original PBR photo native")
      if im:maps[im.resource_path]=true
    ck(ct==expected,key+T+String(m.name)+" exact native geometry count");count+=ct
   totals[T][key]=count
 ck(maps.size()==12,"twelve actual distinct stock runtime PBR channels")
 var pairs=0;var grade=0;var missed=0;var max_error=0.
 for t in [0.,-12.]:
  for k in range(65):
   var x=lerpf(.035,7.965,k/64.);var a=ray(Vector2(x,t-.0005));var b=ray(Vector2(x,t+.0005));var ok=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002;ck(ok,"actual full-width stock asphalt seam");pairs+=int(ok)
  for x in [-1.98,-1.1,-.35,-.15,-.054,8.054,8.15,8.35,9.1,9.98]:
   var a=ray(Vector2(x,t-.0005));var b=ray(Vector2(x,t+.0005));var ok=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002;ck(ok,"actual original stone and footway mate");pairs+=int(ok)
 for k in range(49):
  var z=lerpf(-7.965,-4.035,k/48.)
  var a=ray(Vector2(15.9995,z));var b=ray(Vector2(16.0005,z));var good=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002;ck(good,"actual physically matching 4m narrow asphalt receiver");pairs+=int(good)
 for z in [-8.98,-8.7,-8.4,-8.15,-8.054,-3.02,-3.3,-3.6,-3.85,-3.946]:
  var a=ray(Vector2(15.9995,z));var b=ray(Vector2(16.0005,z));var good=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002;ck(good,"actual physically matching 1m narrow alley flanks");pairs+=int(good)
 for t in range(61):
  var z=-.03-.199*t
  for x in [.03,.5,1.9,4.,6.,7.97,-.05,-.15,-.35,-1.,-1.93]:
   var want=0. if x>=0 else .1;var hit=ray(Vector2(x,z));grade+=1
   if hit.is_empty():ck(false,"missing main road actual native grade");continue
   var error=absf(hit.position.y-want);max_error=maxf(max_error,error);ck(error<.00025,"main constant grade")
 for x in [8.1,8.5,9.,10.1,11.,13.,15.97,16.04,18.,19.95]:
  for z in [-4.035,-4.5,-5.,-6.,-7.,-7.5,-7.965]:
   var h=ray(Vector2(x,z));grade+=1
   if h.is_empty():ck(false,"actual side road absent");continue
   var d=absf(h.position.y);max_error=maxf(max_error,d);ck(d<.00025,"narrow carriageway level")
 for k in range(53):
  var s=.03+(8.+diaglen-.06)*k/52.
  for is_south in [false,true]:
   for q in [.055,.14,.25,.55,1.1,1.7,1.97]:
    var h=ray(side(q,s,is_south));grade+=1
    if h.is_empty():ck(false,"actual chain missing grade");continue
    var d=absf(h.position.y-.1);max_error=maxf(max_error,d);ck(d<.0003,"walk and curb follow authentic angled physical chain")
 for p in [Vector2(12,-2),Vector2(14,-10),Vector2(12.5,-.6),Vector2(12.5,-11.4),Vector2(20.03,-6),Vector2(-2.03,-6),Vector2(17.,-2.0)]:
  var absent=ray(p).is_empty();missed+=int(absent);ck(absent,"false full blank corner plot support absent")
 var roads=ray(Vector2(9,-6));ck(not roads.is_empty() and absf(roads.position.y)<.0001,"false no-alley/old straight raised sidewalk rejected")
 var result_walks=[]
 for x in [4.,-1.1]:
  var p=line(Vector2(x,2),Vector2(x,-14),80);result_walks.append(await follow("main line positive "+str(x),p));p.reverse();result_walks.append(await follow("main line reverse "+str(x),p))
 var br=line(Vector2(4.,-6),Vector2(18.5,-6),73);result_walks.append(await follow("true narrower branch carriageway positive",br));br.reverse();result_walks.append(await follow("true narrower branch carriageway reverse",br))
 for south in [false,true]:
  var p=[];for k in range(76):p.append(side(1.1,-2.+(12.+diaglen)*k/75.,south))
  result_walks.append(await follow("actual variable-width flank turn "+str(south),p));p.reverse();result_walks.append(await follow("actual variable-width flank reverse "+str(south),p))
 var ticks=0;var ground=0
 for w in result_walks:ticks+=int(w.ticks);ground+=int(w.grounded)
 var data={"engine":Engine.get_version_info().string,"status":"PASS" if failures.is_empty()else"FAIL","passed":passed,"failures":failures,"primary_and_matching_fixture_native_triangle_counts":totals,"actual_original_PBR_maps":maps.size(),"actual_three_native_terminal_pairs":pairs,"actual_grade_samples":grade,"max_native_grade_error_m":max_error,"wrong_full_parcel_misses":missed,"actual_original_controller_routes":result_walks,"actual_controller_ticks":ticks,"actual_grounded_ticks":ground,"scope":"Native Godot 4.8 physics and actual original meshes, genuine matching narrow receiver only test fixture, no GPU appearance, networking, other map, target hardware, or overall art acceptance."}
 var f=FileAccess.open("res://wrenwick-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(data,"  "));f.close();print("WRENWICK",passed," fails ",failures.slice(0,8));quit(int(not failures.is_empty()))
func _initialize()->void:call_deferred("run")
