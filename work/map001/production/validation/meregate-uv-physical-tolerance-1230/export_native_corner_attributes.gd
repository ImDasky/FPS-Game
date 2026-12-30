extends SceneTree
func _initialize():
	call_deferred("run")
func export_corner_attributes(mesh:Mesh,label:String):
	assert(mesh.get_surface_count()==1 and mesh.surface_get_primitive_type(0)==Mesh.PRIMITIVE_TRIANGLES)
	var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var n=a[Mesh.ARRAY_NORMAL];var ind=a[Mesh.ARRAY_INDEX];var tg=a[Mesh.ARRAY_TANGENT]
	assert(v.size()==uv.size() and v.size()==n.size())
	var count=ind.size() if ind!=null and ind.size()>0 else v.size()
	assert(count%3==0)
	var out=PackedVector3Array();var outn=PackedVector3Array();var outu=PackedVector2Array();var finite=0
	for i in range(count):
		var k=ind[i] if ind!=null and ind.size()>0 else i
		out.append(v[k]);outn.append(n[k]);outu.append(uv[k])
	for x in tg:
		if is_finite(x):finite+=1
	FileAccess.open("res://"+label+"-p.bin",FileAccess.WRITE).store_buffer(out.to_byte_array())
	FileAccess.open("res://"+label+"-n.bin",FileAccess.WRITE).store_buffer(outn.to_byte_array())
	FileAccess.open("res://"+label+"-uv.bin",FileAccess.WRITE).store_buffer(outu.to_byte_array())
	return {"triangles":count/3,"native_vertices":v.size(),"tangent_values":tg.size(),"finite_tangent_values":finite,"native_material_derived_arrays":true}
func run():
	var a=(load("res://Map001/Props/B-STREET_SIGN-003/PF_MeregateFictionalCivicSeal.tscn")as PackedScene).instantiate()
	var b=(load("res://Map001/Props/B-STREET_SIGN-003/revisions/r1_1/PF_MeregateFictionalCivicSeal_R1_1.tscn")as PackedScene).instantiate()
	assert(a.get_child_count()==b.get_child_count())
	var rep={"tiers":{},"actual_unchanged_mesh_roles":0,"actual_unchanged_collision_shapes":0}
	for tier in ["Near","Far"]:
		for role in ["paint","zinc","seal","face","emblem"]:
			var o=a.get_node(tier+"_"+role)as MeshInstance3D;var c=b.get_node(tier+"_"+role)as MeshInstance3D
			assert(o.transform==c.transform and o.material_override==c.material_override and o.visibility_range_begin==c.visibility_range_begin and o.visibility_range_end==c.visibility_range_end)
			if role!="face":
				assert(o.mesh==c.mesh);rep.actual_unchanged_mesh_roles+=1;continue
			var m=o.material_override as StandardMaterial3D;assert(m.resource_path.ends_with("MAT_Meregate_face.tres")and m.metallic==0.0 and is_equal_approx(m.normal_scale,.08) and m.roughness==1.)
			rep.tiers[tier]={"original":export_corner_attributes(o.mesh,tier+"-original"),"candidate":export_corner_attributes(c.mesh,tier+"-candidate"),"actual_same_material":m.resource_path,"actual_same_albedo":m.albedo_texture.resource_path,"actual_same_normal":m.normal_texture.resource_path,"actual_same_roughness":m.roughness_texture.resource_path,"actual_same_transform_and_lod":true}
	var ac=a.get_node("StaticCollision");var bc=b.get_node("StaticCollision");assert(ac.get_child_count()==8 and bc.get_child_count()==8 and ac.transform==bc.transform)
	for x in ac.get_children():
		var y=bc.get_node(NodePath(str(x.name)));assert(x.shape==y.shape and x.transform==y.transform);rep.actual_unchanged_collision_shapes+=1
	a.free();b.free()
	FileAccess.open("res://native-corner-review.json",FileAccess.WRITE).store_string(JSON.stringify(rep,"  "))
	print("Actual source-corresponded native corner evidence exported in disposable host")
	quit()
