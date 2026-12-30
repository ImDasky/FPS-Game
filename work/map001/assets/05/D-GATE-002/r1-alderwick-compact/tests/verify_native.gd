extends SceneTree
var n=0
var fails=[]
func ck(ok:bool,tag:String)->void:
 if ok:n+=1
 else:fails.append(tag)
func ray(h:Node3D,x:float,z:float,high:float=3.0)->Dictionary:
 return h.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,high,z),Vector3(x,-0.14,z),1))
func run()->void:
 var h=load("res://alderwick/PF_Map001_AlderwickActualStockFixture.tscn").instantiate();root.add_child(h);await process_frame;await physics_frame;await physics_frame
 var p=h.get_node("Portal");var r=JSON.parse_string(FileAccess.get_file_as_string("res://alderwick/Alderwick-physical-register.json"));var old=load("res://D-SIDEWALK-001.tscn").instantiate()
 ck(old.get_node("WalkGrade/Grade").shape==h.get_node("Walk1/WalkGrade/Grade").shape,"actual original stock collision exact same resource");old.free()
 ck(p.find_children("*","RigidBody3D",true,false).is_empty()and p.find_children("*","AnimatableBody3D",true,false).is_empty()and p.find_children("*","AnimationPlayer",true,false).is_empty(),"nonfunctional permanently open static ornament")
 ck(p.get_node("StaticDecorativePosts").get_child_count()==4,"approximate posts only, artwork crown deliberately not structural gameplay")
 var tri={}
 for t in ["Near","Far"]:
  var all=p.get_node(t).find_children("*","MeshInstance3D",true,false);ck(all.size()==3,"actual three native material roles");var counts={}
  for m:MeshInstance3D in all:
   var k=""
   for a in ["StoneSeat","FrameMetal","CivicOrnament"]:
    if String(m.name).begins_with(a):k=a
   var ar=m.mesh.surface_get_arrays(0);var total=int(ar[Mesh.ARRAY_INDEX].size()/3);counts[k]=total
   ck(total==int(r.native_tiers[t].roles[k if t=="Near"else k+".001"]),"actual native mesh count "+t+k)
   ck(ar[Mesh.ARRAY_VERTEX].size()==ar[Mesh.ARRAY_NORMAL].size() and ar[Mesh.ARRAY_VERTEX].size()==ar[Mesh.ARRAY_TEX_UV].size() and ar[Mesh.ARRAY_VERTEX].size()==ar[Mesh.ARRAY_TEX_UV2].size() and ar[Mesh.ARRAY_VERTEX].size()*4==ar[Mesh.ARRAY_TANGENT].size(),"native original UV0/UV2/tangent attributes")
   ck(m.visibility_range_begin==(18. if t=="Far"else 0.)and m.visibility_range_end==(18. if t=="Near"else 0.),"actual native role exact LOD profile")
   var mat=m.get_surface_override_material(0)
   ck(mat.normal_enabled and mat.ao_enabled,"actual native role independent rough, normal and AO")
   for img in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture,mat.ao_texture]+([]if k=="StoneSeat"else[mat.metallic_texture]):
    ck(img!=null and (img.get_width()>1000 if k=="StoneSeat"else img.get_width()==512),"actual shared stone/new licensed residual map widths")
   ck(mat==load("res://alderwick/finish/MAT_Alderwick_"+k+".tres"),"actual role material binding")
  tri[t]=counts
 var clear=0
 for x in [.76,.88,1.10,1.31,1.42]:
  for i in range(73):
   var z=3.95-11.90*i/72.
   var q=ray(h,x,z)
   var ok=not q.is_empty()and absf(q.position.y-.1)<.0002
   ck(ok,"actual untouched open stock passage floor");clear+=int(ok)
 var base=0
 for x0 in [.45,1.75]:
  for dx in [-.093,-.030,.030,.093]:
   for z in [-1.080,-.92]:
    var q=ray(h,x0+dx,z,.35)
    # Start below upright top; outer podium visual proxy is distinct from overhead ornament.
    var a=ray(h,x0+dx,z,0.75)
    var ok=not a.is_empty()and a.position.y>.410 and a.position.y<.44
    ck(ok,"native podium approximate proxy over actual planted base");base+=int(ok)
 var walks=[]
 for dir in [1.,-1.]:
  var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;h.add_child(player);player.position=Vector3(1.10,.25,2. if dir>0 else -6.);await physics_frame
  for i in range(25):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var z=player.position.z;var gr=0;var wall=0;var ticks=0
  for k in range(123):
   player.step_motion(1./60.,Vector2(0,dir));await physics_frame;ticks+=1;gr+=int(player.is_on_floor());wall+=int(player.is_on_wall())
  var d=absf(player.position.z-z);ck(d>7.75 and gr==ticks and wall==0 and absf(player.position.x-1.10)<.005,"actual original player traverses open decorative entrance");walks.append({"grounded":gr,"ticks":ticks,"wall_hits":wall,"advance_m":d});player.free();await physics_frame
 var rep={"status":"PASS"if fails.is_empty()else"FAIL","checks":n,"failures":fails,"native_meshes":tri,"original_stock_clear_open_floor_samples":clear,"actual_podium_proxy_samples":base,"actual_original_controller":walks,"engine":Engine.get_version_info().string,"scope":"Original stock route and actual native import/LOD/visual resource/approximate decorative post collision only. No moving gate, security mechanism, real protection, GPU or gameplay/performance certification."};var f=FileAccess.open("res://alderwick-native.json",FileAccess.WRITE);f.store_string(JSON.stringify(rep,"  "));print("ALDERWICK ",n," ",fails.slice(0,8));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
