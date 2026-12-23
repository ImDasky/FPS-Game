extends SceneTree
var failures:Array[String]=[]
var target:Node3D
var capture:AudioEffectCapture
var prior=[-1.,-1.,-1.]
var wraps=[[],[],[]]
func need(b:bool,s:String):
 if not b:failures.append(s)
func _initialize():call_deferred("run")
func observe():
 if not is_instance_valid(target):return
 var ps=[target.get_node("Hum"),target.get_node("Outdoor"),target.get_node("Interior")]
 var end=[12.,32.,24.]
 for i in range(3):
  if ps[i].playing:
   var v=ps[i].get_playback_position()
   if prior[i]>end[i]-1 and v<1.0:wraps[i].append([prior[i],v])
   prior[i]=v
func meter(seconds:float,track:bool=true)->Dictionary:
 capture.clear_buffer();var start=Time.get_ticks_msec();var sum=0.;var peak=0.;var count=0
 while Time.get_ticks_msec()-start<seconds*1000.:
  await process_frame
  if track:observe()
  var n=capture.get_frames_available()
  if n>0:
   var frames=capture.get_buffer(n)
   for v in frames:
    sum+=v.x*v.x+v.y*v.y;peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
   count+=frames.size()
 return {"frames":count,"rms":sqrt(sum/maxf(1.,2.*count)),"peak":peak,"discarded":capture.get_discarded_frames()}
func mute(n:StringName,b:bool):AudioServer.set_bus_mute(AudioServer.get_bus_index(n),b)
func run():
 root.audio_listener_enable_3d=true
 target=load("res://AmbienceReceiving.tscn").instantiate();root.add_child(target);await process_frame
 need(root.get_camera_3d()!=null and root.audio_listener_enable_3d,"active Camera3D and enabled 3D listener viewport")
 var ps=[target.get_node("Hum"),target.get_node("Outdoor"),target.get_node("Interior")]
 var ends=[576000,1536000,1152000]
 for i in range(3):
  var wav=ps[i].stream as AudioStreamWAV
  need(wav!=null and wav.mix_rate==48000 and wav.loop_mode==AudioStreamWAV.LOOP_FORWARD and wav.loop_begin==0 and wav.loop_end==ends[i],"exact loop/data endpoint "+str(i));need(wav.stereo==(i!=0),"actual channel count "+str(i));var wrong=wav.duplicate() as AudioStreamWAV;wrong.loop_end-=1;need(wrong.loop_end!=ends[i],"wrong end rejected "+str(i))
 need(not target.activate_local(false,0.),"server/no local owner rejects");need(not ps[0].playing and not ps[1].playing and not ps[2].playing,"non-owner never plays")
 var idx=AudioServer.get_bus_index(&"Map001Ambience");capture=AudioEffectCapture.new();capture.buffer_length=2.;AudioServer.add_bus_effect(idx,capture)
 need(target.activate_local(true,0.),"local owner starts")
 need(target.get_node("Listener").is_current(),"actual current local listener")
 mute(&"Map001Outdoor",true);mute(&"Map001Interior",true)
 var distances=[]
 for d in [1.,4.,8.,15.]:
  target.get_node("Listener").position.x=d;await create_timer(.25).timeout;var a=await meter(.40);distances.append(a)
 var observed_signal=distances[0].frames>0 and distances[0].rms>0.000001
 if observed_signal:
  need(distances[0].rms>distances[1].rms and distances[1].rms>distances[2].rms and distances[2].rms>distances[3].rms,"actual spatial monotonic RMS")
  need(distances[3].rms<distances[0].rms*.025,"actual outside authored 12m near-silence")
 # Wrong attenuation control: same stream, same direction, explicitly disabled distance.
 var saved_model=ps[0].attenuation_model;var saved_dist=ps[0].max_distance;ps[0].attenuation_model=AudioStreamPlayer3D.ATTENUATION_DISABLED;ps[0].max_distance=0.;var wrong=[]
 for d in [1.,15.]:
  target.get_node("Listener").position.x=d;await create_timer(.2).timeout;wrong.append(await meter(.35))
 if observed_signal:need(wrong[0].rms>0 and wrong[1].rms>wrong[0].rms*.65,"actual disabled attenuation wrong control retains signal")
 ps[0].attenuation_model=saved_model;ps[0].max_distance=saved_dist;target.get_node("Listener").position.x=1.;mute(&"Map001Utility",true)
 var zones=[]
 for z in [0.,.5,1.]:
  var before=ps[1].get_playback_position();need(target.activate_local(true,z),"idempotent owner");var after=ps[1].get_playback_position();need(absf(after-before)<.2,"no playhead restart");need(absf(target.weights.x+target.weights.y-1)<1e-6,"linear gain sum")
  await create_timer(.25).timeout;zones.append(await meter(.5))
 if observed_signal:
  for a in zones:need(a.frames>0 and a.rms>0.000001,"actual mixed zone signal")
 mute(&"Map001Outdoor",true);mute(&"Map001Interior",true);await create_timer(.3).timeout;var silent=await meter(.5)
 if observed_signal:need(silent.frames>0 and silent.rms<.00001,"actual all-muted silence")
 target.set_zone(.5);mute(&"Map001Utility",false)
 # Directly observe native playback positions through real wall-clock laps; no guessed wrap.
 var mix=await meter(35.)
 for i in range(3):need(not wraps[i].is_empty(),"actual late-to-early loop witness "+str(i))
 target.shutdown();await create_timer(.35).timeout;var stopped=await meter(.5,false);need(not ps[0].playing and not ps[1].playing and not ps[2].playing,"all stop cleanly")
 if observed_signal:need(stopped.frames>0 and stopped.rms<.00001,"stopped digital silence")
 if observed_signal:need(mix.peak<.5012,"mix peak under provisional -6dBFS")
 # No digital samples = explicit nonpass for digital mixer (playback/loop evidence still reported).
 if not observed_signal:need(false,"no actual positive digital AudioEffectCapture frames/samples; mix and attenuation HOLD")
 if observed_signal:need(mix.discarded==0,"actual capture zero discarded frames")
 print(JSON.stringify({"pass":failures.is_empty(),"failures":failures,"spatial_samples":distances,"wrong_distance_control":wrong,"zones":zones,"all_muted":silent,"actual_wrap_pairs":wraps,"mixed_capture":mix,"stopped_capture":stopped,"scope":"detached actual Godot Dummy digital audio capture, if signal; no device audition/map acoustic/network/performance claims"}))
 AudioServer.remove_bus_effect(idx,0);capture=null;target.queue_free();target=null;await create_timer(.35).timeout;ps.clear();quit(0 if failures.is_empty() else 1)
