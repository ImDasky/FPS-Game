extends SceneTree
var bad:Array[String]=[]
var checks:=0
func ck(ok:bool,who:String)->void:
 checks+=1
 if not ok:bad.append(who);printerr("Failed: "+who)
func v3(p:Vector3)->Array:return [p.x,p.y,p.z]
func flat(t:Transform3D)->Array:return [v3(t.basis.x),v3(t.basis.y),v3(t.basis.z),v3(t.origin)]
func line_hit(m:ArrayMesh,x:float,z:float)->bool:
 var a:=m.surface_get_arrays(0);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 for j in range(0,ix.size(),3):
  if Geometry3D.segment_intersects_triangle(Vector3(x,.065,z),Vector3(x,-.07,z),p[ix[j]],p[ix[j+1]],p[ix[j+2]])!=null:return true
 return false
func mesh_dump(m:ArrayMesh,grate:bool)->Dictionary:
 var a:=m.surface_get_arrays(0);var p:Array=[];var n:Array=[];var u:Array=[];var c:Array=[]
 for q:Vector3 in a[Mesh.ARRAY_VERTEX]:p.append(v3(q))
 for q:Vector3 in a[Mesh.ARRAY_NORMAL]:n.append(v3(q))
 for q:Vector2 in a[Mesh.ARRAY_TEX_UV]:u.append([q.x,q.y])
 if grate:
  for q:Color in a[Mesh.ARRAY_COLOR]:c.append([q.r,q.g,q.b])
 return {"p":p,"n":n,"uv":u,"idx":Array(a[Mesh.ARRAY_INDEX]),"col":c}
func write_out(path:String,data:Variant)->void:
 var file:=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(data,"",false,true));file.close()
