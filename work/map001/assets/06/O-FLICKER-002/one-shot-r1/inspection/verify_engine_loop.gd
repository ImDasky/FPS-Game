extends SceneTree
# Native SceneTree dispatch with the engine's fixed 60fps clock, separate from direct deterministic property calls.
var n=0;var bad=[]
func check(t:bool,s:String):
 n+=1
 if not t:bad.append(s)
func key(k:Key):
 var event=InputEventKey.new();event.physical_keycode=k;event.keycode=k;event.pressed=true
 Input.parse_input_event(event)
 var up=InputEventKey.new();up.physical_keycode=k;up.keycode=k;up.pressed=false
 Input.parse_input_event(up)
func _initialize():call_deferred("go")
func go():
 var res=load(OS.get_environment("SAG_PATH")+"/inspection/real_service_return.tscn");var stage=res.instantiate();root.add_child(stage);await process_frame
 var c=stage.controller;var area=stage.light;var mm=stage.optics[0].material_override;var base=area.light_energy;var em=mm.emission_energy_multiplier;var fill=stage.get_node("ActualServiceRecess/BenchFill");var fi=fill.light_energy;var mask=area.light_cull_mask
 check(not c.active and not c.is_processing(),"material and light stay static before real native input")
 key(KEY_G)
 var rows=[[0.,1.,1.]];var minA=1.;var minB=1.;var started=false;var frames_active=0;var finish_frame=-1;var t=0.
 for i in range(1,1201):
  await process_frame
  var ratio:float=area.light_energy/base;var lens:float=stage.optics[0].material_override.emission_energy_multiplier/em
  if c.active:frames_active+=1;started=true
  if started and not c.active and finish_frame<0:finish_frame=i
  minA=minf(minA,ratio);minB=minf(minB,lens)
  if i==200:key(KEY_G) # second event during the existing interval cannot restart it
  if i%5==0:rows.append([i/60.,ratio,lens])
  if i%150==0:check(is_equal_approx(fill.light_energy,fi) and area.light_cull_mask==mask,"engine and independent fields distinct at frame "+str(i))
 check(started and frames_active>=1118 and frames_active<=1123 and finish_frame>=1119 and finish_frame<=1124,"actual event dispatch naturally expires once at the finite duration, not reset by a second press")
 check(absf(minA-.916)<.00001 and absf(minB-.94288)<.00001,"true visible local state reached both correct source/multiplier minima")
 check(not c.active and not c.is_processing() and c.last_finish=="complete" and stage.optics[0].material_override==mm and is_equal_approx(area.light_energy,base),"after 20s exactly static, not processing or replaying")
 key(KEY_G);await process_frame;await process_frame
 check(c.active,"later explicit G can retrigger");key(KEY_R);await process_frame;await process_frame
 check(not c.active and c.reduced_effects and c.last_finish=="reduced_effects" and stage.optics[0].material_override==mm,"real R key returns to static")
 key(KEY_G);await process_frame;await process_frame;check(not c.active,"G suppressed during reduced mode")
 key(KEY_R);await process_frame;await process_frame;key(KEY_G);await process_frame;await process_frame;key(KEY_ESCAPE);await process_frame;await process_frame
 check(not c.active and not c.reduced_effects and c.last_finish=="static" and stage.optics[0].material_override==mm,"real Escape canceled final run")
 var d={"asset":"O-FLICKER-002","engine":Engine.get_version_info().string,"ticks_after_real_key":1200,"native_clock":"actual native SceneTree _process(delta) dispatched under Godot --fixed-fps 60, not 20 wall seconds or game runtime profiling","samples_t_source_opal":rows,"actual_active_frames":frames_active,"first_static_frame":finish_frame,"actual_area_min":minA,"actual_diffuser_min":minB,"checks":n,"failed":bad,"no_gpu_rendered":true}
 var f=FileAccess.open(OS.get_environment("SAG_LIVE"),FileAccess.WRITE);f.store_string(JSON.stringify(d,"  ")+"\n");f.close();print("SAG_ENGINE ",n," ",frames_active," ",finish_frame," ",bad);stage.free();quit(0 if bad.is_empty() else 1)
