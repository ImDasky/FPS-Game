extends SceneTree
var checks:Array = []
var info:Dictionary = {}
const STOCK="res://work/map001/assets/03/K-ASPHALT-004/r1/production/"
const W="res://work/map001/assets/03/shared-source/polyhaven/distressed_painted_planks/runtime-2k/"
const S="res://work/map001/assets/03/"
func gate(name:String, ok:bool, fact:Variant=null):
	checks.append({"check":name,"pass":ok,"observed":fact})
func sha(b:PackedByteArray)->String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256);h.update(b)
	return h.finish().hex_encode()
func native_texture(t:Texture2D, force_rgb:bool=false)->Dictionary:
	if t==null:
		return {"valid":false}
	var im:Image=t.get_image()
	if im==null or im.is_empty():
		return {"valid":false}
	var all_bytes=im.get_data().size()
	var mips=im.get_mipmap_count()
	im.clear_mipmaps()
	if force_rgb:
		im.convert(Image.FORMAT_RGB8)
	return {"valid":true,"path":t.resource_path,"dimensions":[im.get_width(),im.get_height()],"format":im.get_format(),"mipmaps":mips,"decoded_base_sha256":sha(im.get_data()),"decoded_all_bytes":all_bytes}
func _initialize():
	call_deferred("_run")
