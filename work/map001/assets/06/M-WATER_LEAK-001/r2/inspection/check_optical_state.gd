extends SceneTree
var bad:=[];var checks:=0
func ck(ok:bool,s:String):checks+=1;if not ok:bad.append(s);printerr("FAIL "+s)
func _initialize():call_deferred("go")
func go():
 var home:=OS.get_environment("NERIS_HOME")
 var sr:PackedScene=load(home+"/production/PF_URB_Neris_EaveAfterdrop_001.tscn")
 var v2:PackedScene=load(home+"/r2/production/PF_URB_Neris_EaveAfterdrop_001_R2.tscn")
 var o=sr.instantiate();var a=v2.instantiate();var b=v2.instantiate()
 for z in [o,a,b]:z.follow_viewport_camera=false;root.add_child(z);z.set_process(false)
 var p:=Vector3(1.11,1.06,.16);var w:=Vector3(1.11,0,.16)
 for z in [o,a,b]:z.set_wet_pair(p,w,Vector3.UP,true);z.observe(p)
 ck(o.get_child_count()==7 and a.get_child_count()==7 and b.get_child_count()==7,"No duplicated draws in node tree")
 for j in a.get_child_count():
  var x:MeshInstance3D=a.get_child(j);var y:MeshInstance3D=o.get_child(j)
  ck(x.mesh==y.mesh and x.get_aabb()==y.get_aabb() and x.name==y.name,"Same historical mesh object, coordinate extent and role "+str(j))
 var mb:ShaderMaterial=a._bead.material_override;var mr:ShaderMaterial=a._rings[0].material_override
 ck(mb.shader!=mr.shader and a._drops.all(func(x):return x.material_override==mb),"Same one deforming optical interface among 4 beads, separate crests")
 ck(a._rim_materials[0]!=a._rim_materials[1] and a._rim_materials[1]!=b._rim_materials[1],"Private per-actor and per-overlap wave materials")
 var ub:=[];for u:Dictionary in mb.shader.get_shader_uniform_list():ub.append(str(u.name))
 var ur:=[];for u:Dictionary in mr.shader.get_shader_uniform_list():ur.append(str(u.name))
 ck(ub.has("max_bend_px") and ub.has("radius_m") and ub.has("bend_fraction") and ub.has("visibility_weight"),"Godot inspector exposes public calibrated uniforms; engine-controlled screen/depth samplers are not public uniforms")
 ck(not mr.shader.code.contains("hint_screen_texture") and not mr.shader.code.contains("hint_depth_texture") and ur.has("visibility_weight") and mr.render_priority>mb.render_priority,"Over wet transparent source, no opaque-scene redraw for wave")
 ck(mb.shader.code.contains("hint_screen_texture") and mb.shader.code.contains("hint_depth_texture") and mb.shader.code.contains("smoothstep(0.00025,0.0035,dz)") and mb.shader.code.contains("ALBEDO=vec3(0.0)") and not mb.shader.code.contains("light()"),"No milk pigment or independent world light; capped, foreground rejected screen bend")
 var verts:=0
 for mesh:Mesh in [a._bead.mesh,a._drops[0].mesh,a._rings[0].mesh]:
  var aa:=mesh.surface_get_arrays(0);verts+=aa[Mesh.ARRAY_VERTEX].size()
 var diffs:=0;var parts:=0;var max_delta:=0.;var max_weight_error:=0.;var al_bad:=0;var active_counts:=[0,0,0];var overlaps:=0;var partial:=0
 for i in 1110:
  o.advance(1./120.);a.advance(1./120.)
  if a._last_sample!=o._last_sample:diffs+=1
  if a._last_sample.wave.size()==2:overlaps+=1
  for j in 7:
   var x:MeshInstance3D=a.get_child(j);var y:MeshInstance3D=o.get_child(j);var sh:ShaderMaterial=x.material_override;var old:StandardMaterial3D=y.material_override
   if x.visible!=y.visible:diffs+=1
   var td:Transform3D=x.transform;var od:Transform3D=y.transform
   max_delta=maxf(max_delta,td.origin.distance_to(od.origin));for k in 3:max_delta=maxf(max_delta,td.basis[k].distance_to(od.basis[k]))
   if x.visible:
    parts+=1;var wt:=float(sh.get_shader_parameter("visibility_weight"));var ring:=str(x.name).begins_with("TwinnedWave");max_weight_error=maxf(max_weight_error,absf(wt-old.albedo_color.a/(.44 if ring else .63)))
    active_counts[2 if ring else 0 if x==a._bead else 1]+=1
    if wt<-.00001 or wt>1.00001:al_bad+=1
    if ring and wt>0.01 and wt<.99:partial+=1
 ck(diffs==0 and max_delta==0.0 and parts>1000,"Original 7 poses, transforms, visibility, events and native release curve exact across whole cycle")
 ck(max_weight_error<.000001 and al_bad==0 and overlaps>0 and partial>40,"All brightness control envelopes are exact apart from explicit new optics, including overlapping near/far rings")
 a.observe(a._center()+Vector3(6.9,0,0));a.advance(.2);var aa:=float(mb.get_shader_parameter("visibility_weight"));b.observe(p);b.advance(.2);var bb:=float((b._bead.material_override as ShaderMaterial).get_shader_parameter("visibility_weight"))
 ck(aa>.35 and aa<.65 and bb>.999,"One actor fades without leaking material state into other actor")
 a.set_reduced(true)
 ck(a._bead.visible and a._rings.all(func(x):return not x.visible) and a._drops.all(func(x):return not x.visible),"Reduced mode uses one original bead, no new screen-sampling meshes")
 a.clear_pair();ck(a.get_children().all(func(x):return not x.visible),"Unpaired source cannot contribute any scene feedback")
 var report:={"asset":"M-WATER_LEAK-001","revision":"R2 detached shader and 7 native source actors, no native graphics claim","checks":checks,"failures":bad,"actor_steps":1110,"mesh_vertices_3_original_forms":verts,"checked_node_poses":1110*7,"active_part_states":parts,"active_pendant_air_crests":active_counts,"max_transform_component_distance":max_delta,"wrong_visibility_or_event_frames":diffs,"max_original_replayed_alpha_envelope_error":max_weight_error,"partly_damped_wave_frames":partial,"double_wave_frames":overlaps,"shader_native_uniforms_bead":ub,"shader_native_uniforms_crest":ur,"one_actor_fades_other_stays":[aa,bb]}
 var f:=FileAccess.open(OS.get_environment("OPTICS_RECEIPT"),FileAccess.WRITE);f.store_string(JSON.stringify(report,"",false,true));f.close()
 quit(0 if bad.size()==0 else 2)
