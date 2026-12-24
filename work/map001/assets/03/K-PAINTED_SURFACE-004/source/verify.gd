extends SceneTree
const K="res://work/map001/assets/03/K-PAINTED_SURFACE-004/production/"
const A="res://work/map001/assets/01/A-DOOR_FRAME-002/source/native/material/"
var failure:Array[String]=[]
func _init()->void:call_deferred("check")
func test(yes:bool,msg:String)->void:
	if not yes:failure.append(msg)
func check()->void:
	var ref:StandardMaterial3D=load(A+"MAT_Frame_Powder.tres");var metric:ShaderMaterial=load(K+"MAT_URB_ArchitecturalPowder_004.tres");var uv:ShaderMaterial=load(K+"MAT_URB_ArchitecturalPowder_UV0_004.tres");var binder=load(K+"PowderFinish.gd");var bd=load("res://beam.gd")
	if ref==null or metric==null or uv==null or binder==null or bd==null:push_error("missing source");quit(2);return
	var dyn:ShaderMaterial=binder.from_source(ref);var dyn_uv:ShaderMaterial=binder.from_source(ref,true,Vector2(.12,.064))
	test(dyn!=null and dyn_uv!=null,"detached PBR references failed");test(metric.shader==dyn.shader and uv.shader==dyn_uv.shader and uv.shader!=metric.shader,"projection modes not distinct")
	test(dyn_uv.get_shader_parameter("metres_per_uv").is_equal_approx(Vector2(.12,.064)),"non-square metric UV lost")
	var wrong=ref.duplicate(false);wrong.normal_scale=1.;test(binder.from_source(wrong)==null,"wrong calibration accepted");test(binder.from_source(ref,true,Vector2(-.2,.064))==null,"negative UV calibration accepted")
	var switched=ref.duplicate(false);switched.normal_texture=ref.roughness_texture;switched.roughness_texture=ref.normal_texture
	test(binder.from_source(switched)==null,"wrong equal-sized field roles accepted")
	var uniforms:={}
	for sh in [metric.shader,uv.shader]:
		var names:=[]
		for un in sh.get_shader_uniform_list():names.append(str(un["name"]))
		for key in ["field_color","field_roughness","field_normal","relief_scale","roughness_offset"]:test(names.has(key),"Godot source did not parse uniform "+key)
		uniforms[sh.resource_path.get_file()]=names
	var material_rows:=[]
	for pair in [["field_color",ref.albedo_texture],["field_normal",ref.normal_texture],["field_roughness",ref.roughness_texture]]:
		var tex:Texture2D=pair[1];var image=tex.get_image();test(tex.get_width()==512 and tex.get_height()==512,"invalid dimensions")
		test(image!=null and image.has_mipmaps() and image.get_mipmap_count()==9,"original mip chain changed")
		for m in [metric,uv,dyn,dyn_uv]:test(m.get_shader_parameter(pair[0])==tex,"texture handle is not actually shared")
		material_rows.append({"slot":pair[0],"actual_original":tex.resource_path,"mips_beyond_base":image.get_mipmap_count(),"original_png_sha256":FileAccess.get_sha256(tex.resource_path),"all_four_mats_share_same_handle":metric.get_shader_parameter(pair[0])==tex and dyn_uv.get_shader_parameter(pair[0])==tex})
	var beam:ArrayMesh=bd.build();var recv:=MeshInstance3D.new();recv.mesh=beam;recv.material_override=metric;root.add_child(recv)
	var ar=beam.surface_get_arrays(0);var pos:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var nr:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var ids:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var texcoord=ar[Mesh.ARRAY_TEX_UV]
	var has_uv=texcoord!=null and texcoord.size()==pos.size();test(not has_uv,"must be an actual no-UV receiver, not a hidden unwrap")
	var deg:=0;var inversions:=0
	for j in range(0,ids.size(),3):
		var a:int=ids[j];var b:int=ids[j+1];var c:int=ids[j+2];var cp:Vector3=(pos[b]-pos[a]).cross(pos[c]-pos[a])
		if cp.length()<1e-12:deg+=1
		if cp.dot(nr[a]+nr[b]+nr[c])>1e-12:inversions+=1
	test(deg==0,"degenerate beam");test(inversions==0,"beam winding wrong")
	# Separate instances may apply the same metric material to rotated and orthogonally scaled nodes; no UV atlas/copy is created.
	var scaled:=MeshInstance3D.new();scaled.mesh=beam;scaled.material_override=metric;scaled.scale=Vector3(1.4,.8,1.7);scaled.rotation_degrees.y=34.;scaled.position.x=.20;root.add_child(scaled)
	var dims:=Vector3(scaled.global_transform.basis.x.length(),scaled.global_transform.basis.y.length(),scaled.global_transform.basis.z.length())
	test(dims.is_equal_approx(Vector3(1.4,.8,1.7)) and scaled.material_override==recv.material_override,"rotation or physical scale host test failed")
	var path:="user://beam-native.json";var rows:=[]
	for i in pos.size():rows.append([pos[i].x,pos[i].y,pos[i].z,nr[i].x,nr[i].y,nr[i].z])
	var z:=FileAccess.open(path,FileAccess.WRITE);z.store_line(JSON.stringify({"vertex_position_and_normal":rows,"clockwise_triangles":Array(ids),"no_mesh_uv":not has_uv,"profile_rows":bd.NROWS,"width_samples":bd.NZ,"source_profile":bd.profile()}));z.close()
	# A native raised QA sphere is a second receiver; its own UVs are ignored by the triplanar finish.
	var ball:=SphereMesh.new();ball.radius=.018;ball.height=.036;ball.radial_segments=64;ball.rings=32;ball.material=metric
	var aa:=ball.get_mesh_arrays();var bp:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var bn:PackedVector3Array=aa[Mesh.ARRAY_NORMAL];var bu:PackedVector2Array=aa[Mesh.ARRAY_TEX_UV];var bi:PackedInt32Array=aa[Mesh.ARRAY_INDEX];var bv:=[]
	for i in bp.size():bv.append([bp[i].x,bp[i].y,bp[i].z,bn[i].x,bn[i].y,bn[i].z,bu[i].x,bu[i].y])
	z=FileAccess.open("user://sphere-native.json",FileAccess.WRITE);z.store_line(JSON.stringify({"vertex_position_normal_optional_uv":bv,"clockwise_triangles":Array(bi),"radius_m":.018}));z.close()
	var quad:=QuadMesh.new();quad.size=Vector2(.128,.128);quad.material=metric;var qa:=quad.get_mesh_arrays()
	var qp:PackedVector3Array=qa[Mesh.ARRAY_VERTEX];var qn:PackedVector3Array=qa[Mesh.ARRAY_NORMAL];var qu:PackedVector2Array=qa[Mesh.ARRAY_TEX_UV];var qi:PackedInt32Array=qa[Mesh.ARRAY_INDEX];var qv:=[]
	for i in qp.size():qv.append([qp[i].x,qp[i].y,qp[i].z,qn[i].x,qn[i].y,qn[i].z,qu[i].x,qu[i].y])
	z=FileAccess.open("user://flat-native.json",FileAccess.WRITE);z.store_line(JSON.stringify({"vertex_position_normal_optional_uv":qv,"clockwise_triangles":Array(qi),"size_m":[.128,.128]}));z.close()
	var rr={"native_uniform_readback":uniforms,"flat_transfer_sha256":FileAccess.get_sha256("user://flat-native.json"),"sphere_transfer_sha256":FileAccess.get_sha256("user://sphere-native.json"),"scope":"Actual Godot 4.8 resource import/instance/readback only, not a native framebuffer or target profiling.","engine":Engine.get_version_info().string,"source_reference":ref.resource_path,"material_fields":material_rows,"metric_resource":metric.resource_path,"uv_resource":uv.resource_path,"distinct_shaders":metric.shader!=uv.shader,"source_normal_scale":ref.normal_scale,"source_metallic":ref.metallic,"wrong_equal_size_normal_roughness_swap_refused":binder.from_source(switched)==null,"wrong_full_strength_source_refused":binder.from_source(wrong)==null,"negative_uv_metric_declined":binder.from_source(ref,true,Vector2(-.2,.064))==null,"actual_zero_uv_receiver":{"vertices":pos.size(),"triangles":ids.size()/3,"no_uv":not has_uv,"near_zero_area":deg,"inverted_faces":inversions,"scaled_instance_axes_m":[dims.x,dims.y,dims.z]},"beam_transfer_sha256":FileAccess.get_sha256(path),"failure":failure,"pass":failure.is_empty()}
	z=FileAccess.open("user://powder-native.json",FileAccess.WRITE);z.store_line(JSON.stringify(rr,"  "));z.close();print("POWDER_NATIVE ",JSON.stringify(rr));scaled.free();recv.free();quit(0 if failure.is_empty() else 1)
