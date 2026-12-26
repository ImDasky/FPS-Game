extends SceneTree
var bad:Array=[];var checks:=0
func ck(v:bool,n:String)->void:
 checks+=1
 if not v:bad.append(n);printerr("Failed: "+n)
func vec(a:Vector3)->Array:return [a.x,a.y,a.z]
func nv(x:MeshInstance3D)->Array:
 var t:=x.transform;return [x.visible,[vec(t.basis.x),vec(t.basis.y),vec(t.basis.z),vec(t.origin)],float((x.material_override as ShaderMaterial).get_shader_parameter("visibility_weight"))*(.44 if str(x.name).begins_with("TwinnedWave") else .63)]
func arr(m:ArrayMesh)->Dictionary:
 var s:=m.surface_get_arrays(0);var p:=[];var n:=[];var uv:=[];var colors:=[]
 for x:Vector3 in s[Mesh.ARRAY_VERTEX]:p.append(vec(x))
 for x:Vector3 in s[Mesh.ARRAY_NORMAL]:n.append(vec(x))
 for x:Vector2 in s[Mesh.ARRAY_TEX_UV]:uv.append([x.x,x.y])
 for x:Color in s[Mesh.ARRAY_COLOR]:colors.append(x.a)
 return {"p":p,"n":n,"ix":Array(s[Mesh.ARRAY_INDEX]),"uv":uv,"alpha":colors}
func write(p:String,j:Variant)->void:
 var f:=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(j,"",false,true));f.close()
