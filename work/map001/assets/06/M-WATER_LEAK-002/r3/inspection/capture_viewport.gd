extends SceneTree
# Run only inside the actual prepared game project with its registered original A-WALL-006 references.
# -- <res://original/receiver.tscn> <res://.../r3/production/PF_URB_RillwellTransmissionSeep_002.tscn> <writable output directory>
func _init():call_deferred("capture")
func capture():
	var args=OS.get_cmdline_user_args()
	if args.size()!=3 or DisplayServer.get_name()=="headless":
		push_error("A real Godot graphics viewport and the actual prepared project receiver are required; no surrogate screenshots generated.");quit(2);return
	var recv=load(args[0]) as PackedScene;var eff=load(args[1]) as PackedScene
	if not recv or not eff:push_error("Actual receiver/prefab could not be loaded.");quit(2);return
	if DirAccess.make_dir_recursive_absolute(args[2])!=OK:quit(2);return
	var node=Node3D.new();root.add_child(node)
	node.add_child(recv.instantiate());var effect=eff.instantiate();node.add_child(effect)
	var sky=Sky.new();sky.sky_material=ProceduralSkyMaterial.new();var en=Environment.new();en.background_mode=Environment.BG_SKY;en.sky=sky;en.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
	var world=WorldEnvironment.new();world.environment=en;node.add_child(world)
	var sun=DirectionalLight3D.new();sun.light_energy=2.4;sun.light_color=Color(1.,.926,.822);sun.shadow_enabled=true;node.add_child(sun);sun.look_at(Vector3(-.521,-.464,-.67),Vector3.UP)
	var cam=Camera3D.new();cam.near=.015;cam.far=50.;node.add_child(cam);cam.current=true
	root.size=Vector2i(816,480);var snap=[]
	for pair in [["eye",Vector3(1.82,1.62,.93),Vector3(1.59,1.37,.24),31.5],["grazing",Vector3(1.88,1.455,.555),Vector3(1.604,1.363,.265),46.]]:
		cam.position=pair[1];cam.look_at(pair[2],Vector3.UP);cam.fov=rad_to_deg(2.*atan((36.*480./816.)/(2.*pair[3])))
		for phase in [-1.,.48,.58,.68,.76,.83]:
			effect.effect_enabled=phase>=0
			if phase>=0:effect.freeze_at(phase)
			for j in 4:await process_frame
			await RenderingServer.frame_post_draw
			var im=root.get_texture().get_image()
			if im==null or im.is_empty() or im.get_size()!=Vector2i(816,480):push_error("No real matching framebuffer");quit(2);return
			var name="%s-%03d-native.png"%[pair[0],int(round(phase*100))]
			if im.save_png(args[2].path_join(name))!=OK:quit(3);return
			snap.append({"actual_Godot_image":name,"phase":phase,"effect_enabled":phase>=0,"position_native_m":[cam.position.x,cam.position.y,cam.position.z],"vertical_fov":cam.fov})
	var f=FileAccess.open(args[2].path_join("viewport-test.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"real_display":DisplayServer.get_name(),"driver":RenderingServer.get_current_rendering_driver_name(),"device":RenderingServer.get_video_adapter_name(),"receiver":args[0],"effect":args[1],"snapshots":snap},"  ")+"\n");f.close();quit()
