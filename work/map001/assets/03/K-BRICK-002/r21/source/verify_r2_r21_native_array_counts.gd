extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var rows=[]
	for p in ["res://prior/SM_Tallowick_BuffBrick_1_1_Near_LipR2.obj","res://optimized/SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj"]:
		var m=load(p) as Mesh
		var a=m.surface_get_arrays(0)
		var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
		var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
		var ind:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var count=ind.size()/3 if ind.size()>0 else v.size()/3
		rows.append({"native_path":p,"triangles":int(count),"position_count":v.size(),"normal_count":n.size(),"uv_count":uv.size(),"tangent_float_count":t.size(),"index_count":ind.size(),"decoded_native_attribute_index_bytes":v.to_byte_array().size()+n.to_byte_array().size()+uv.to_byte_array().size()+t.to_byte_array().size()+ind.to_byte_array().size(),"actual_aabb":str(m.get_aabb()),"one_surface":m.get_surface_count()==1})
	var ok=rows[0].triangles==43518 and rows[1].triangles==33118 and rows[0].one_surface and rows[1].one_surface
	FileAccess.open("res://actual-native-array-counts.json",FileAccess.WRITE).store_string(JSON.stringify({"scope":"Actual Godot imported stored mesh arrays decoded in CPU resource host; attribute/index byte count only, not GPU memory, frame time, draw cost or driver residency.","rows":rows,"scoped_count_gate_pass":ok},"  "))
	print("NATIVE optimized ",rows);quit(0 if ok else 1)
