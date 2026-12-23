extends SceneTree
var failures:Array[String]=[]
var capture:AudioEffectCapture
func need(b:bool,s:String):
 if not b and not failures.has(s):failures.append(s)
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
 var n=load("res://GentleTrickleFixture.tscn").instantiate();root.add_child(n);await process_frame
 var w=n.get_node("GentleTrickle") as AudioStreamPlayer3D;var l=n.get_node("Listener") as AudioListener3D;l.make_current()
 need(root.get_camera_3d()!=null and root.audio_listener_enable_3d and l.is_current(),"actual active camera/listener")
 var s=w.stream as AudioStreamWAV
 need(s!=null and not s.stereo and s.mix_rate==48000 and s.loop_mode==AudioStreamWAV.LOOP_FORWARD and s.loop_end==1152000 and s.loop_begin==0 and absf(s.get_length()-24.)<.001,"exact loop/rate/duration")
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(s.data);var digest=h.finish().hex_encode()
 need(s.format==AudioStreamWAV.FORMAT_16_BITS and s.data.size()==2304000 and digest=="fb6cad233f0794f0dd7b27812c35515e747db7c9eb4f8120baaf0493290ae430","exact native PCM16 data")
 need(not w.autoplay and not w.playing and w.attenuation_model==AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE and is_equal_approx(w.unit_size,1.2) and w.max_distance==9.0 and is_equal_approx(w.volume_db,-6.),"explicit local muted-until-play role")
 AudioServer.add_bus();var idx=AudioServer.bus_count-1;AudioServer.set_bus_name(idx,&"GentleTrickleFixtureOnly");w.bus=&"GentleTrickleFixtureOnly";capture=AudioEffectCapture.new();capture.buffer_length=2.;AudioServer.add_bus_effect(idx,capture)
 var initial=await meter(.25);need(initial.frames>0 and initial.rms<.00001,"default stopped actual silence")
 var rows=[]
 for d in [1.2,4.,8.,12.]:
  l.position.x=d;w.play(4.5);await create_timer(.22).timeout;rows.append(await meter(.35));w.stop();await create_timer(.22).timeout
 need(rows[0].frames>0 and rows[0].rms>.000001,"actual local gentle trickle digital signal")
 need(rows[0].rms>rows[1].rms and rows[1].rms>rows[2].rms and rows[2].rms>rows[3].rms,"actual distance rolloff")
 need(rows[3].rms<rows[0].rms*.025,"actual outside 9m near silence")
 var prior=w.attenuation_model;var dist=w.max_distance;w.attenuation_model=AudioStreamPlayer3D.ATTENUATION_DISABLED;w.max_distance=0.;var wrong=[]
 for d in [1.2,12.]:
  l.position.x=d;w.play(4.5);await create_timer(.22).timeout;wrong.append(await meter(.35));w.stop();await create_timer(.22).timeout
 need(wrong[0].rms>0 and wrong[1].rms>wrong[0].rms*.65,"actual wrong disabled distance remains audible")
 w.attenuation_model=prior;w.max_distance=dist;l.position.x=1.2;capture.clear_buffer();w.play(0.)
 var start=Time.get_ticks_msec();var last=-1.;var wrap=[];var peak=0.;var frames=0
 while Time.get_ticks_msec()-start<27000:
  await process_frame
  var pos=w.get_playback_position();if last>23. and pos<1.:wrap=[last,pos]
  last=pos;var k=capture.get_frames_available()
  if k>0:
   var a=capture.get_buffer(k);frames+=a.size()
   for v in a:peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
 need(not wrap.is_empty(),"observed actual 24s loop")
 need(frames>0 and peak>.00001 and peak<.5012 and capture.get_discarded_frames()==0,"actual digital headroom and no drops")
 w.stop();await create_timer(.35).timeout;var stop=await meter(.45);need(stop.frames>0 and stop.rms<.00001 and not w.playing,"actual stopped silence")
 print(JSON.stringify({"pass":failures.is_empty(),"failures":failures,"pcm_sha256":digest,"native_pcm_bytes":s.data.size(),"native_format":s.format,"initial":initial,"distance_capture":rows,"wrong_disabled":wrong,"actual_wrap":wrap,"captured_frames":frames,"peak":peak,"stopped":stop,"scope":"actual detached Godot Dummy local digital audio; no device/game/fluid/drain or equipment model"}))
 AudioServer.remove_bus_effect(idx,0);capture=null;n.queue_free();await create_timer(.35).timeout;AudioServer.remove_bus(idx);quit(0 if failures.is_empty() else 1)