func _initialize()->void:call_deferred("go")
func go()->void:
 var base:=OS.get_environment("FELL_HOME");var rootdir:=OS.get_environment("FELL_RECEIPTS")
 var fx:PackedScene=load(base+"/VFX/PF_URB_Fell_FrostAir_002.tscn")
 var g:Node3D=(load(base+"/Grate/SM_URB_SquareInsetGrate_002.tscn") as PackedScene).instantiate();root.add_child(g)
 var p=fx.instantiate();p.follow_viewport_camera=false;root.add_child(p);p.set_process(false)
 var p2=fx.instantiate();p2.follow_viewport_camera=false;root.add_child(p2);p2.set_process(false)
 ck(p._parts.size()==5 and p._mats.size()==5,"bounded actual native five mesh-particle pool")
 ck(p._tier==0 and p._parts.all(func(q):return not q.visible),"safe off without observer")
 ck(p._parts[0].mesh==p2._parts[0].mesh and p._mats[0]!=p2._mats[0],"shared immutable geometry/private instance alpha")
 var atlas:Texture2D=p._mats[0].albedo_texture;var imp:=atlas.get_image();var raw:=Image.load_from_file(base+"/VFX/TEX_URB_FellCondensation_Opacity.png")
 imp.convert(Image.FORMAT_RGBA8)
 var impmips:=imp.get_mipmap_count();var seam_max:Array=[];var all_bytes:PackedByteArray=imp.get_data()
 for level in range(6):
  var ww:=maxi(1,imp.get_width()>>level);var hh:=maxi(1,imp.get_height()>>level);var start:int=imp.get_mipmap_offset(level);var miplevel:Image=Image.create_from_data(ww,hh,false,Image.FORMAT_RGBA8,all_bytes.slice(start,start+ww*hh*4));var greatest:=0.0
  for cut in [0.,1./3.,2./3.,1.]:
   var x:=roundi(miplevel.get_width()*cut)
   for xx in [clampi(x-1,0,miplevel.get_width()-1),clampi(x,0,miplevel.get_width()-1)]:
    for y in miplevel.get_height():greatest=maxf(greatest,miplevel.get_pixel(xx,y).a)
  seam_max.append(greatest)
 ck(impmips>=7 and seam_max.slice(0,4).all(func(a):return a<=.025) and seam_max[4]<=.035 and seam_max[5]*p.profile.max_opacity<.027,"filtered near and medium distance atlas avoids visible edge seams")
 imp.clear_mipmaps();imp.convert(Image.FORMAT_RGBA8);raw.convert(Image.FORMAT_RGBA8)
 ck(imp.get_size()==Vector2i(384,192) and imp.get_data()==raw.get_data(),"all 294912 native decoded RGBA8 bytes match authored atlas")
 var tri:Array=[];var mins:Array=[];var nonflat:=true;var gooduv:=true;var meshes:Array=[]
 for i in 3:
  var mesh:ArrayMesh=p._parts[i].mesh;var ab:=mesh.get_aabb();var a:=mesh.surface_get_arrays(0);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var vs:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];tri.append(ix.size()/3);mins.append(v3(ab.size));meshes.append(mesh_dump(mesh,false))
  nonflat=nonflat and ab.size.x>.045 and ab.size.z>.04 and ab.size.y>.15 and ix.size()==576
  for q in uv:gooduv=gooduv and q.x>=i/3.-.0001 and q.x<=(i+1.)/3.+.0001 and q.y>=-.0001 and q.y<=1.0001
  var inner_bad:=false
  for j in range(0,ix.size(),3):inner_bad=inner_bad or (vs[ix[j+1]]-vs[ix[j]]).cross(vs[ix[j+2]]-vs[ix[j]]).length_squared()<1.e-16
  ck(not inner_bad,"non-degenerate folded veil "+str(i))
 ck(nonflat and gooduv,"three genuinely three-axis folds and disjoint atlas thirds")
 ck(p._mats.all(func(m):return not m.emission_enabled and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and m.cull_mode==BaseMaterial3D.CULL_DISABLED and not m.texture_repeat),"transparent daylight-only, no fake glow, Atlas clamped")
 ck(p._parts.all(func(q):return q.gi_mode==GeometryInstance3D.GI_MODE_DISABLED and q.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF),"no dense shadow/GI proxies")
 var slots:Array=[];var coated:Array=[];var offset_hits:=0
 for lod in ["Near","Far"]:
  var mesh:ArrayMesh=g.get_node(lod).mesh;var n:=0;var wrong:=0
  for s:Vector3 in [p.profile.local_socket_a,p.profile.local_socket_b]:
   for dx in [-.005,0.,.005]:
    for dz in [-.004,0.,.004]:n+=int(not line_hit(mesh,s.x+dx,s.z+dz))
   wrong+=int(line_hit(mesh,s.x,s.z-.020))
  slots.append(n);coated.append(wrong);offset_hits+=int(line_hit(mesh,0.,.042))
 ck(slots==[18,18] and coated==[2,2] and offset_hits==2,"both true slot footprints and wrong solid ribs/spine in both mesh LODs")
 var layer=g.get_node("OptionalFootProxy") as StaticBody3D
 ck(layer.get_child(0).shape is BoxShape3D and layer.collision_layer==1 and layer.get_child(0).shape.size.is_equal_approx(Vector3(.538,.035,.538)),"receiver walk proxy unchanged; intentionally covers slots for players")
 ck(p.update_observer(Vector3(2,0,0))==2,"near")
 ck(p.update_observer(Vector3(7.4,0,0))==2 and p.update_observer(Vector3(7.8,0,0))==1 and p.update_observer(Vector3(6.6,0,0))==1 and p.update_observer(Vector3(6.1,0,0))==2,"near-mid two-way hysteresis")
 ck(p.update_observer(Vector3(8,0,0))==1 and p._parts.slice(2).all(func(q):return not q.visible),"middle pool two only")
 ck(p.update_observer(Vector3(14.3,0,0))==1 and p.update_observer(Vector3(15,0,0))==0 and p._parts.all(func(q):return not q.visible),"far hidden")
 var off_t:float=p._clock;p.advance(1.);ck(is_equal_approx(off_t,p._clock),"far clock dormant")
 p.update_observer(Vector3(2,0,0));p.set_reduced(true)
 var static0:Array=[];var still_state:Array=[]
 for i in 5:static0.append(p._parts[i].transform);still_state.append([p._parts[i].visible,flat(p._parts[i].transform),p._mats[i].albedo_color.a])
 p.advance(10.);ck(p._tier==3 and p._parts[0].visible and p._parts[1].visible and not p._parts[2].visible and static0[0]==p._parts[0].transform and static0[1]==p._parts[1].transform,"reduced-motion two still threads, no new particle clock")
 p.set_reduced(false);ck(p._tier==2,"returns to moving profile")
 p.update_observer(Vector3(NAN,0,0));ck(p._tier==0,"invalid camera refuses activity")
 p.update_observer(Vector3(2,0,0))
 var bound_lo:=Vector3(INF,INF,INF);var bound_hi:=Vector3(-INF,-INF,-INF);var max_alpha:=0.;var max_combo:=0.;var countmax:=0;var zeros:=0;var samples:Array=[];var phases:Array=[];var ids:Array=[]
 for a in p._parts:ids.append(a.get_instance_id())
 for f in range(605):
  p.advance(1./60);var sum_trans:=1.;var vis:=0;var state:Array=[]
  for i in 5:
   var part:MeshInstance3D=p._parts[i];var alpha:float=p._mats[i].albedo_color.a if part.visible else 0.
   if f%6==0:state.append([part.visible,flat(part.transform),alpha])
   if not part.visible:continue
   var cb:AABB=part.transform*part.mesh.get_aabb();bound_lo=bound_lo.min(cb.position);bound_hi=bound_hi.max(cb.end);max_alpha=maxf(max_alpha,alpha);sum_trans*=1.-alpha;vis+=1
  max_combo=maxf(max_combo,1.-sum_trans);countmax=maxi(countmax,vis);zeros+=int(vis==0)
  if f%6==0:samples.append({"at_s":p._clock,"parts":state})
  if f in [0,60,120,300,600]:phases.append([f,vis])
 var stable_ids:=true
 for i in 5:stable_ids=stable_ids and p._parts[i].get_instance_id()==ids[i]
 ck(stable_ids and countmax==5,"bounded stable pool, no node churn in 605 runtime steps")
 ck(max_alpha<=.165001 and max_combo<.49,"actual alpha and deliberately pessimistic all-planes-overlap bound")
 ck(bound_lo.y>=-.0001 and bound_hi.y<.46 and bound_hi.x<.36 and bound_lo.x>-.21 and bound_hi.z<.215 and bound_lo.z>-.14,"all sampled native 3-D bounding extents remain local to pavement")
 ck(p2._clock==0. and p2._parts.all(func(q):return not q.visible),"second instance unaffected")
 var old:float=p._clock;p.advance(NAN);p.advance(-2.);ck(is_equal_approx(old,p._clock),"invalid timesteps rejected")
 var invalid=fx.instantiate();invalid.follow_viewport_camera=false;invalid.profile=invalid.profile.duplicate();invalid.profile.end_distance=3;root.add_child(invalid)
 ck(not invalid._valid and invalid._parts.is_empty(),"invalid profile fails closed with no emitters")
 var missing=fx.instantiate();missing.follow_viewport_camera=false;missing.profile=null;root.add_child(missing);ck(not missing._valid and missing._parts.is_empty(),"null profile safe")
 var live=fx.instantiate();root.add_child(live)
 var camera:=Camera3D.new();root.add_child(camera);camera.global_position=Vector3(.1,1.55,2.9);camera.current=true
 for tick in 70:await process_frame
 var real_near:float=live._clock
 ck(live._tier==2 and real_near>.75 and live._parts.any(func(q):return q.visible),"actual viewport camera + real process messages activate a fresh effect")
 camera.global_position=Vector3(0.,1.55,13.997)
 for tick in 25:await process_frame
 var edge_a:=0.
 for i in 5:
  if live._parts[i].visible:edge_a=maxf(edge_a,live._mats[i].albedo_color.a)
 ck(edge_a<.002,"outer edge transparent before nodes are turned off")
 camera.global_position=Vector3(0,1.55,16.)
 for tick in 20:await process_frame
 var real_far:float=live._clock
 for tick in 30:await process_frame
 ck(live._tier==0 and live._clock==real_far and live._parts.all(func(q):return not q.visible),"offscreen camera leaves allocation dormant over thirty real callbacks")
 camera.global_position=Vector3(0,1.55,2.6);live.set_reduced(true)
 for tick in 25:await process_frame
 var live_still:Transform3D=live._parts[0].transform
 for tick in 25:await process_frame
 ck(live._tier==3 and live._parts[0].visible and live_still==live._parts[0].transform and live._clock==real_far,"real camera keeps faint reduced-motion field stationary")
 live.queue_free();camera.queue_free()
 var ss={"real_viewport_process_callbacks":195,"godot":Engine.get_version_info().string,"asset":"M-STEAM-002","checks":checks,"failures":bad,"mode":"headless GL Compatibility with actual native mesh particle instances; no rendered pixels","fixed_dt_sample_count":605,"profile_shape_triangles":tri,"profile_shape_AABB_m":mins,"base_RGBA_bytes_exact":imp.get_data().size(),"imported_texture_mips":impmips,"max_alpha_at_six_guard_edges_mips_0_to_5":seam_max,"physical_aperture_hits_clear_per_LOD":slots,"wrong_rib_blocked_per_LOD":coated,"max_alpha":max_alpha,"all_overlap_upper_bound_nonpremul":max_combo,"actual_visible_max":countmax,"frames_all_hidden":zeros,"observed_footprint_AABB":[v3(bound_lo),v3(bound_hi)],"example_frames":phases}
 write_out(rootdir+"/native.json",ss)
 if OS.get_environment("FELL_VISUAL_EXPORT")!="":
  write_out(OS.get_environment("FELL_VISUAL_EXPORT")+"/native-states.json",{"frames":samples,"still":still_state,"meshes":meshes,"grate":mesh_dump(g.get_node("Near").mesh,true),"tint_sRGB":v3(Vector3(p.profile.daylight_tint.r,p.profile.daylight_tint.g,p.profile.daylight_tint.b))})
 quit(0 if bad.is_empty() else 1)
