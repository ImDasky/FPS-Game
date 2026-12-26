extends SceneTree
var checks:=0;var bad:Array=[]
func ck(q:bool,s:String)->void:
 checks+=1
 if not q:bad.append(s);printerr("receiver: "+s)
func vec(p:Vector3)->Array:return [p.x,p.y,p.z]
func read(m:Mesh)->Dictionary:
 var a:=m.surface_get_arrays(0);var p:=[];var n:=[];var uv:=[]
 for v:Vector3 in a[Mesh.ARRAY_VERTEX]:p.append(vec(v))
 for v:Vector3 in a[Mesh.ARRAY_NORMAL]:n.append(vec(v))
 for v:Vector2 in a[Mesh.ARRAY_TEX_UV]:uv.append([v.x,v.y])
 return {"v":p,"n":n,"uv":uv,"ix":Array(a[Mesh.ARRAY_INDEX])}
func y_at(m:Mesh,x:float,z:float,bottom:bool)->float:
 var aa=m.surface_get_arrays(0);var vs:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=aa[Mesh.ARRAY_INDEX];var hit:=INF if bottom else -INF
 for j in range(0,ix.size(),3):
  var a:=vs[ix[j]];var b:=vs[ix[j+1]];var c:=vs[ix[j+2]];var d:=Vector2(b.x-a.x,b.z-a.z);var f:=Vector2(c.x-a.x,c.z-a.z);var h:=Vector2(x-a.x,z-a.z);var den:=d.cross(f)
  if absf(den)<.000000000005:continue
  var u:=h.cross(f)/den;var v:=d.cross(h)/den
  if u<-.00002 or v<-.00002 or u+v>1.00002:continue
  var y:=a.y+u*(b.y-a.y)+v*(c.y-a.y);hit=minf(hit,y) if bottom else maxf(hit,y)
 return hit
func sd(p:String,o:Variant)->void:
 var f:=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(o,"",false,true));f.close()
func _initialize()->void:call_deferred("run")
func run()->void:
 var base:=OS.get_environment("NERIS_HOME");var prefab:PackedScene=load(base+"/inspection/NerisRoofAndPuddle.tscn");var s=prefab.instantiate();root.add_child(s)
 var original=s.get_node("OriginalCast");var wet=s.get_node("WetReceiver");var fx=s.get_node("Neris");fx.follow_viewport_camera=false;fx.set_process(false);fx.observe(Vector3(1.11,1.55,1.4))
 ck(fx._wet and fx._near and fx._source.is_equal_approx(Vector3(1.11,1.06,.16)) and fx._receiver.is_equal_approx(Vector3(1.11,0,.16)),"real paired source and wet plane at 1.06m")
 var diagnostics:={};var near_receiving:=[];var seat_worst:=0.
 for tier in ["Near","Far"]:
  var m:Mesh=original.get_node(tier).mesh;var y0:=y_at(m,1.11,.16,true);var kerf:=y_at(m,1.11,.149,true);var missing:=y_at(m,1.11,.174,true);var y1:=y_at(m,1.00,.162,true);var y2:=y_at(m,1.21,.162,true)
  ck(absf(y0)<.000001 and is_inf(missing) and kerf>.007,"original "+tier+" actual low edge, recessed kerf and wrong outside ray "+str([y0,kerf,missing]))
  ck(maxf(absf(y1),absf(y2))<.000001,"adjacent genuinely coplanar lip in "+tier)
  var rt:StandardMaterial3D=original.get_node(tier).material_override;ck(rt.albedo_texture.get_width()==2048 and rt.normal_texture!=null and rt.roughness_texture!=null and rt.ao_texture!=null,"same retained four-map concrete"+tier)
  diagnostics[tier]={"edge_y_m":y0,"underside_kerf_y_m":kerf,"wrong_outside_clear":is_inf(missing),"triangles":m.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3};seat_worst=maxf(seat_worst,absf(y0))
 var water:Mesh=wet.water.mesh;var pocket:Mesh=wet.surface.mesh;var clearance:=INF;var all_wet:=0;var wrong_dry:=0
 for i in 64:
  var ang:=TAU*(i+.22)/64.;var pp:=Vector2(cos(ang),sin(ang))*.0468;var visible:=y_at(water,pp.x,pp.y,false);var solid:=y_at(pocket,pp.x,pp.y,false)
  if is_finite(visible) and absf(visible)<.000001 and is_finite(solid) and visible-solid>.002:all_wet+=1;clearance=minf(clearance,visible-solid)
  var outside:=wet.boundary(ang) as Vector2;outside*=1.13
  if is_inf(y_at(water,outside.x,outside.y,false)) and y_at(pocket,outside.x,outside.y,false)>.001:wrong_dry+=1
 ck(all_wet==64 and wrong_dry==64 and clearance>.004,"actual receiver holds every maximum crest sample, dry outside rejects "+str([all_wet,wrong_dry,clearance]))
 var ar:int=wet.water.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3;var tr:int=wet.surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
 ck(ar>400 and tr>2000,"real recessed tank and its discrete water surface")
 var no=prefab.instantiate();no.confirm_surface_wet=false;root.add_child(no)
 ck(not no.get_node("Neris")._wet and not no.get_node("WetReceiver/ActualTopOfWater").visible and no.get_node("Neris")._drops.all(func(x):return not x.visible),"same source above dry receiver intentionally makes no impact effect")
 var c=s.get_node("Witness")as Camera3D;ck(absf(c.position.y-1.55)<.0001 and c.fov==49,"player-height test view")
 var source_y:float=fx._source.y;var hi:float=fx._bead.mesh.get_aabb().end.y
 ck(hi<.00022 and hi>0. and source_y+hi>1.06,"fully grown pendant has a real 0.18mm seating overlap; no floating roots")
 ck(fx._drops.size()==3 and fx._rings.size()==3 and original.get_node("StaticCapability").collision_layer==1,"effect remains independent from existing roof collider")
 var result={"asset":"M-WATER_LEAK-001","checks":checks,"failures":bad,"original_roof_readbacks":diagnostics,"max_actual_roof_anchor_error_m":seat_worst,"receiver_disk_wet_stations":all_wet,"control_misses_dry":wrong_dry,"minimum_water_depth_under_largest_crest_m":clearance,"roof_coping_local_source":[1.11,0.,.16],"optional_detached_span_m":1.06,"optional_test_grade_triangles_substrate_water":[tr,ar],"scope":"Original A-ROOF-002 unchanged; opt-in interrupted gravity game art, no claim actual rooftop drains at this point. Substrate and wet puddle are dedicated detached source test coupons, not shipped gameplay assets or measured runoff."}
 sd(OS.get_environment("NERIS_RECEIPT"),result);var dst:=OS.get_environment("NERIS_EXPORT")
 if dst!="":sd(dst+"/native-source-receiver.json",{"roof":read(original.get_node("Near").mesh),"substrate":read(pocket),"wet":read(water),"roof_pos":vec(original.position),"ground_pos":vec(wet.position),"tests":result})
 quit(0 if bad.is_empty() else 1)
