extends SceneTree
var failures:Array[String]=[]
var capture:AudioEffectCapture
func need(b:bool,s:String):
 if not b:failures.append(s)
func _initialize():call_deferred("run")
func meter(seconds:float)->Dictionary:
 capture.clear_buffer();var start=Time.get_ticks_msec();var sum=0.;var peak=0.;var count=0
 while Time.get_ticks_msec()-start<seconds*1000:
  await process_frame
  var n=capture.get_frames_available()
  if n>0:
   var data=capture.get_buffer(n)
   for v in data:sum+=v.x*v.x+v.y*v.y;peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
   count+=data.size()
 return {"frames":count,"rms":sqrt(sum/maxf(1.,2.*count)),"peak":peak,"discarded":capture.get_discarded_frames()}
func run():
 root.audio_listener_enable_3d=true
 var n=load("res://ElevatedDraftFixture.tscn").instantiate();root.add_child(n);await process_frame
 var w=n.get_node("Draft") as AudioStreamPlayer3D;var l=n.get_node("Listener") as AudioListener3D;l.make_current()
 need(root.get_camera_3d()!=null and root.audio_listener_enable_3d and l.is_current(),"actual active viewport listener")
 var s=w.stream as AudioStreamWAV;need(s!=null and not s.stereo and s.mix_rate==48000 and s.loop_mode==AudioStreamWAV.LOOP_FORWARD and s.loop_end==1344000 and s.loop_begin==0,"exact loop and format")
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(s.data);var digest=h.finish().hex_encode()
 need(s.format==AudioStreamWAV.FORMAT_16_BITS and s.data.size()==2688000 and digest=="af3386887da16081b418e6c79574221e2b64e1d60bb797e71aeefd83c1293c27","exact native PCM16 payload")
 need(not w.autoplay and not w.playing and is_equal_approx(w.unit_size,2.0) and w.max_distance==20.0,"original explicit local role")
 AudioServer.add_bus();var idx=AudioServer.bus_count-1;AudioServer.set_bus_name(idx,&"ElevatedDraftFixtureOnly");w.bus=&"ElevatedDraftFixtureOnly";capture=AudioEffectCapture.new();capture.buffer_length=2.;AudioServer.add_bus_effect(idx,capture)
 var rows=[]
 for d in [2.,6.,14.,24.]:
  l.position.x=d;w.play(18.0);await create_timer(.22).timeout;rows.append(await meter(.35))
 need(rows[0].frames>0 and rows[0].rms>.000001,"actual positive digital elevated alley draft sound")
 need(rows[0].rms>rows[1].rms and rows[1].rms>rows[2].rms and rows[2].rms>rows[3].rms,"actual distance falloff")
 need(rows[3].rms<rows[0].rms*.025,"actual beyond 20m near silence")
 var prior=w.attenuation_model;var dist=w.max_distance;w.attenuation_model=AudioStreamPlayer3D.ATTENUATION_DISABLED;w.max_distance=0.;var wrong=[]
 for d in [2.,24.]:
  l.position.x=d;w.play(18.0);await create_timer(.22).timeout;wrong.append(await meter(.35))
 need(wrong[0].rms>0 and wrong[1].rms>wrong[0].rms*.65,"actual wrong disabled distance remains audible")
 w.attenuation_model=prior;w.max_distance=dist;l.position.x=2.;w.play(0.)
 var start=Time.get_ticks_msec();var last=-1.;var wrap=[];var peak=0.;var frames=0
 while Time.get_ticks_msec()-start<31000:
  await process_frame
  var pos=w.get_playback_position();if last>27. and pos<1.:wrap=[last,pos]
  last=pos;var k=capture.get_frames_available()
  if k>0:
   var a=capture.get_buffer(k);frames+=a.size()
   for v in a:peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
 need(not wrap.is_empty(),"observed actual 28s loop")
 need(frames>0 and peak<.5012 and capture.get_discarded_frames()==0,"digital finite headroom and no drops")
 w.stop();await create_timer(.35).timeout;var stop=await meter(.45);need(stop.frames>0 and stop.rms<.00001 and not w.playing,"stopped actual silence")
 print(JSON.stringify({"pass":failures.is_empty(),"failures":failures,"pcm_sha256":digest,"native_pcm_bytes":s.data.size(),"native_format":s.format,"distance_capture":rows,"wrong_disabled":wrong,"actual_wrap":wrap,"captured_frames":frames,"peak":peak,"stopped":stop,"scope":"actual detached Godot Dummy local digital audio; no device or gameplay host/weather simulation"}));AudioServer.remove_bus_effect(idx,0);capture=null;n.queue_free();await create_timer(.35).timeout;AudioServer.remove_bus(idx);quit(0 if failures.is_empty() else 1)