func _initialize()->void:call_deferred("run")
func run()->void:
 var src:PackedScene=load(OS.get_environment("NERIS_HOME")+"/r2/production/PF_URB_Neris_EaveAfterdrop_001_R2.tscn")
 var n=src.instantiate();var second=src.instantiate()
 for x in [n,second]:x.follow_viewport_camera=false;root.add_child(x);x.set_process(false)
 ck(n.get_child_count()==7 and not n._wet and n._drops.all(func(z):return not z.visible),"starts dormant with seven finite originals, no autonomous influence")
 ck(n._drops[0].mesh==n._drops[2].mesh and n._rings[0].mesh==second._rings[0].mesh and n._rings[0].material_override!=second._rings[0].material_override and n._rings[0].material_override!=n._rings[1].material_override,"originals shared appropriately; tint/opacity does not leak between actors/overlapping rings")
 var numbers:=[];var geometric:=[];var low:=INF;var high:=-INF;var samples:=[];var decap:=0;var open_center:=INF;var normal_min:=1.;var flat_bad:=0;var true_wrong:=0
 for k in 3:
  var mesh:ArrayMesh=[n._bead.mesh,n._drops[0].mesh,n._rings[0].mesh][k];var ab:=mesh.get_aabb();var s:=mesh.surface_get_arrays(0);var p:PackedVector3Array=s[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=s[Mesh.ARRAY_INDEX];var ns:PackedVector3Array=s[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=s[Mesh.ARRAY_TEX_UV];var al:PackedColorArray=s[Mesh.ARRAY_COLOR];var minimum:=INF;var max_a:=0.;var min_a:=1.
  for j in range(0,ix.size(),3):
   var ia:=ix[j];var ib:=ix[j+1];var ic:=ix[j+2];var cp:=-(p[ib]-p[ia]).cross(p[ic]-p[ia]);minimum=minf(minimum,cp.length())
   var nn:Vector3=(ns[ia]+ns[ib]+ns[ic]).normalized();normal_min=minf(normal_min,nn.dot(cp.normalized()))
  for i in p.size():
   if k==2:
    open_center=minf(open_center,Vector2(p[i].x,p[i].z).length());low=minf(low,p[i].y);high=maxf(high,p[i].y);max_a=maxf(max_a,al[i].a);min_a=minf(min_a,al[i].a)
   if not p[i].is_finite() or not ns[i].is_finite() or absf(ns[i].length()-1.)>.0004 or not uv[i].is_finite():flat_bad+=1
  ck(minimum>1e-11 and p.size()>150,"actual finite nondegenerate detailed native shape "+str(k))
  if k==2:ck(max_a>.99 and min_a<.001,"inner and outer rim feather encoded on genuine mesh")
  numbers.append(ix.size()/3);geometric.append(arr(mesh))
 ck(flat_bad==0 and normal_min>.72,"decoded normal and UV validity and all outward wound solids/relief "+str(normal_min))
 ck(open_center>.018 and high-low>.00105 and high-low<.0018,"annular gap and real crest/secondary relief without a flat displacement sprite")
 var world_src:=Vector3(1.11,1.06,.16);var wet:=Vector3(1.11,0.,.16)
 ck(not n.set_wet_pair(world_src,wet,Vector3.UP,false) and not n.observe(wet),"a dry receiver cannot make a puddle")
 for q:Vector3 in [wet+Vector3(.009,0,0),world_src+Vector3.DOWN*.29,world_src+Vector3.DOWN*2.51,Vector3(NAN,0,0)]:ck(not n.set_wet_pair(world_src,q,Vector3.UP,true),"refused out-of-spec receiver "+str(q))
 ck(not n.set_wet_pair(world_src,wet,Vector3(1,1,0).normalized(),true),"refuse steep receiver no ungrounded rings")
 ck(not n.set_wet_pair(world_src,wet,Vector3.ZERO,true),"refuse zero ground normal")
 n.scale=Vector3(1.02,1,1);ck(not n.set_wet_pair(world_src,wet,Vector3.UP,true),"nonmetric transform rejected");n.scale=Vector3.ONE
 n.rotate_x(.05);ck(not n.set_wet_pair(world_src,wet,Vector3.UP,true),"tilted local −Y cannot invent sideways gravity");n.rotation=Vector3.ZERO
 var sloped:=Vector3(.08,.996,0.).normalized();ck(n.set_wet_pair(world_src,wet+Vector3(.004,0,0),sloped,true) and absf(n._receiver.x-world_src.x)<.000001 and absf(n._receiver.y-.004*sloped.x/sloped.y)<.000002,"actual projected impact vs near marker on shallow plane, no lateral jump")
 ck(n.set_wet_pair(world_src,wet,Vector3.UP,true) and second.set_wet_pair(world_src,wet,Vector3.UP,true),"independent valid 1.06m receivers")
 ck(not n._near and n._last_sample.air.is_empty(),"wet alone does not start in unseen area")
 n.observe(world_src);second.observe(wet)
 var fall:float=sqrt(2.*(1.06-.0057-.0039)/9.807)
 ck(absf(n._fall_s-fall)<.0000002,"actual ballistic duration pinned to hitting lower bead, not just origin")
 var ids:=[]
 for x:Node in n.get_children():ids.append(x.get_instance_id())
 var bez:=0;var air:=0;var wave:=0;var double_air:=0;var double_wave:=0;var max_trajectory_err:=0.;var max_wave_normal_err:=0.;var first:=0.;var maxR:=0.;var minR:=1000.;var skin_over:=0.;var lo_y:=INF;var max_diff:=0.;var bad_ring_mesh:=0;var groups={};var frames:=[];var ring_events={};var timed=[]
 for j in range(1110):
  n.advance(1./120)
  if j%4==3:second.advance(1./30);max_diff=maxf(max_diff,absf(n._clock-second._clock))
  double_air+=int(n._last_sample.air.size()>=2);double_wave+=int(n._last_sample.wave.size()>=2)
  if n._bead.visible:bez+=1
  for z:Array in n._last_sample.air:
   air+=1;var slot:int=int(z[0])%3;var pp:Vector3=n._drops[slot].position;lo_y=minf(lo_y,pp.y-.00390)
   var expect:float=world_src.y-.0057-.5*9.807*float(z[1])*float(z[1]);max_trajectory_err=maxf(max_trajectory_err,absf(pp.y-expect));skin_over+=int(pp.y-.00390<-.000002)
  for z:Array in n._last_sample.wave:
   var slot:int=int(z[0])%3;var ring:MeshInstance3D=n._rings[slot];wave+=1;ring_events[int(z[0])]=true
   var radius:=.04*float(z[2]);minR=minf(minR,radius);maxR=maxf(maxR,radius)
   max_wave_normal_err=maxf(max_wave_normal_err,ring.transform.basis.y.normalized().distance_to(Vector3.UP))
   if ring.position.y<.00012 or ring.position.y>.00021 or absf(ring.position.x-world_src.x)>.000001:bad_ring_mesh+=1
  if j%3==0:
   var v:=[nv(n._bead)]
   for x in n._drops:v.append(nv(x))
   for x in n._rings:v.append(nv(x))
   frames.append({"at":n._clock,"parts":v})
  if j in [1,24,55,68,101,330,500]:timed.append([n._clock,n._last_sample])
 ck(bez>260 and air>350 and wave>430 and double_air>0 and double_wave>0 and ring_events.size()==7,"real growing/drop/doublet/impact states during whole original sequence "+str([bez,air,wave,double_air,double_wave]))
 ck(max_trajectory_err<.0000003 and skin_over==0 and lo_y>-.000001,"freefall matches metric gravity, no visible bead below receiver")
 ck(bad_ring_mesh==0 and max_wave_normal_err<.0001 and minR>.003 and maxR>.04 and maxR<.044,"directional, bounded, expanding real rings")
 # A periodic wrap at exactly 9.25 may present as epsilon vs cycle-epsilon in
 # different step sizes; compare angular phase instead of reporting a false gap.
 # 1110 is 277 complete 30-Hz frames plus 1/60 s. Compare every
 # common sample during those first 277 frames, then evaluate the genuine
 # partial final step to compare the same 9.25-second endpoint.
 second.advance(2./120.)
 var phase:=absf(angle_difference(n._clock/9.25*TAU,second._clock/9.25*TAU))*9.25/TAU
 ck(phase<.000001 and minf(max_diff,absf(max_diff-9.25))<.000001,"same phase under 120 and 30Hz clocks")
 for j in n.get_child_count():ck(ids[j]==n.get_child(j).get_instance_id(),"all mesh allocations remain fixed "+str(j))
 n.set_reduced(true);var before:float=n._clock;n.advance(1.1);ck(n._clock==before and n._bead.visible and n._last_sample.air.is_empty() and n._last_sample.wave.is_empty(),"reduced motion uses only one rooted static bead")
 n.set_reduced(false);var center:=n._center() as Vector3;n.observe(center+Vector3(7.605,0,0));ck(n._near and n._last_sample.air.is_empty() and n._last_sample.wave.is_empty() and not n._bead.visible,"fully faded before outward visibility switch")
 n.observe(center+Vector3(8.63,0,0));var stopped:float=n._clock;n.advance(22.);ck(not n._near and n._clock==stopped,"distant node clock and geometry dormant")
 n.observe(center+Vector3(8,0,0));ck(not n._near,"hysteresis prevents repeatedly entering");n.observe(center+Vector3(7.5,0,0));ck(n._near,"reenters near range")
 n.advance(-1.);n.advance(NAN);ck(n._clock==stopped,"invalid deltas do not poison state")
 n.clear_pair();ck(n._drops.all(func(x):return not x.visible) and not n._bead.visible,"clearing detaches all visible state")
 var live=src.instantiate();root.add_child(live);var ca:=Camera3D.new();root.add_child(ca);ca.current=true;ca.global_position=Vector3(.15,1.55,1.6);live.set_wet_pair(world_src,wet,Vector3.UP,true)
 for i in 85:await process_frame
 ck(live._near and live._clock>.8,"real viewport and fixed callbacks run native effect")
 ca.global_position=Vector3(1,1,17)
 for i in 25:await process_frame
 var end:float=live._clock
 for i in 23:await process_frame
 ck(not live._near and live._clock==end,"real camera leaves all source work dormant")
 var q:={"asset":"M-WATER_LEAK-001","host":"Godot 4.8 native CPU data; no device background refraction/photometry/graphics claim","checks":checks,"failures":bad,"triangles_pendant_falling_wave":numbers,"smallest_face_to_shading_normal_dot":normal_min,"ripple_empty_inner_radius_m":open_center,"ripple_actual_physical_relief_m":high-low,"source_to_receiver_span_m":1.06,"actual_drop_duration_s":fall,"duration_of_native_study_s":9.25,"native_gauntlet_steps":1110,"real_camera_callbacks":133,"visible_states_gather_air_wave":[bez,air,wave],"two_air_overlap_steps":double_air,"two_wave_overlap_steps":double_wave,"native_freefall_max_y_error_m":max_trajectory_err,"minimum_bottom_visible_above_ground_m":lo_y,"range_of_centre_crest_radii_m":[minR,maxR],"common_samples_30_120hz_max_error_s":max_diff,"common_pairs":277,"final_partial_30hz_step_s":2./120.,"30_120hz_clock_residual_s":phase,"detached_pose_snapshots":frames.size()}
 write(OS.get_environment("NERIS_RECEIPT"),q)
 var vis:=OS.get_environment("NERIS_EXPORT");if vis!="":write(vis+"/native-drops.json",{"shapes":geometric,"frames":frames,"eye_plane_y":1.55,"snapshot_fps":40,"source_world":vec(world_src),"receiver_world":vec(wet),"case":"Native 120Hz trajectory sampled every third step for source observation."})
 live.queue_free();ca.queue_free();quit(0 if bad.is_empty() else 1)
