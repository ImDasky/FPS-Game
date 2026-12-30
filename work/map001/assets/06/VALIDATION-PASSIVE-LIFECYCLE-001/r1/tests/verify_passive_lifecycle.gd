extends SceneTree
## Detached fictional source-only lifecycle and CPU method probe. No native graphics, scene gameplay or real physics.
const BASE="res://work/map001/assets/06/"
const Q=BASE+"M-FLOATING_DUST-005/r1/production/PF_URB_QuaymereCrossingDrift_005.tscn"
const M=BASE+"M-HAZE-002/r2/production/PF_URB_MarshbankCourtInversion_002.tscn"
const B=BASE+"M-WINDBLOWN_LITTER-003/r1/production/PF_URB_BellmarshSnaggedCloth_003.tscn"
var checks:int=0
var fails:Array=[]
var rows:Array=[]
var diagnostic_root:Node3D
func req(t:bool,s:String):
 checks+=1
 if not t:fails.append(s)
func same(a:float,b:float):return abs(a-b)<1e-5
func get_counter()->Dictionary:
 return {"native_object_count":int(Performance.get_monitor(Performance.OBJECT_COUNT)),"native_resource_count":int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),"native_node_count":int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),"native_orphan_node_count":int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),"native_process_static_memory_bytes":int(Performance.get_monitor(Performance.MEMORY_STATIC)),"native_reported_draw_calls_at_headless_frame":int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))}
func unique_mesh(a:Array,name:String)->Dictionary:
 var mesh_ids={};var shader_ids={};var material_ids={};var t0_ids={};var t1_ids={}
 for n in a:
  var m=n.get_node(name) as MeshInstance3D
  mesh_ids[m.mesh.get_instance_id()]=true
  shader_ids[m.material_override.shader.get_instance_id()]=true
  material_ids[m.material_override.get_instance_id()]=true
  if name=="Cloth":
   t0_ids[m.material_override.get_shader_parameter("cloth_albedo").get_instance_id()]=true
   t1_ids[m.material_override.get_shader_parameter("cloth_roughness").get_instance_id()]=true
 return {"unique_mesh_resources":mesh_ids.size(),"unique_shader_resources":shader_ids.size(),"unique_distinct_material_overrides":material_ids.size(),"unique_cloth_albedo_resources":t0_ids.size(),"unique_cloth_roughness_resources":t1_ids.size()}
func instantiate_group(q:PackedScene,m:PackedScene,b:PackedScene,n:int)->Array:
 var groups:Array=[]
 for j in n:
  var a=q.instantiate();var d=m.instantiate();var c=b.instantiate()
  diagnostic_root.add_child(a);diagnostic_root.add_child(d);diagnostic_root.add_child(c)
  groups.append([a,d,c])
 return groups
func dispose_groups(groups:Array):
 for group in groups:
  for n in group:n.queue_free()
 await process_frame;await physics_frame;await process_frame
 for group in groups:
  for n in group:req(not is_instance_valid(n),"queued fixture node actually released")
