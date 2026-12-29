extends SceneTree
var pass_count=0
var fails=[]
func ck(val:bool,what:String)->void:
 if val:pass_count+=1
 else:fails.append(what)
var scene:Node3D
func ray(x:float,z:float)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,.45,z),Vector3(x,-.17,z),1)
 return scene.get_world_3d().direct_space_state.intersect_ray(q)
func run()->void:
 scene=load("res://wickmarsh-settled/PF_Map001_Wickmarsh_Connected_Settled.tscn").instantiate();root.add_child(scene);await physics_frame;await physics_frame
 var src=JSON.parse_string(FileAccess.get_file_as_string("res://wickmarsh/physical-source-register.json"));var grid=JSON.parse_string(FileAccess.get_file_as_string("res://wickmarsh/physics-registration.json"))
 var g=scene.get_node("Gutter");var film_stats={};var basin_reg=JSON.parse_string(FileAccess.get_file_as_string("res://wickmarsh-settled/R2-basin-registration.json"));var sum_tris={};var scan_names={};var top_hits=0
 for tier in ["Near","Far"]:
  var meshes=g.get_node(tier).find_children("*","MeshInstance3D",true,false);ck(meshes.size()==7,tier+" one original asphalt, bed and four independently closed stones");var count=0;var castcount=0
  for m:MeshInstance3D in meshes:
   ck(m.gi_mode==GeometryInstance3D.GI_MODE_STATIC or (String(m.name)=="PhysicalRainLens" and m.gi_mode==GeometryInstance3D.GI_MODE_DISABLED),tier+" static GI");ck(abs(m.custom_aabb.size.x-8)<.00001,tier+" same full-module LOD bounds")
   ck(m.visibility_range_begin==(20.0 if tier=="Far" else 0.0) and m.visibility_range_end==(20.0 if tier=="Near" else 0.0),tier+" mutually exclusive LOD")
   for i in range(m.mesh.get_surface_count()):
    var ar=m.mesh.surface_get_arrays(i);var vs:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];count+=int(ar[Mesh.ARRAY_INDEX].size()/3)
    ck(nn.size()==vs.size() and ar[Mesh.ARRAY_TEX_UV].size()==vs.size(),tier+" normals plus native UV");var mat=m.get_surface_override_material(i) as StandardMaterial3D;ck(mat!=null,tier+" real material override")
    if mat==null:continue
    if String(m.name)=="PhysicalRainLens":
     var film_min=vs[0];var film_max=film_min
     for pp in vs:film_min=film_min.min(pp);film_max=film_max.max(pp)
     ck(film_max.y-film_min.y<0.000001 and absf(film_min.y+.0327)<.000001,tier+" actual water lies on gravity plane, not painted")
     ck(mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and mat.roughness<.13 and m.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,tier+" transparent thin dielectric with no fake shadow")
     ck(film_min.x>.045 and film_max.x<.33 and film_min.z> -2.95 and film_max.z< -2.05,tier+" water stays confined to one panel")
     film_stats[tier]={"vertices":vs.size(),"native_water_m":film_min.y,"physics_y_below":ray(.15,-2.50).position.y}
     continue
    var four=[mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture];var real=true
    for tex in four:
     if tex==null or tex.get_size()!=Vector2(2048,2048):real=false
     else:scan_names[tex.resource_path]=true
    ck(real and mat.normal_enabled and mat.ao_enabled,tier+" original 2K PBR imports")
    if String(m.name).begins_with("GutterCast"):
     castcount+=1;var lowest=10.;var highest=-10.;var has_broken=false
     for j in range(vs.size()):
      var v=vs[j]
      if nn[j].y>.85 and v.x>.13 and v.x<.17 and -v.z>.6 and -v.z<3.4:
       lowest=minf(lowest,v.y)
      if nn[j].y>.80 and v.x>.52 and v.x<.555:highest=maxf(highest,v.y)
      if String(m.name)=="GutterCast03" and v.x>.557 and v.x<.572 and -v.z>2.04 and -v.z<2.08 and nn[j].y>.80:has_broken=true
     ck(lowest<-.028 and highest>-.012,tier+" independently measurable dished solid "+str(m.name))
     if String(m.name)=="GutterCast03":ck(has_broken,tier+" actual localized chipped apron")
   var a=m.mesh.get_aabb()
   if String(m.name).begins_with("GutterCast"):ck(a.size.y>.045,tier+" real underside 56 mm")
  ck(castcount==4,tier+" four formations");ck(count==int(src.tiers[tier].total_triangles)+int(basin_reg.tiers[tier].basin.triangles),tier+" exact source topology");sum_tris[tier]=count
 ck(scan_names.size()==8,"eight distinct original photographic PBR maps")
 var worst=0.;var stations=0
 for one in grid.samples:
  var x=clampf(float(one[0]),.0003,7.9997);var t=clampf(float(one[1]),.0003,3.9997);var hit=ray(x,-t);var a=maxf(0.,1.-pow((x-.155)/.153,2));var b=maxf(0.,1.-pow((t-2.50)/.459,2));var target=float(one[2])-.0071*a*a*b*b;stations+=1
  if hit.is_empty():ck(false,"missing physical grade at "+str(one));continue
  worst=maxf(worst,absf(float(hit.position.y)-target));ck(absf(float(hit.position.y)-target)<.00013 and hit.normal.y>.9,"collision profile within .13 mm")
 var rejects=0
 for k in range(31):
  var z=-.65-float(k)*.09;var trough=ray(.15,z);var outside=ray(.61,z);var okay=not trough.is_empty() and not outside.is_empty() and (outside.position.y-trough.position.y)>.029
  if okay:rejects+=1
  ck(okay,"original feature rejects completely flat-road substitute")
 var seams=0
 for k in range(65):
  var x=lerpf(.01,7.99,float(k)/64)
  for z in [0.,-4.]:
   var a=ray(x,z-.0005);var b=ray(x,z+.0005)
   if not a.is_empty() and not b.is_empty():
    ck(absf(a.position.y-b.position.y)<.00013,"actual existing stock-to-gutter port continuous");seams+=1
   else:ck(false,"open vertical port")
 var outside_misses=0
 for k in range(20):
  var z=-.05-k*.20
  for x in [-.018,8.018]:
   var missed=ray(x,z).is_empty();ck(missed,"absent outside actual mesh footprint");outside_misses+=int(missed)
 var pilots=[];var all_ticks=0;var all_ground=0
 for coord in [[.34,1.9,1.0],[2.,1.9,1.0],[7.,1.9,1.0],[.34,-5.9,-1.0]]:
  var player=load("res://player/relay_player.tscn").instantiate();player.local_input_enabled=false;scene.add_child(player);player.position=Vector3(coord[0],.026,coord[1]);await physics_frame
  for i in range(22):player.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var good=0;var walls=0;var ticks=115;var initial=player.position;var miny=100.;var maxy=-100.
  for i in range(ticks):
   player.step_motion(1./60.,Vector2(0,coord[2]));await physics_frame;good+=int(player.is_on_floor());walls+=int(player.is_on_wall());miny=minf(miny,player.position.y);maxy=maxf(maxy,player.position.y)
  var dist=abs(player.position.z-initial.z);ck(good==ticks and walls==0 and dist>7.2,"original Relay controller moved through both intact-stock seams")
  pilots.append({"x":coord[0],"input":coord[2],"distance_m":dist,"ticks":ticks,"grounded":good,"walls":walls,"min_sole_m":miny,"max_sole_m":maxy});all_ticks+=ticks;all_ground+=good;player.free();await physics_frame
 var result={"engine":Engine.get_version_info().string,"status":"PASS" if fails.size()==0 else "FAIL","passed":pass_count,"failures":fails,"physically_placed_rain":film_stats,"source_triangles_at_import":sum_tris,"unique_photographed_PBR_maps":scan_names.size(),"grade_stations":stations,"max_collision_error_m":worst,"wrong_flat_road_rejected":rejects,"actual_stock_connections":seams,"outside_ray_misses":outside_misses,"controller_runs":pilots,"real_controller_grounded":all_ground,"real_controller_ticks":all_ticks,"scope":"Actual Godot physics and meshes; not GPU timing, subjective art review or networking."}
 var f=FileAccess.open("res://wickmarsh-native-result.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close();print("WICKMARSH_NATIVE ",pass_count," ",fails);quit(int(fails.size()>0))
func _initialize()->void:call_deferred("run")
