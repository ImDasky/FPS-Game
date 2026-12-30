extends SceneTree
func _initialize(): call_deferred("run")
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var inst=load(folder+"/PF_Bramridge_OpticalTierFloorPeriod.tscn").instantiate()
	var images={};var counts={"Near":{"meshes":0,"surfaces":0,"faces":0,"decoded_array_bytes":0},"Far":{"meshes":0,"surfaces":0,"faces":0,"decoded_array_bytes":0}}
	for node in inst.get_children():
		var tier="Near" if String(node.name).ends_with("Near") else "Far";var j=counts[tier];j["meshes"]+=1;j["surfaces"]+=node.mesh.get_surface_count();var a=node.mesh.surface_get_arrays(0)
		var total=0
		for item in a:
			if item!=null:total+=item.to_byte_array().size()
		j["decoded_array_bytes"]+=total
		j["faces"]+=(a[Mesh.ARRAY_INDEX].size()/3 if a[Mesh.ARRAY_INDEX]!=null and a[Mesh.ARRAY_INDEX].size()>0 else a[Mesh.ARRAY_VERTEX].size()/3)
		for tex in [node.material_override.albedo_texture,node.material_override.normal_texture,node.material_override.roughness_texture,node.material_override.ao_texture]:
			var key=tex.resource_path.get_file()
			if not images.has(key):
				var im=tex.get_image();images[key]={"dimensions":[im.get_width(),im.get_height()],"format":im.get_format(),"image_mip_count_excluding_base":im.get_mipmap_count(),"decoded_image_bytes_including_mips":im.get_data().size(),"is_device_compressed_image":im.is_compressed()}
	var bytes=0
	for im in images.values():bytes+=im.decoded_image_bytes_including_mips
	var report={"engine":Engine.get_version_info().string,"scope":"Cold native headless resource readback, real decoded image mip and mesh array byte counts. These are not measured GPU memory, draw calls, GPU frame time or sampled game scene performance. Height supplier image is an offline build input, not counted as active runtime texture. Existing texture bytes are reused across repeat instances.","distinct_active_image_resources":images.size(),"actual_decoded_image_mip_bytes_including_both_optical_tiers":bytes,"image_resources":images,"mesh_tiers":counts}
	var f=FileAccess.open("res://native_resource_budget.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));print("Actual native resource accounting: ",images.size()," logical textures, ",bytes," decoded bytes; ",counts);inst.free();quit(0 if images.size()==4 and bytes>0 and counts.Near.faces==59006 and counts.Far.faces==11400 else 1)
