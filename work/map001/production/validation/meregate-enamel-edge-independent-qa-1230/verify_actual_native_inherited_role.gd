extends SceneTree
func _initialize():
	call_deferred("run")
func triangle_map(m:Mesh):
	var f=m.get_faces()
	var d={}
	for i in range(0,f.size(),3):
		var v=[]
		for j in range(3):
			var p=f[i+j]
			v.append("%.9f,%.9f,%.9f"%[p.x,p.y,p.z])
		var k=Array([v[0]+";"+v[1]+";"+v[2],v[1]+";"+v[2]+";"+v[0],v[2]+";"+v[0]+";"+v[1]])
		k.sort()
		d[k[0]]=d.get(k[0],0)+1
	return d
func uv_count(m:Mesh):
	assert(m.get_surface_count()==1 and m.surface_get_primitive_type(0)==Mesh.PRIMITIVE_TRIANGLES)
	var a=m.surface_get_arrays(0)
	var v=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var inds=a[Mesh.ARRAY_INDEX];var tangent=a[Mesh.ARRAY_TANGENT]
	assert(uv.size()==v.size())
	var count=inds.size() if inds!=null and inds.size()>0 else v.size()
	var zero=0
	for i in range(0,count,3):
		var k=[inds[i],inds[i+1],inds[i+2]] if inds!=null and inds.size()>0 else [i,i+1,i+2]
		if abs((uv[k[1]]-uv[k[0]]).cross(uv[k[2]]-uv[k[0]]))<1e-12:zero+=1
	var finite=0
	if tangent!=null:
		for x in tangent:
			if is_finite(x):finite+=1
	return {"triangles":count/3,"vertices":v.size(),"zero_area_uv_faces":zero,"tangent_array_values":tangent.size() if tangent!=null else 0,"finite_tangent_values":finite}
func run():
	var a=(load("res://Map001/Props/B-STREET_SIGN-003/PF_MeregateFictionalCivicSeal.tscn") as PackedScene).instantiate()
	var b=(load("res://Map001/Props/B-STREET_SIGN-003/revisions/r1_1/PF_MeregateFictionalCivicSeal_R1_1.tscn") as PackedScene).instantiate()
	assert(a!=null and b!=null and a.get_child_count()==b.get_child_count())
	var out={"actual_shared_other_mesh_material_nodes":0,"actual_shared_collision_components":0,"face_tiers":{}}
	for tier in ["Near","Far"]:
		for role in ["paint","zinc","seal","face","emblem"]:
			var x=a.get_node(tier+"_"+role) as MeshInstance3D;var y=b.get_node(tier+"_"+role) as MeshInstance3D
			assert(x.transform==y.transform and x.material_override==y.material_override and x.visibility_range_begin==y.visibility_range_begin and x.visibility_range_end==y.visibility_range_end)
			if role!="face":
				assert(x.mesh==y.mesh);out.actual_shared_other_mesh_material_nodes+=1;continue
			var m=x.material_override as StandardMaterial3D;assert(m.resource_path.ends_with("MAT_Meregate_face.tres")and m.metallic==0.0 and is_equal_approx(m.normal_scale,.08) and m.roughness==1.)
			assert(m.albedo_texture.resource_path.ends_with("Meregate_Original_DistrictEmblem_BaseColor.png")and m.roughness_texture.resource_path.ends_with("Meregate_Original_Print_and_Enamel_Roughness.png"))
			var strict=triangle_map(x.mesh)==triangle_map(y.mesh)
			FileAccess.open("res://native-"+tier+"-original-faces.bin",FileAccess.WRITE).store_buffer(x.mesh.get_faces().to_byte_array())
			FileAccess.open("res://native-"+tier+"-corrected-faces.bin",FileAccess.WRITE).store_buffer(y.mesh.get_faces().to_byte_array())
			var o=uv_count(x.mesh);var n=uv_count(y.mesh)
			print("native tier ",tier," strict signature ",strict," original ",o," candidate ",n)
			out.face_tiers[tier]={"original":o,"corrected":n,"actual_native_strict_triangle_signature_equal":strict,"same_material_resource":m.resource_path,"same_albedo":m.albedo_texture.resource_path,"same_roughness":m.roughness_texture.resource_path,"same_normal":m.normal_texture.resource_path,"same_metallic":m.metallic,"same_normal_strength":m.normal_scale,"same_roughness_scale":m.roughness}
	var ac=a.get_node("StaticCollision");var bc=b.get_node("StaticCollision")
	assert(ac.get_child_count()==8 and bc.get_child_count()==8 and ac.transform==bc.transform)
	for c in ac.get_children():
		var cc=bc.get_node(NodePath(str(c.name)))
		assert(c.transform==cc.transform and c.shape==cc.shape)
		out.actual_shared_collision_components+=1
	a.free();b.free()
	FileAccess.open("res://actual-native-role-proof.json",FileAccess.WRITE).store_string(JSON.stringify(out,"  "))
	print("ACTUAL NATIVE original/corrected face role, all 8 other mesh roles and 8 collision components exact")
	quit()
