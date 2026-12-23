extends SceneTree
var failures:Array[String]=[]
var capture:AudioEffectCapture
func need(b:bool,s:String):
 if not b and not failures.has(s):failures.append(s)
func _initialize():call_deferred("run")
func meter(seconds:float)->Dictionary:
 capture.clear_buffer();var start=Time.get_ticks_msec();var sum=0.;var peak=0.;var count=0;var signal_frames=0
 while Time.get_ticks_msec()-start<seconds*1000:
  await process_frame
  var n=capture.get_frames_available()
  if n>0:
   var data=capture.get_buffer(n)
   for v in data:
    sum+=v.x*v.x+v.y*v.y;peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
    if maxf(absf(v.x),absf(v.y))>.00001:signal_frames+=1
   count+=data.size()
 return {"frames":count,"signal_frames":signal_frames,"rms":sqrt(sum/maxf(1.,2.*count)),"peak":peak,"discarded":capture.get_discarded_frames()}
func sample_arm(w:AudioStreamPlayer3D,l:AudioListener3D,d:float,from_time:float,window:float)->Dictionary:
 l.position.x=d;await create_timer(.15).timeout;w.play(from_time)
 var result=await meter(window);w.stop();await create_timer(.25).timeout
 return result
func run():
 root.audio_listener_enable_3d=true
 var n=load("res://DecorativeCrackleFixture.tscn").instantiate();root.add_child(n);await process_frame
 var w=n.get_node("DecorativeCrackle") as AudioStreamPlayer3D;var l=n.get_node("Listener") as AudioListener3D;l.make_current()
 need(root.get_camera_3d()!=null and root.audio_listener_enable_3d and l.is_current(),"actual active camera/listener")
 var s=w.stream as AudioStreamWAV
 need(s!=null and not s.stereo and s.mix_rate==48000 and s.loop_mode==AudioStreamWAV.LOOP_FORWARD and s.loop_end==960000 and s.loop_begin==0 and absf(s.get_length()-20.)<.001,"exact native loop/rate/duration")
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(s.data);var digest=h.finish().hex_encode()
 need(s.format==AudioStreamWAV.FORMAT_16_BITS and s.data.size()==1920000 and digest=="e534bdd4dc2850caf2f234de8bee1ee27c6bae81310435fc054032194c517f49","exact native PCM16 payload")
 need(not w.autoplay and not w.playing and w.attenuation_model==AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE and is_equal_approx(w.unit_size,1.2) and w.max_distance==9.0 and is_equal_approx(w.volume_db,-6.),"explicit local muted-until-play sparse emitter")
 AudioServer.add_bus();var idx=AudioServer.bus_count-1;AudioServer.set_bus_name(idx,&"DecorativeCrackleFixtureOnly");w.bus=&"DecorativeCrackleFixtureOnly";capture=AudioEffectCapture.new();capture.buffer_length=2.;AudioServer.add_bus_effect(idx,capture)
 var initial=await meter(.20);need(initial.frames>0 and initial.rms<.00001,"actual initial disabled silence")
 var rows=[]
 # Actual first five-grain cluster is .82--1.078125 seconds. Start before it and record the cluster.
 for d in [1.2,4.,8.,12.]:rows.append(await sample_arm(w,l,d,.68,.55))
 need(rows[0].signal_frames>0 and rows[0].rms>.000001,"actual first five-grain cluster digital positive")
 need(rows[0].rms>rows[1].rms and rows[1].rms>rows[2].rms and rows[2].rms>rows[3].rms,"actual localized sparse event attenuation")
 need(rows[3].rms<rows[0].rms*.025,"actual beyond 9m near silence")
 var gap=await sample_arm(w,l,1.2,1.20,.50)
 need(gap.frames>0 and gap.signal_frames==0 and gap.rms<.00001,"actual native silence inside authored intended gap (not absence of frames)")
 var prior=w.attenuation_model;var dist=w.max_distance;w.attenuation_model=AudioStreamPlayer3D.ATTENUATION_DISABLED;w.max_distance=0.;var wrong=[]
 for d in [1.2,12.]:wrong.append(await sample_arm(w,l,d,.68,.55))
 need(wrong[0].rms>0 and wrong[1].rms>wrong[0].rms*.65,"actual wrong disabled distance retains event")
 w.attenuation_model=prior;w.max_distance=dist;l.position.x=1.2;capture.clear_buffer();w.play(0.)
 var start=Time.get_ticks_msec();var last=-1.;var wrap=[];var peak=0.;var frames=0;var signal_frames=0;var quiet_frames=0
 while Time.get_ticks_msec()-start<23000:
  await process_frame
  var pos=w.get_playback_position();if last>19. and pos<1.:wrap=[last,pos]
  last=pos;var k=capture.get_frames_available()
  if k>0:
   var a=capture.get_buffer(k);frames+=a.size()
   for v in a:
    var m=maxf(absf(v.x),absf(v.y));peak=maxf(peak,m)
    if m>.00001:signal_frames+=1
    else:quiet_frames+=1
 need(not wrap.is_empty(),"observed actual 20s loop playhead crossing, not assumed audible seam")
 need(frames>0 and peak>.001 and peak<.5012 and capture.get_discarded_frames()==0,"actual digital headroom and zero drops")
 need(signal_frames>0 and quiet_frames>signal_frames*5,"actual sparse positive and quiet sample evidence")
 w.stop();await create_timer(.35).timeout;var stop=await meter(.45);need(stop.frames>0 and stop.rms<.00001 and not w.playing,"actual stopped silence")
 print(JSON.stringify({"pass":failures.is_empty(),"failures":failures,"pcm_sha256":digest,"native_pcm_bytes":s.data.size(),"native_format":s.format,"initial":initial,"distance_capture":rows,"actual_gap_capture":gap,"wrong_disabled":wrong,"actual_wrap":wrap,"captured_frames":frames,"signal_frames":signal_frames,"quiet_frames":quiet_frames,"peak":peak,"stopped":stop,"scope":"actual detached Godot Dummy local digital sparse intermittent ambience; no device/game/actual fire/combustion/operation model"}))
 AudioServer.remove_bus_effect(idx,0);capture=null;n.queue_free();await create_timer(.35).timeout;AudioServer.remove_bus(idx);quit(0 if failures.is_empty() else 1)
