extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
	if not b: fails.append(s)
func _initialize():
	call_deferred("run")
func run():
	var fixture=load("res://HumFixture.tscn").instantiate()
	root.add_child(fixture)
	var hum=fixture.get_node("Hum") as AudioStreamPlayer3D
	var stream=hum.stream as AudioStreamWAV
	need(stream!=null,"expected PCM WAV")
	need(stream.mix_rate==48000 and not stream.stereo and stream.format==AudioStreamWAV.FORMAT_16_BITS,"PCM format")
	need(stream.data.size()==1152000 and absf(stream.get_length()-12.0)<.001,"exact duration bytes")
	need(stream.loop_mode==AudioStreamWAV.LOOP_FORWARD and stream.loop_begin==0 and stream.loop_end==576000,"exact native loop frame interval")
	need(not hum.autoplay and is_equal_approx(hum.max_distance,12.0) and is_equal_approx(hum.unit_size,1.0),"local spatial defaults")
	var wrong=AudioStreamPlayer.new()
	need(not (wrong is AudioStreamPlayer3D),"planted 2D node must fail spatial contract")
	wrong.free()
	# Dummy-driver playback tests event/time logic, not audible sample output or distance attenuation.
	hum.play()
	await create_timer(1.0).timeout
	var first=hum.get_playback_position()
	await create_timer(11.8).timeout
	var wrap=hum.get_playback_position()
	need(hum.playing and first>.20 and first<2.0 and wrap<3.0,"observed one forward wrap on dummy")
	hum.stop()
	need(not hum.playing,"stop")
	print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"driver":AudioServer.get_driver_name(),"mix_rate":stream.mix_rate,"stereo":stream.stereo,"data_bytes":stream.data.size(),"loop":[stream.loop_begin,stream.loop_end],"playhead_pre_seconds":first,"playhead_after_seconds":wrap,"scope":"native PCM data, node and loop callback; no audio-device output/actual attenuation verified"}))
	quit(0 if fails.is_empty() else 1)
