extends SceneTree
func _initialize():call_deferred("execute")
func execute():
	var args=OS.get_cmdline_user_args();var d=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var scene=load("res://imported/precast/F-CONCRETE-002.tscn").instantiate();get_root().add_child(scene)
	var mi=scene.get_node("Near");var m=mi.mesh;var mat=mi.material_override
	var arr=m.surface_get_arrays(0);var vs:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
	var al:Image=mat.albedo_texture.get_image();var ro:Image=mat.roughness_texture.get_image();var no:Image=mat.normal_texture.get_image();var ao:Image=mat.ao_texture.get_image()
	var outrows=[];var errors=0;var failed_flip=0
	for row in d:
		var pos=Vector3(row.center_m[0],row.center_m[1],row.center_m[2]);var nearest:float=INF;var best=Vector2.ZERO
		for i in range(0,ix.size(),3):
			var a=ix[i];var b=ix[i+1];var c=ix[i+2];var center=(vs[a]+vs[b]+vs[c])/3.0
			var delta=(center-pos).length_squared()
			if delta<nearest:nearest=delta;best=(uv[a]+uv[b]+uv[c])/3.0
		var x=clampi(floori(best.x*al.get_width()),0,511);var y=clampi(floori(best.y*al.get_height()),0,511)
		var col=al.get_pixel(x,y);var rough=ro.get_pixel(x,y).r8;var nr=no.get_pixel(x,y);var flip=al.get_pixel(x,511-y)
		var expected=row.source_rgb8
		var e=maxi(absi(col.r8-int(expected[0])),maxi(absi(col.g8-int(expected[1])),absi(col.b8-int(expected[2]))))
		var ef=maxi(absi(flip.r8-int(expected[0])),maxi(absi(flip.g8-int(expected[1])),absi(flip.b8-int(expected[2]))))
		var ne=maxi(absi(nr.r8-int(row.normal_rgb8[0])),absi(nr.g8-int(row.normal_rgb8[1])))
		var passed=nearest<1.0e-12 and e<=3 and absi(rough-int(row.roughness8))<=3 and ne<=3 and absi(ao.get_pixel(x,y).r8 - int(row.ao8))<=3
		if not passed:errors+=1
		if ef>7:failed_flip+=1
		outrows.append({"label":row.label,"center_match_distance_um":sqrt(nearest)*1.0e6,"native_atlas_xy":[x,y],"native_RGB8":[col.r8,col.g8,col.b8],"source_RGB8":expected,"AO_native":ao.get_pixel(x,y).r8,"AO_source":row.ao8,"roughness_native":rough,"roughness_source":row.roughness8,"normal_xy_max_delta_8bit":ne,"mirror_negative_rgb_max_error":ef,"pass":passed})
	var valid=errors==0 and failed_flip>=5
	var info={"asset":"F-CONCRETE-002","method":"actual imported ArrayMesh triangle-centroid UV + real imported Image readback; not rendered pixels","all_pass":valid,"checked":d.size(),"errors":errors,"mirrored_vertical_negative_mismatches":failed_flip,"decoded_atlas_payload_including_mips_bytes":[al.get_data_size(),ro.get_data_size(),no.get_data_size(),ao.get_data_size()],"native_image_formats":[al.get_format(),ro.get_format(),no.get_format(),ao.get_format()],"probes":outrows}
	var out=FileAccess.open(args[1],FileAccess.WRITE);out.store_string(JSON.stringify(info,"\t")+"\n");out.close();print("Native texel probes: ",d.size()-errors,"/",d.size()," mirror negative failures: ",failed_flip)
	scene.queue_free();quit(0 if valid else 1)