func _initialize():go.call_deferred()
func go():
 diagnostic_root=Node3D.new();diagnostic_root.name="PassiveLifecycleDetached";root.add_child(diagnostic_root)
 req(DisplayServer.get_name()=="headless","standard headless native source path")
 req(ProjectSettings.get_setting("rendering/renderer/rendering_method")=="gl_compatibility","actual copied pilot config")
 var q=load(Q) as PackedScene;var m=load(M) as PackedScene;var b=load(B) as PackedScene
 req(q!=null and m!=null and b!=null,"all exact original PackedScenes load")
 # Warm original shared resources and cache once, then test real release.
 var warm=instantiate_group(q,m,b,1)
 await physics_frame
 await dispose_groups(warm)
 req(diagnostic_root.get_child_count()==0,"warm-up fixture release")
 var metrics={"warm_native_counters":get_counter()}
 # Eight independent triplets; native actual sharing and mixed lifecycle, not game density.
 for cycle in 2:
  var cohort=instantiate_group(q,m,b,8);await physics_frame
  req(diagnostic_root.get_child_count()==24,"24 actual independent source effect roots")
  var quays:Array=[];var hazes:Array=[];var cloths:Array=[]
  for j in 8:
   var g=cohort[j];quays.append(g[0]);hazes.append(g[1]);cloths.append(g[2])
  var sharing={"Quaymere":unique_mesh(quays,"DensityEnvelope"),"Marshbank":unique_mesh(hazes,"Envelope"),"Bellmarsh":unique_mesh(cloths,"Cloth")}
  for k in sharing:
   var s=sharing[k]
   req(s.unique_mesh_resources==1 and s.unique_shader_resources==1,"eight copies share source mesh/shader "+k)
   req(s.unique_distinct_material_overrides==8,"eight material instances remain separate "+k)
  req(sharing.Bellmarsh.unique_cloth_albedo_resources==1 and sharing.Bellmarsh.unique_cloth_roughness_resources==1,"eight cloth copies share exact texture resources")
  var mode_counts={"native_quaymare_timer_running":0,"native_marshbank_timer_running":0,"cloth_visible_dynamic":0,"cloth_visible_fixed":0,"cloth_hidden_reduced_motion":0}
  for j in 8:
   var a=quays[j];var h=hazes[j];var c=cloths[j]
   req(not a.get_node("DensityEnvelope").visible and h.get_node("Envelope").visible and not c.get_node("Cloth").visible,"original default state preserved in newly instantiated copy")
   a.visual_density=.90+.03*j;a.lifetime_s=.55+.02*j;a.play()
   h.effect_enabled=false;h.extinction_per_m=.040+.002*j;h.lifetime_s=.58+.02*j;h.effect_enabled=true;h.restart_lifetime()
   req(a.get_node("Deadline").time_left>0.0 and h.get_node("Deadline").time_left>0.0,"per-instance positive authored timers")
   mode_counts.native_quaymare_timer_running+=int(not a.get_node("Deadline").is_stopped())
   mode_counts.native_marshbank_timer_running+=int(not h.get_node("Deadline").is_stopped())
   # Four dynamic, two held fixed valid art pose, two local reduced-motion hidden.
   c.visual_duration_s=.55+.03*j
   c.fixed_review_pose=.45 if j in [4,5] else -1.
   c.reduce_motion=j in [6,7]
   c.play()
   var cm=c.get_node("Cloth")
   if j<4:
    req(cm.visible and c.is_processing(),"dynamic copy visible/process")
    mode_counts.cloth_visible_dynamic+=1
   elif j<6:
    req(cm.visible and not c.is_processing(),"fixed copy visible without processing")
    mode_counts.cloth_visible_fixed+=1
   else:
    req(not cm.visible and not c.is_processing(),"reduced copy hidden/no processing")
    mode_counts.cloth_hidden_reduced_motion+=1
   req(same(a.get_node("DensityEnvelope").material_override.get_shader_parameter("density"),.90+.03*j),"eight authored density controls separate")
   req(same(h.get_node("Envelope").material_override.get_shader_parameter("extinction_per_m"),.040+.002*j),"eight authored extinction controls separate")
   req(not a.is_processing() and not h.is_processing(),"depth-based art has no per-node CPU processing")
  req(mode_counts.cloth_visible_dynamic==4 and mode_counts.cloth_visible_fixed==2 and mode_counts.cloth_hidden_reduced_motion==2,"actual mixed processing cohort")
  metrics["cycle_%d_active_native_counters"%cycle]=get_counter()
  await create_timer(.96).timeout
  var expired={"Quaymere":0,"Marshbank":0,"Bellmarsh_dynamic":0,"Bellmarsh_fixed_retained":0,"Bellmarsh_reduced_hidden":0}
  for j in 8:
   var a=quays[j];var h=hazes[j];var c=cloths[j]
   req(not a.effect_enabled and not a.get_node("DensityEnvelope").visible and a.get_node("Deadline").is_stopped(),"actual authored Quaymere one-shot expiry")
   req(not h.effect_enabled and not h.get_node("Envelope").visible and h.get_node("Deadline").is_stopped(),"actual authored Marshbank one-shot expiry")
   expired.Quaymere+=1;expired.Marshbank+=1
   if j<4:
    req(not c.effect_enabled and not c.get_node("Cloth").visible and not c.is_processing(),"actual dynamic cloth expiry")
    expired.Bellmarsh_dynamic+=1
   elif j<6:
    req(c.effect_enabled and c.get_node("Cloth").visible and not c.is_processing(),"authored fixed-review remains without timer/processing")
    expired.Bellmarsh_fixed_retained+=1
   else:
    req(not c.get_node("Cloth").visible and not c.is_processing(),"authored reduced-motion copy remains hidden/no processing")
    expired.Bellmarsh_reduced_hidden+=1
   c.stop()
   req(not c.get_node("Cloth").visible and not c.is_processing(),"explicit local stop of all copy modes")
  await dispose_groups(cohort)
  req(diagnostic_root.get_child_count()==0,"whole source cohort after actual release")
  metrics["cycle_%d_released_native_counters"%cycle]=get_counter()
  rows.append({"cycle":cycle,"actual_source_sharing":sharing,"actual_initial_modes":mode_counts,"actual_observed_expiry":expired,"actual_root_nodes_released":24})
 # Time only explicitly synchronized direct calls through original real Bellmarsh _process method.
 # Host CPU microbench of actual setters/pose math, not automatic frame or renderer timings.
 var perf_instances:Array=[]
 for j in 8:
  var c=b.instantiate();diagnostic_root.add_child(c);c.visual_duration_s=12.;c.play()
  c.set_process(false) # prevents automatic frame callbacks during this controlled direct microbenchmark
  perf_instances.append(c)
 var perf=[]
 for n in [1,4,8]:
  var times=[]
  for repeat in 9:
   for j in n:
    var c=perf_instances[j];c.play();c.set_process(false)
    c.call("_process",.6) # untimed advance into actual positive-opacity authored pose
   # Warm the original API methods and original shared morph once before measured batch.
   for step in 20:
    for j in n:perf_instances[j].call("_process",.0001)
   var start=Time.get_ticks_usec()
   for step in 300:
    for j in n:perf_instances[j].call("_process",.0001)
   var took=Time.get_ticks_usec()-start
   req(took>0,"positive monotonic CPU measurement")
   times.append(took)
  times.sort()
  for j in n:
   var c=perf_instances[j]
   req(c.effect_enabled and c.get_node("Cloth").visible and not c.is_processing(),"manual probe kept automatic CPU processing disabled")
   var t=(.6+.032)/12.
   var expected=c.weights_at(t);var cm=c.get_node("Cloth")
   req(same(cm.get_blend_shape_value(0),expected.x) and same(cm.get_blend_shape_value(1),expected.y),"actual authored native morph weights advanced during direct calls")
   var alpha=cm.material_override.get_shader_parameter("piece_opacity")
   req(alpha>0. and alpha<1. and same(alpha,c.opacity_at(t)),"actual positive fade-range native opacity advanced")
  perf.append({"instances":n,"explicit_native_method_calls_per_batch":n*300,"batch_total_us_sorted":times,"median_batch_total_us":times[4],"median_us_per_method_call":float(times[4])/(n*300.),"scope":"GDScript direct call + actual positive-opacity source pose math and native dummy render parameter setters. No GPU, no frame budget; non-isolated host scheduling."})
 for c in perf_instances:
  c.stop();c.queue_free()
 await process_frame;await physics_frame;await process_frame
 for c in perf_instances:req(not is_instance_valid(c),"timed native fixture node released")
 req(diagnostic_root.get_child_count()==0,"no remaining diagnostic source roots")
 metrics["final_native_counters"]=get_counter()
 var structural={"scope":"Actual repeated large detached native passive art instance lifecycle, source resource sharing, release and two rounds of real authored timers. Not game map, GPU, global renderer, original geometry or new production asset.","godot_version":Engine.get_version_info().string,"display":DisplayServer.get_name(),"source_config":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"checks":checks,"failure_count":fails.size(),"failures":fails,"rows":rows,"all_test_root_children_released":diagnostic_root.get_child_count()==0}
 var record={"structural":structural,"actual_native_process_counters":metrics,"actual_bellmarsh_controlled_cpu_method_cost":perf}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(record,"  ")+"\n");f.close();print("PASSIVE_INSTANCE_LIFECYCLE ",checks," checks ",fails.size()," failures; no retained test nodes");quit(2 if not fails.is_empty() else 0)
