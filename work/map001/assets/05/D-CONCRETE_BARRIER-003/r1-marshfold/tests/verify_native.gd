extends SceneTree
var n=0
var fails=[]
func ck(ok:bool,s:String)->void:
 if ok:n+=1
 else:fails.append(s)
func ray(h:Node3D,x:float,z:float,high:float=.75)->Dictionary:
 return h.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,high,z),Vector3(x,-.12,z),1))
func run()->void:
 var scene=load("res://marshfold/PF_Map001_MarshfoldActualStockFixture.tscn").instantiate();root.add_child(scene);await process_frame;await physics_frame;await physics_frame
 var reg=JSON.parse_string(FileAccess.get_file_as_string("res://marshfold/Marshfold-physical-register.json"));var tri={};var old=load("res://D-SIDEWALK-001.tscn").instantiate()
 ck(old.get_node("WalkGrade/Grade").shape==scene.get_node("WalkCenter/WalkGrade/Grade").shape,"exact original shared sidewalk shape remains unmodified");old.free()
 for t in ["Near","Far"]:
  for j in range(2):
   var p=scene.get_node("Edging"+str(j));var ms=p.get_node(t).find_children("*","MeshInstance3D",true,false);ck(ms.size()==1,"native one-surface original solid");var m:MeshInstance3D=ms[0]
   var a=m.mesh.surface_get_arrays(0);var count=int(a[Mesh.ARRAY_INDEX].size()/3);tri[t]=count
   ck(count==int(reg.actual_native_tiers[t].actual_triangles),"exact actual emitted native source triangle count")
   ck(a[Mesh.ARRAY_VERTEX].size()==a[Mesh.ARRAY_NORMAL].size() and a[Mesh.ARRAY_VERTEX].size()==a[Mesh.ARRAY_TEX_UV].size() and a[Mesh.ARRAY_VERTEX].size()==a[Mesh.ARRAY_TEX_UV2].size() and a[Mesh.ARRAY_VERTEX].size()*4==a[Mesh.ARRAY_TANGENT].size(),"native geometry normal UV0+UV2 tangent")
   ck(m.visibility_range_begin==(15. if t=="Far"else 0.) and m.visibility_range_end==(15. if t=="Near"else 0.),"native actual LOD boundaries")
   var mat=m.get_surface_override_material(0)
   ck(mat==load("res://marshfold/Marshfold_Concrete_Local.tres")and mat.normal_enabled and mat.ao_enabled,"actual local UV material using original exact photo maps")
   for im in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
    ck(im!=null and im.get_width()>1000 and im.resource_path.begins_with("res://textures/TEX_URB_Concrete_Cast_001_"),"real exact shared source path, no duplication")
  ck(scene.get_node("Edging0").get_node("StaticGameCollision/ArtMeshCollision").shape is ConcavePolygonShape3D,"native static far-art actual mesh collision")
 var solid=0
 for rot in [PI/2.,PI]:
  for j in range(13):
   var a=rot+.045+(PI/2.-.09)*j/12.
   for rho in [.425,.46,.48,.51,.535]:
    var q=ray(scene,.82+rho*cos(a),-1.-rho*sin(a))
    var ok=not q.is_empty() and q.position.y>.28 and q.position.y<.330
    ck(ok,"actual emitted scenic arc static far mesh occupancy");solid+=int(ok)
 var joints=0
 for rho in [.42,.45,.48,.51,.54]:
  var p=ray(scene,.82-rho,-1.-.0004);var q=ray(scene,.82-rho,-1.+.0004)
  var ok=not p.is_empty() and not q.is_empty() and p.position.y>.27 and absf(p.position.y-q.position.y)<.002
  ck(ok,"actual near arc seam, two native instances");joints+=int(ok)
 var free=0
 for j in range(73):
  var zz=3.95-11.90*j/72.
  for x in [1.05,1.26,1.45,1.9]:
   var q=ray(scene,x,zz);var ok=not q.is_empty()and absf(q.position.y-.1)<.0002 and q.normal.y>.95
   ck(ok,"original stock lane kept clear outside art");free+=int(ok)
 var controller=[]
 for dir in [1.,-1.]:
  var p=load("res://player/relay_player.tscn").instantiate();p.local_input_enabled=false;scene.add_child(p);p.position=Vector3(1.26,.25,2. if dir>0 else -6.);await physics_frame
  for k in range(25):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var z0=p.position.z;var ground=0;var walls=0;var ticks=0
  for k in range(123):
   p.step_motion(1./60.,Vector2(0,dir));await physics_frame;ticks+=1;ground+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var distance=absf(p.position.z-z0);ck(ground==ticks and walls==0 and distance>7.75 and absf(p.position.x-1.26)<.005,"actual original controller traverses unchanged clear adjacent stock strip");controller.append({"ticks":ticks,"grounded":ground,"wall_hits":walls,"advance_m":distance});p.free();await physics_frame
 var out={"status":"PASS"if fails.is_empty()else"FAIL","engine":Engine.get_version_info().string,"count":n,"failures":fails,"triangles":tri,"actual_proxy_occupancy_rays":solid,"actual_contiguous_joint_rays":joints,"actual_clear_original_stock_ground_rays":free,"actual_original_player_controller":controller,"scope":"Actual native imported geometry + runtime material references + actual static far-art meshes and original controller traversal. No real protective function or native graphics/performance basis."};var f=FileAccess.open("res://marshfold-native.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));print("MARSHFOLD ",n," ",fails.slice(0,8));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
