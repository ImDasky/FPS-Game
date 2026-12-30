extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var baseline=load(folder+"/PF_Bramridge_PhysicalQuarryFloorPeriod.tscn").instantiate()
	var chosen=load(folder+"/PF_Bramridge_OpticalTierFloorPeriod.tscn").instantiate()
	var a=load(folder+"/MAT_Bramridge_Physical.tres")
	var b=load(folder+"/MAT_Bramridge_FlatFallback.tres")
	var checks=[]
	checks.append({"label":"32 unchanged paired native mesh sections","pass":baseline.get_child_count()==32 and chosen.get_child_count()==32})
	checks.append({"label":"Same albedo/ORM, true original normal only in Far","pass":a.albedo_texture==b.albedo_texture and a.roughness_texture==b.roughness_texture and a.ao_texture==b.ao_texture and a.normal_texture!=b.normal_texture and b.normal_texture.resource_path.ends_with("dirty_tiles_nor_gl_2k.jpg")})
	for parent in baseline.get_children():
		var n=chosen.get_node(NodePath(String(parent.name)))
		checks.append({"label":str(n.name)+": same physical mesh, transform, visibility and marked optical choice","pass":n.mesh==parent.mesh and n.transform==parent.transform and n.visibility_range_begin==parent.visibility_range_begin and n.visibility_range_end==parent.visibility_range_end and parent.material_override==a and n.material_override==(b if String(n.name).ends_with("Far") else a)})
	var passed=0
	for q in checks:
		if q["pass"]:passed+=1
		else:print("FAIL ",q)
	var f=FileAccess.open("res://opticalbind.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"total":checks.size(),"passed":passed,"checks":checks}))
	print("Optical tier binding: ",passed,"/",checks.size())
	chosen.free();baseline.free();quit(0 if passed==checks.size()else 1)
