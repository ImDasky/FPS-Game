extends SceneTree
var fails:Array[String]=[]
var capture:AudioEffectCapture
func need(ok:bool,s:String):
 if not ok and not fails.has(s):fails.append(s)
func _initialize():call_deferred("run")
func meter(seconds:float)->Dictionary:
 capture.clear_buffer();var begin=Time.get_ticks_msec();var l=0.;var r=0.;var cross=0.;var diff=0.;var count=0;var peak=0.
 while Time.get_ticks_msec()-begin<seconds*1000:
  await process_frame
  var n=capture.get_frames_available()
  if n>0:
   var frames=capture.get_buffer(n)
   for v in frames:
    l+=v.x*v.x;r+=v.y*v.y;cross+=v.x*v.y;diff+=(v.x-v.y)*(v.x-v.y);peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
   count+=frames.size()
 return {"frames":count,"rms_l":sqrt(l/maxf(count,1)),"rms_r":sqrt(r/maxf(count,1)),"cross":cross/sqrt(maxf(l*r,1.e-20)),"difference_rms":sqrt(diff/maxf(count,1)),"peak":peak,"drops":capture.get_discarded_frames()}
func gain_arm(a:AudioStreamPlayer,gain_db:float)->Dictionary:
 a.volume_db=gain_db;a.play(6.2);await create_timer(.20).timeout
 var result=await meter(.90);a.stop();await create_timer(.30).timeout
 return result
func run():
 var a=load("res://ResidentialCourtyardBed.tscn").instantiate();root.add_child(a);await process_frame
 var s=a.stream as AudioStreamWAV;var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(s.data);var digest=h.finish().hex_encode()
 need(s.stereo and s.mix_rate==48000 and s.format==AudioStreamWAV.FORMAT_16_BITS and s.data.size()==6144000 and digest=="f71a18650375d62e86ec78b9a10795ba4d527db8d471906d4be94f5719f21cd5","exact native stereo PCM")
 need(s.loop_mode==AudioStreamWAV.LOOP_FORWARD and s.loop_begin==0 and s.loop_end==1536000 and absf(s.get_length()-32.)<.001 and not a.autoplay and not a.playing and a is AudioStreamPlayer and is_equal_approx(a.volume_db,-3.),"exact nonpositional local authored role")
 AudioServer.add_bus();var idx=AudioServer.bus_count-1;AudioServer.set_bus_name(idx,&"ResidentialCourtyardFixtureOnly");a.bus=&"ResidentialCourtyardFixtureOnly";capture=AudioEffectCapture.new();capture.buffer_length=3.;AudioServer.add_bus_effect(idx,capture)
 var initial=await meter(.25);need(initial.frames>0 and initial.rms_l==0 and initial.rms_r==0,"actual disabled-by-default silence")
 var positive=await gain_arm(a,-3.);need(positive.frames>0 and positive.rms_l>.004 and positive.rms_r>.004 and positive.cross>.60 and positive.cross<.96 and positive.difference_rms>.001,"actual independently stereo positive signal")
 var attenuated=await gain_arm(a,-15.);var lr_ratio=attenuated.rms_l/maxf(positive.rms_l,1.e-12);var rr_ratio=attenuated.rms_r/maxf(positive.rms_r,1.e-12)
 need(attenuated.frames>0 and lr_ratio>.15 and lr_ratio<.38 and rr_ratio>.15 and rr_ratio<.38,"actual local volume attenuation of 12dB, not distance")
 var wrong=await gain_arm(a,-80.);need(wrong.frames>0 and wrong.rms_l<.0001 and wrong.rms_r<.0001,"wrong muted stereo rejects audible-strength digital signal")
 a.volume_db=-3.;capture.clear_buffer();a.play(0.);var begin=Time.get_ticks_msec();var last=-1.;var wrap=[];var frames=0;var peak=0.
 while Time.get_ticks_msec()-begin<36000:
  await process_frame
  var pos=a.get_playback_position()
  if last>31. and pos<1.:wrap=[last,pos]
  last=pos;var k=capture.get_frames_available()
  if k>0:
   var data=capture.get_buffer(k);frames+=data.size()
   for v in data:peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
 need(not wrap.is_empty() and frames>0 and peak>.001 and peak<.5012 and capture.get_discarded_frames()==0,"actual 32s wrap, headroom and no drops")
 a.stop();await create_timer(.35).timeout;var stopped=await meter(.5);need(stopped.frames>0 and stopped.rms_l<.00001 and stopped.rms_r<.00001 and not a.playing,"actual stopped stereo silence")
 print(JSON.stringify({"pass":fails.is_empty(),"failures":fails,"pcm_sha256":digest,"native_pcm_bytes":s.data.size(),"native_format":s.format,"initial":initial,"positive_at_minus3db":positive,"attenuated_at_minus15db":attenuated,"actual_gain_ratios":[lr_ratio,rr_ratio],"wrong_muted":wrong,"actual_wrap":wrap,"captured_frames":frames,"peak":peak,"stopped":stopped,"scope":"actual detached Godot Dummy local nonpositional stereo and volume attenuation; no device, actual courtyard/game placement or physical foliage/weather model"}))
 AudioServer.remove_bus_effect(idx,0);capture=null;a.queue_free();await create_timer(.35).timeout;AudioServer.remove_bus(idx);quit(0 if fails.is_empty() else 1)
