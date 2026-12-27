extends SceneTree
# A real Godot sphere is a diagnostic display for the flat/full material, not the concrete's physical relief proof.
func _initialize():
	var sm=SphereMesh.new();sm.radius=.768/(2*PI);sm.height=sm.radius*2;sm.radial_segments=96;sm.rings=47
	var arr=sm.surface_get_arrays(0);var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
	# Equatorial circumference 768 mm; meridian arc 384 mm, so use 75% of the authored 512mm tile vertically.
	for i in uv.size():uv[i].y=.125+.75*uv[i].y
	arr[Mesh.ARRAY_TEX_UV]=uv
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr);mesh.surface_set_material(0,load("res://Map001/Materials/K-CONCRETE-003/MAT_URB_Serrin_Flat.tres"))
	var actual=mesh.surface_get_arrays(0)
	var rec={"scope":"Actual native sphere fixture for display of complete flat optics; equator metric registered. Sphere is not the physical board-form and poles are UV singular.","native_radius_m":sm.radius,"native_meridian_uv_scale":.75,"native_material":mesh.surface_get_material(0).resource_path,"vertices":actual[Mesh.ARRAY_VERTEX].size(),"triangles":actual[Mesh.ARRAY_INDEX].size()/3}
	var path="res://native-capture/Sphere-0-";var opts=[["xyz.f32",Mesh.ARRAY_VERTEX],["norm.f32",Mesh.ARRAY_NORMAL],["tri.i32",Mesh.ARRAY_INDEX],["uv.f32",Mesh.ARRAY_TEX_UV]]
	for prop in opts:
		var f=FileAccess.open(path+prop[0],FileAccess.WRITE);f.store_buffer(actual[prop[1]].to_byte_array());f.close()
	var ret=FileAccess.open("res://native-capture/sphere-native.json",FileAccess.WRITE);ret.store_string(JSON.stringify(rec,"\t")+"\n");ret.close();print(rec);quit()

