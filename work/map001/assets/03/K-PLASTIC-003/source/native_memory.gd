extends SceneTree
func _init()->void:call_deferred("run")
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1:quit(2);return
	var mat:StandardMaterial3D=load(args[0]);var refs={};var sum:=0
	for role in ["albedo_texture","normal_texture","roughness_texture"]:
		var tex:Texture2D=mat.get(role);var img:Image=tex.get_image();var x:={"width":img.get_width(),"height":img.get_height(),"native_pixel_format":img.get_format(),"native_readback_bytes_with_mips":img.get_data_size(),"mips_after_base":img.get_mipmap_count(),"native_data_compressed":img.is_compressed()};refs[role]=x;sum+=img.get_data_size()
	var report={"scope":"Concrete native Image data recovered from the three original fields including mips. Shared resource count, not measured renderer allocation or GPU frame time. High-precision authoring height source is not bound to runtime.","engine":Engine.get_version_info().string,"bound_image_fields":refs,"count":3,"sum_native_readback_bytes_with_mips":sum,"gpu_frame_time_ms":null}
	var f=FileAccess.open("user://readback-memory.json",FileAccess.WRITE);f.store_line(JSON.stringify(report,"  "));f.close();print(sum);quit()
