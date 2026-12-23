extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b: fails.append(s)
func _initialize():
 call_deferred("run")
func run():
 var n=load("res://LobbyBed.tscn").instantiate()
 root.add_child(n)
 var s=n.stream as AudioStreamWAV
 need(n is AudioStreamPlayer and not n.autoplay,"nonpositional explicit ownership")
 need(s.stereo and s.mix_rate==48000 and s.format==AudioStreamWAV.FORMAT_16_BITS,"actual stereo 48k PCM")
 need(s.data.size()==4608000 and absf(s.get_length()-24.0)<.001,"exact PCM bytes/duration")
 need(s.loop_mode==AudioStreamWAV.LOOP_FORWARD and s.loop_begin==0 and s.loop_end==1152000,"exact loop")
 var wrong=AudioStreamPlayer3D.new()
 need(not (wrong is AudioStreamPlayer),"planted spatial node wrong")
 wrong.free()
 n.play()
 await create_timer(1.0).timeout
 var start=n.get_playback_position()
 var last=start
 var wrap=-1.0
 var prewrap=-1.0
 var deadline=Time.get_ticks_msec()+55000
 while Time.get_ticks_msec()<deadline and n.playing:
  await create_timer(.25).timeout
  var pos=n.get_playback_position()
  if last>22.0 and pos>=0.0 and pos<2.0 and pos<last:
   prewrap=last
   wrap=pos
   break
  last=pos
 need(n.playing and start>.2 and start<2.0 and prewrap>22.0 and wrap>=0.0,"observed measured forward wrap")
 n.stop()
 await create_timer(.35).timeout
 need(not n.playing,"stop")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"driver":AudioServer.get_driver_name(),"stereo":s.stereo,"mix_rate":s.mix_rate,"data_bytes":s.data.size(),"loop":[s.loop_begin,s.loop_end],"pre":start,"prewrap":prewrap,"after":wrap,"scope":"native PCM node/playhead on Dummy, no audible or game host verification"}))
 n.stream=null
 s=null
 n.free()
 await create_timer(.35).timeout
 await process_frame
 await process_frame
 quit(0 if fails.is_empty() else 1)
