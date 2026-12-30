extends SceneTree
func _initialize(): call_deferred("run")
func extract(mesh:Mesh,name:String):
	var arrays=mesh.surface_get_arrays(0)
	var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var i:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var f=FileAccess.open("res://draw/"+name+".vertices",FileAccess.WRITE);f.store_buffer(v.to_byte_array());f.close()
	f=FileAccess.open("res://draw/"+name+".indices",FileAccess.WRITE);f.store_buffer(i.to_byte_array());f.close()
func run():
	var folder=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_absolute(ProjectSettings.globalize_path("res://draw"))
	var inst=load(folder+"/PF_Bramridge_PhysicalQuarryFloorPeriod.tscn").instantiate()
	for n in inst.get_children():extract(n.mesh,String(n.name))
	var flat=PlaneMesh.new();flat.size=Vector2(2.26,2.26);extract(flat,"NativeFlat")
	print("Native draw arrays exported: ",inst.get_child_count()," tiled meshes + 1 flat control, ",Engine.get_version_info().string)
	inst.free()
	quit()
