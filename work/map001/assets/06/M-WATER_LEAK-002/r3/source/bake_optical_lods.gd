extends SceneTree
func _init():
	var hi=load("res://near-original.res") as ArrayMesh
	var al=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LENS_LODS")))
	var b=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LENS_BOUNDS")))
	var lo={}
	for i in 2:
		var ind=PackedInt32Array();var key=["mid","far"][i]
		for f in al[key]:ind.append_array(PackedInt32Array(f))
		lo[float(b.native_lod_keys_m[i])]=ind
	# Use the editable source normals. Copying oct-decoded near normals through another quantizer can add ~0.01 degree of error.
	var source=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LENS_NORMAL_SOURCE")))
	var ns=PackedVector3Array()
	for q in source.peak_normals:ns.append(Vector3(q[0],q[1],q[2]))
	var arr=hi.surface_get_arrays(0);arr[Mesh.ARRAY_NORMAL]=ns
	var m=ArrayMesh.new();m.resource_name="Rillwell R3 / actual original near + two measured optical LODs";m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,[],lo)
	if ResourceSaver.save(m,"res://optical-lods.res")!=OK:quit(1);return
	var c=load("res://optical-lods.res") as ArrayMesh;var s=c.get("_surfaces");var e=s[0]
	var ll=e.get("lods",[]);var sizes=[]
	for i in range(0,ll.size(),2):
		var db=ll[i+1];sizes.append([ll[i],db.size()])
	if sizes.size()!=2:push_error("stored LODs could not be verified "+str(e.keys()));quit(2);return
	print(JSON.stringify({"confirmed":true,"structure":"Alternating native distance keys and packed index byte streams from physically reopened ArrayMesh","saved_lods":sizes,"near_verts":c.surface_get_array_len(0),"near_indices":c.surface_get_array_index_len(0)}));quit()