func _run():
	var wood=load(S+"K-WOOD-004/draft01/native/MAT_URB_Wood_WeatheredPaintedExterior_004.tres")
	gate("wood native StandardMaterial3D",wood is StandardMaterial3D)
	if wood is StandardMaterial3D:
		gate("wood metric uv .625 and repeat",wood.uv1_scale.is_equal_approx(Vector3(.625,.625,1)) and wood.texture_repeat,[str(wood.uv1_scale),wood.texture_repeat])
		gate("wood lossless-mip anisotropic and dielectric",wood.texture_filter==5 and is_zero_approx(wood.metallic) and wood.normal_enabled and wood.ao_enabled and is_equal_approx(wood.normal_scale,1.0),[wood.texture_filter,wood.metallic,wood.normal_enabled,wood.ao_enabled])
		gate("wood roughness/AO data red channel and no height binding",wood.roughness_texture_channel==0 and wood.ao_texture_channel==0 and not wood.heightmap_enabled)
		var wood_roles=[
			["base",wood.albedo_texture,"distressed_painted_planks_basecolor_sRGB_2k.png","1e6a7e7c83ae098ebbd93094dda717687b3836c0c3028cac9786ee1e36e593e7"],
			["normal",wood.normal_texture,"distressed_painted_planks_normalGL_2k.png","3b7b0406c14f776781a50168c9593b9603a5c54d6bf45000bb3f473fcf32721b"],
			["rough",wood.roughness_texture,"distressed_painted_planks_roughness_2k.png","dfea959d463ce0d9a232a23cca230a339151199f0e5acb8daf3bfdcee6e9d814"],
			["ao",wood.ao_texture,"distressed_painted_planks_AO_2k.png","d9c92bcc0a3217ff2497acf5e0a30ef2c5b9f71be605a01e2e6f7e8dd353fdd9"]
		]
		for r in wood_roles:
			var f=native_texture(r[1])
			gate("wood "+r[0]+" exact registered shared native mip0",f.get("valid",false) and f.get("path","")==W+r[2] and f.get("dimensions",[])==[2048,2048] and f.get("mipmaps",0)==11 and f.get("decoded_base_sha256","")==r[3],f)
		# Meter-domain occurrence: 1.6 source metres = exactly one repeat, independent from cropped Aldwych UV.
		gate("wood expected source period endpoints",absf(wood.uv1_scale.x*1.6-1.0)<0.000001)
	var stock_scene=load(STOCK+"PF_Halewick_PhysicalSurfacePeriod.tscn")
	var original=load(STOCK+"MAT_Halewick_Physical.tres")
	gate("actual stock scene/material resource",stock_scene is PackedScene and original is StandardMaterial3D)
	if not stock_scene is PackedScene or not original is StandardMaterial3D:
		_finish()
		return
	var control:=Node3D.new()
	control.name="Control"
	for x in [0,1]:
		for z in [0,1]:
			var p=stock_scene.instantiate()
			p.name="Period%d%d" % [x,z]
			p.position=Vector3(1.25*x,0,1.25*z)
			control.add_child(p)
	root.add_child(control)
	var control_mesh:Dictionary={}
	var unique_mesh:Dictionary={}
	for n in control.find_children("*","MeshInstance3D",true,false):
		control_mesh[str(control.get_path_to(n))]=n
		unique_mesh[n.mesh.resource_path]=n.mesh
	gate("stock control actual 32 Near/Far mesh nodes/eight unique original mesh resources",control_mesh.size()==32 and unique_mesh.size()==8,[control_mesh.size(),unique_mesh.size()])
	gate("no collision original source comparison fixture",control.find_children("*","CollisionObject3D",true,false).is_empty())
	var geom:Array=[]
	for key in unique_mesh:
		var m:Mesh=unique_mesh[key]
		var tris=0
		for i in m.get_surface_count():
			var a=m.surface_get_arrays(i)
			var indices=a[Mesh.ARRAY_INDEX]
			var vertices=a[Mesh.ARRAY_VERTEX]
			tris+=(indices.size() if indices!=null and indices.size()>0 else vertices.size())/3
		geom.append({"resource":key,"triangles":tris,"aabb_position":str(m.get_aabb().position),"aabb_size":str(m.get_aabb().size)})
	info["unique_original_meshes_actual"]=geom
	var source_roles=[
		["base_color",original.albedo_texture,"Asphalt023S_1K-JPG_Color.jpg","a93515bd91ef24a1401e4e580066ff4ccd1ff68273485e80f724a51a2878c261"],
		["base_normal",original.normal_texture,"TEX_Halewick_ResidualNormalGL.png","8e24eb905ed7d891c7edf27ce596e44307ee6316f129c5463253f399e1fdf9b2"],
		["base_roughness",original.roughness_texture,"Asphalt023S_1K-JPG_Roughness.jpg","f27e6f8d4e7dd2294da8c94d67e5497357b0705901c870bdc3ec37b4224059b2"],
		["base_ao",original.ao_texture,"Asphalt023S_1K-JPG_AmbientOcclusion.jpg","77b04e16bb5b4e29785630fa7dbc5a32797445ed82bf481e87e1bbbdb75cadbe"]
	]
	for r in source_roles:
		var f=native_texture(r[1],true)
		gate("shared Halewick "+r[0]+" exact native stock mip0",f.get("valid",false) and f.get("path","")==STOCK+r[2] and f.get("dimensions",[])==[1024,1024] and f.get("mipmaps",0)==10 and f.get("decoded_base_sha256","")==r[3],f)
	var definitions=[
		["L-ROAD_MARKING-001","PedestrianCrossingBars",0,"001"],
		["L-ROAD_MARKING-002","DirectionalRoadArrow",1,"002"]
	]
	var mats:Array=[]
	for d in definitions:
		var path=S+d[0]+"/draft01/native/"
		var mat=load(path+"MAT_URB_"+d[1]+"_"+d[3]+".tres")
		var packed=load(path+"PF_URB_"+d[1]+"_DraftFixture.tscn")
		gate(d[0]+" actual ShaderMaterial and fixture resource",mat is ShaderMaterial and packed is PackedScene)
		if not mat is ShaderMaterial or not packed is PackedScene:
			continue
		mats.append(mat)
		gate(d[0]+" distinct marking kind and physical origin",mat.get_shader_parameter("marking_kind")==d[2] and mat.get_shader_parameter("mark_center_world_m")==Vector2(1.25,1.25),[mat.get_shader_parameter("marking_kind"),str(mat.get_shader_parameter("mark_center_world_m"))])
		gate(d[0]+" coating knobs actual and no gamma fake",absf(float(mat.get_shader_parameter("coverage"))-.93)<0.00001 and absf(float(mat.get_shader_parameter("paint_roughness"))-.72)<0.00001 and absf(float(mat.get_shader_parameter("edge_feather_m"))-.002)<0.00001)
		gate(d[0]+" common authored shader resource and non-empty source",mat.shader!=null and mat.shader.resource_path.ends_with("SH_URB_RoadPaintBoundReceiver_Draft01.gdshader") and mat.shader.code.contains("world_surface_m"),mat.shader.resource_path if mat.shader!=null else "")
		for r in source_roles:
			gate(d[0]+" exact shared native texture resource "+r[0],mat.get_shader_parameter(r[0])==r[1],str(mat.get_shader_parameter(r[0])))
		var fnode=packed.instantiate()
		root.add_child(fnode)
		var found:Array=fnode.find_children("*","MeshInstance3D",true,false)
		gate(d[0]+" exact fixture 32 actual mesh nodes",found.size()==32,found.size())
		var exact=0;var binding=0;var unpainted_control=0;var bounds=AABB()
		for n in found:
			var key=str(fnode.get_path_to(n))
			var refnode=control_mesh.get(key)
			if refnode!=null and n.mesh==refnode.mesh and n.global_transform.is_equal_approx(refnode.global_transform) and is_equal_approx(n.visibility_range_begin,refnode.visibility_range_begin) and is_equal_approx(n.visibility_range_end,refnode.visibility_range_end):
				exact+=1
			if n.material_override==mat:
				binding+=1
			if refnode!=null and refnode.material_override==original:
				unpainted_control+=1
			bounds=bounds.merge(n.global_transform*n.mesh.get_aabb())
		gate(d[0]+" exact original native mesh resource/transform/LOD, all 32",exact==32,exact)
		gate(d[0]+" actual runtime material overrides 32, original control untouched 32",binding==32 and unpainted_control==32,[binding,unpainted_control])
		gate(d[0]+" no collision change/addition",fnode.find_children("*","CollisionObject3D",true,false).is_empty())
		gate(d[0]+" actual source assembly footprint 2.5m square",absf(bounds.size.x-2.5)<.0001 and absf(bounds.size.z-2.5)<.0001,[str(bounds.position),str(bounds.size)])
		# Meaningful bad control: one actual fixture node loses the intended bound material.
		if found.size()>0:
			var first=found[0]; first.material_override=original
			var bad=0
			for n in found:
				if n.material_override==mat: bad+=1
			first.material_override=mat
			gate(d[0]+" deliberate missing paint bind detected and restored",bad==31 and first.material_override==mat,bad)
		fnode.free()
	gate("distinct actual native material resources same shader/base texture, separate mask roles",mats.size()==2 and mats[0]!=mats[1] and mats[0].shader==mats[1].shader and mats[0].get_shader_parameter("marking_kind")!=mats[1].get_shader_parameter("marking_kind"))
	control.free()
	_finish()
func _finish():
	var total=checks.size();var passed=0
	for row in checks:
		if row["pass"]:passed+=1
	var report={"scope":"actual isolated Godot native resource/mesh/fixture readback; no GPU shader execution, no optical or art approval, no changes to live map","engine":Engine.get_version_info(),"pass_count":passed,"count":total,"checks":checks,"info":info}
	var args=OS.get_cmdline_user_args()
	if args.size()>0:
		var f=FileAccess.open(args[0],FileAccess.WRITE)
		if f!=null:f.store_string(JSON.stringify(report,"\t"))
	print("ACTUAL NATIVE DRAFTS ",passed,"/",total)
	quit(0 if passed==total else 1)
