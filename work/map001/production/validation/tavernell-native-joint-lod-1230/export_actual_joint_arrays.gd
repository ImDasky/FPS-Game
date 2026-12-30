extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var s=load("res://Tavernell/PF_Tavernell_PhysicalSurfacePeriod.tscn") as PackedScene
	assert(s!=null)
	var scene=s.instantiate()
	var rows=[]
	for n in scene.find_children("*","MeshInstance3D",true,false):
		var m=n.mesh as ArrayMesh
		assert(m!=null and m.get_surface_count()==1 and m.surface_get_primitive_type(0)==Mesh.PRIMITIVE_TRIANGLES)
		var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX];assert(indices.size()%3==0)
		var vb=v.to_byte_array();var ib=indices.to_byte_array()
		assert(vb.size()==v.size()*12 and ib.size()==indices.size()*4)
		var name=str(n.name)
		FileAccess.open("res://"+name+".positions.bin",FileAccess.WRITE).store_buffer(vb)
		FileAccess.open("res://"+name+".indices.bin",FileAccess.WRITE).store_buffer(ib)
		rows.append({"node":name,"mesh":m.resource_path,"vertex_count":v.size(),"index_count":indices.size(),"range_begin":n.visibility_range_begin,"range_end":n.visibility_range_end,"fade_mode":int(n.visibility_range_fade_mode),"range_begin_margin":n.visibility_range_begin_margin,"range_end_margin":n.visibility_range_end_margin,"aabb":str(m.get_aabb()),"material":n.material_override.resource_path,"local_transform":str(n.transform)})
	assert(rows.size()==8)
	FileAccess.open("res://actual-native-joints.json",FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"root_transform":str(scene.transform),"root_rotation":str(scene.rotation),"local_plus_y_as_wall_normal":str(scene.transform.basis*Vector3.UP),"meshes":rows},"  "))
	scene.free();print("Actual existing Tavernell native triangles temporarily exported ",rows.size());quit()
