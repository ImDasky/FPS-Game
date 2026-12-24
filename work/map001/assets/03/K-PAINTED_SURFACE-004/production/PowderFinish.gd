@tool
extends RefCounted
## A portable, metric coating binder. Supply the existing verified standard source material; textures are shared by handle.
const METRIC:=preload("MAT_URB_Powder_Metric_004.gdshader")
const UNWRAPPED:=preload("MAT_URB_Powder_MetricUV_004.gdshader")
static func compatible(source:StandardMaterial3D)->bool:
	if source==null or not source.normal_enabled or not is_equal_approx(source.normal_scale,.125):return false
	if not is_zero_approx(source.metallic) or not is_equal_approx(source.metallic_specular,.48):return false
	if not is_equal_approx(source.roughness,1.0) or source.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_RED:return false
	var rr:=[source.albedo_texture,source.roughness_texture,source.normal_texture]
	var names:=["TEX_Frame_Powder_BaseColor.png","TEX_Frame_Powder_Roughness.png","TEX_Frame_Powder_NormalGL.png"]
	for j in rr.size():
		var tex:Texture2D=rr[j]
		if tex==null or tex.get_width()!=512 or tex.get_height()!=512 or tex.resource_path.get_file()!=names[j]:return false
	return true
static func from_source(source:StandardMaterial3D,use_mesh_uv:bool=false,metres_per_uv:Vector2=Vector2(.064,.064))->ShaderMaterial:
	if not compatible(source) or metres_per_uv.x<=0.0 or metres_per_uv.y<=0.0:return null
	var m:=ShaderMaterial.new();m.shader=UNWRAPPED if use_mesh_uv else METRIC
	m.set_shader_parameter("field_color",source.albedo_texture);m.set_shader_parameter("field_roughness",source.roughness_texture);m.set_shader_parameter("field_normal",source.normal_texture)
	m.set_shader_parameter("relief_scale",1.);m.set_shader_parameter("roughness_offset",0.)
	if use_mesh_uv:m.set_shader_parameter("metres_per_uv",metres_per_uv)
	else:m.set_shader_parameter("blend_exponent",4.)
	return m
