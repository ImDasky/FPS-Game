extends SceneTree
var fails:Array[String]=[]
var cap:AudioEffectCapture
func need(ok:bool,s:String):
 if not ok:fails.append(s)
func _initialize():call_deferred("run")
func meter(seconds:float)->Dictionary:
 cap.clear_buffer();var b=Time.get_ticks_msec();var ss=0.;var count=0;var peak=0.
 while Time.get_ticks_msec()-b<seconds*1000:
  await process_frame
  var k=cap.get_frames_available()
  if k>0:
   var v=cap.get_buffer(k);count+=v.size()
   for x in v:ss+=x.x*x.x+x.y*x.y;peak=maxf(peak,maxf(absf(x.x),absf(x.y)))
 return {"frames":count,"rms":sqrt(ss/maxf(1.,2.*count)),"peak":peak,"drops":cap.get_discarded_frames()}
func played_capture(a: AudioStreamPlayer3D, frames_needed: int)->Dictionary:
 cap.clear_buffer()
 var b=Time.get_ticks_msec();var ss=0.;var count=0;var peak=0.
 a.play(0.)
 while count<frames_needed and Time.get_ticks_msec()-b<3500:
  await process_frame
  var k=mini(cap.get_frames_available(),frames_needed-count)
  if k>0:
   var v=cap.get_buffer(k);count+=v.size()
   for x in v:ss+=x.x*x.x+x.y*x.y;peak=maxf(peak,maxf(absf(x.x),absf(x.y)))
 return {"frames":count,"rms":sqrt(ss/maxf(1.,2.*count)),"peak":peak,"drops":cap.get_discarded_frames()}
func run():
 root.audio_listener_enable_3d=true
 var n=load("res://PlateFlutterFixture.tscn").instantiate();root.add_child(n);await process_frame
 var a=n.get_node("PlateFlutter") as AudioStreamPlayer3D;var l=n.get_node("Listener") as AudioListener3D;l.make_current()
 var s=a.stream as AudioStreamWAV;var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(s.data);var digest=h.finish().hex_encode()
 need(root.get_camera_3d()!=null and l.is_current() and not a.autoplay and a.max_polyphony==1 and a.attenuation_model==AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE and is_equal_approx(a.unit_size,1.) and a.max_distance==8. and is_equal_approx(a.volume_db,-6.),"actual listener/one-shot ownership")
 need(s.format==AudioStreamWAV.FORMAT_16_BITS and not s.stereo and s.mix_rate==48000 and s.data.size()==86400 and digest=="b717980760262241a2c63cfef18fdc980108948e9f3c4e1977a94680ba41ec07" and s.loop_mode==AudioStreamWAV.LOOP_DISABLED and absf(s.get_length()-0.9)<.001,"exact disabled-loop native PCM")
 AudioServer.add_bus();var idx=AudioServer.bus_count-1;AudioServer.set_bus_name(idx,&"PlateFlutterFixtureOnly");a.bus=&"PlateFlutterFixtureOnly";cap=AudioEffectCapture.new();cap.buffer_length=3.;AudioServer.add_bus_effect(idx,cap)
 var events=[];a.finished.connect(func():events.append({"ms":Time.get_ticks_msec(),"playing":a.playing}))
 var drows=[]
 for d in [1.,4.,10.]:
  l.position.x=d;drows.append(await played_capture(a,ceili((s.get_length()+0.30)*AudioServer.get_mix_rate())));a.stop();await create_timer(.22).timeout
 need(drows[0].rms>.0001 and drows[0].rms>drows[1].rms and drows[1].rms>drows[2].rms and drows[2].rms<drows[0].rms*.025,"actual one-shot distance rolloff")
 var prior=a.attenuation_model;var dist=a.max_distance;a.attenuation_model=AudioStreamPlayer3D.ATTENUATION_DISABLED;a.max_distance=0.;var wrong=[]
 for d in [1.,10.]:
  l.position.x=d;wrong.append(await played_capture(a,ceili((s.get_length()+0.30)*AudioServer.get_mix_rate())));a.stop();await create_timer(.22).timeout
 need(drows[0].frames==drows[1].frames and drows[0].frames==drows[2].frames and drows[0].frames==wrong[0].frames and drows[0].frames==wrong[1].frames and drows[0].frames==ceili((s.get_length()+0.30)*AudioServer.get_mix_rate()),"matched full-voice frame count for all five distance samples")
 need(wrong[0].rms>.0001 and wrong[1].rms>wrong[0].rms*.65,"wrong disabled distance audible")
 a.attenuation_model=prior;a.max_distance=dist;l.position.x=1.;a.stop();await create_timer(.55).timeout;events.clear();var initial=await meter(.35);need(initial.frames>0 and initial.rms<.00001 and not a.playing,"initial stopped silence");var start=Time.get_ticks_msec();a.play(0.);var posmax=0.;var peak=0.;var total=0
 while events.is_empty() and Time.get_ticks_msec()-start<4000:
  await process_frame
  posmax=maxf(posmax,a.get_playback_position());var k=cap.get_frames_available()
  if k>0:
   var v=cap.get_buffer(k);total+=v.size()
   for x in v:peak=maxf(peak,maxf(absf(x.x),absf(x.y)))
 need(events.size()==1 and not a.playing and posmax>0.68 and peak>.001,"exact natural finish once, actual active positive")
 var finish=events.duplicate(true);var after=await meter(1.1);need(after.frames>0 and after.rms<.00001 and events.size()==1 and not a.playing,"no replay after natural finish")
 var neg=s.duplicate() as AudioStreamWAV;neg.loop_mode=AudioStreamWAV.LOOP_FORWARD;neg.loop_begin=0;neg.loop_end=43200;a.stream=neg;events.clear();a.play();var b=Time.get_ticks_msec();var last=-1.;var loop=[]
 while Time.get_ticks_msec()-b<2250:
  await process_frame
  var pos=a.get_playback_position()
  if last>0.68 and pos<.20:loop=[last,pos]
  last=pos;var k=cap.get_frames_available()
  if k>0:cap.get_buffer(k)
 need(events.is_empty() and a.playing and not loop.is_empty(),"looping negative remains playing and wraps instead of natural finish")
 a.stop();a.stream=s;await create_timer(.25).timeout;var stopped=await meter(.45);need(stopped.rms<.00001 and not a.playing and cap.get_discarded_frames()==0,"clean stopped silence no drops")
 print(JSON.stringify({"pass":fails.is_empty(),"failures":fails,"pcm_sha256":digest,"native_pcm_bytes":s.data.size(),"native_loop":s.loop_mode,"initial":initial,"distance_capture":drows,"wrong_distance":wrong,"actual_finish":finish,"actual_playback_max":posmax,"actual_frames":total,"actual_peak":peak,"after_finish":after,"wrong_loop_wrap":loop,"stopped":stopped,"scope":"detached native Godot Dummy digital nonloop one-shot; no device audition, actual game placement or captured event"}));AudioServer.remove_bus_effect(idx,0);cap=null;n.queue_free();await create_timer(.35).timeout;AudioServer.remove_bus(idx);quit(0 if fails.is_empty() else 1)
