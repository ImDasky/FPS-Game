extends SceneTree
const PATH := "res://MAT_URB_Corrugated_Iron_001.tres"
const ROLES := {"base":"BaseColor","normal":"NormalGL","roughness":"Roughness","ao":"AO","metallic":"Metallic"}
const SPOTS := [Vector2i(0,0), Vector2i(100,123), Vector2i(265,860), Vector2i(1269,286), Vector2i(1863,1761), Vector2i(1023,1000), Vector2i(2047,2047)]
var fails: Array[String] = []
func need(b: bool,msg: String):
	if not b: fails.append(msg)
func correct(m:StandardMaterial3D)->bool:
	return m.metallic==1.0 and m.metallic_texture!=null and m.metallic_texture.resource_path.ends_with("_Metallic.png") and m.metallic_texture_channel==0 and m.roughness==1.0 and m.normal_enabled and m.normal_texture!=null and m.normal_texture.resource_path.ends_with("_NormalGL.png") and m.ao_enabled and m.ao_texture!=null and m.ao_texture.resource_path.ends_with("_AO.png") and m.texture_repeat and m.uv1_scale==Vector3.ONE and m.roughness_texture!=null and m.roughness_texture.resource_path.ends_with("_Roughness.png") and m.roughness_texture_channel==0 and m.ao_texture_channel==0
func _initialize():
	call_deferred("run")
func run():
	var mat=load(PATH) as StandardMaterial3D
	need(mat!=null,"material")
	need(correct(mat),"contract")
	var pair={"base":mat.albedo_texture,"normal":mat.normal_texture,"roughness":mat.roughness_texture,"ao":mat.ao_texture,"metallic":mat.metallic_texture}
	var rows=[]
	var expected=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	for role in ROLES:
		var tex:Texture2D=pair[role]
		var im=tex.get_image()
		need(im!=null,"image "+role)
		need(im.get_size()==Vector2i(2048,2048),"size "+role)
		need(im.has_mipmaps(),"actual mipmaps "+role)
		var maxerr=0.0
		for i in SPOTS.size():
			var a=im.get_pixelv(SPOTS[i]);var b=expected[role][i]
			maxerr=maxf(maxerr,maxf(absf(a.r*255-b[0]),maxf(absf(a.g*255-b[1]),absf(a.b*255-b[2]))))
		need(maxerr<=1.1,"spot codes "+role)
		rows.append({"role":role,"size":[im.get_width(),im.get_height()],"max_native_rgb_spot_error_codes":maxerr})
	var wrongscale=mat.duplicate() as StandardMaterial3D
	wrongscale.uv1_scale=Vector3(4,4,1)
	need(not correct(wrongscale),"wrong scale refused")
	var wrongrough=mat.duplicate() as StandardMaterial3D
	wrongrough.roughness_texture=mat.albedo_texture
	need(not correct(wrongrough),"wrong map role refused")
	var wrongmetal=mat.duplicate() as StandardMaterial3D
	wrongmetal.metallic_texture=mat.roughness_texture
	need(not correct(wrongmetal),"wrong metallic role refused")
	var wrongmult=mat.duplicate() as StandardMaterial3D
	wrongmult.metallic=.5
	need(not correct(wrongmult),"wrong metallic multiplier refused")
	var wrongchannel=mat.duplicate() as StandardMaterial3D
	wrongchannel.metallic_texture_channel=1
	need(not correct(wrongchannel),"wrong metallic channel refused")
	var shaped=load("res://MAT_URB_Corrugated_Iron_Shaped_001.tres") as StandardMaterial3D
	need(shaped!=null and shaped.normal_texture.resource_path.ends_with("_NormalResidualGL.png") and shaped.normal_texture.get_size()==Vector2(2048,2048) and shaped.albedo_texture==mat.albedo_texture and shaped.roughness_texture==mat.roughness_texture and shaped.metallic_texture==mat.metallic_texture and shaped.ao_texture==mat.ao_texture,"actual separate physical-reference residual role; shared other maps")
	need(not mat.normal_texture.resource_path.ends_with("_NormalResidualGL.png"),"raw macro normal rejected as shaped role")
	var scene=load("res://MaterialFixture.tscn").instantiate()
	root.add_child(scene)
	var a=scene.get_node("TileA_Corrugated") as MeshInstance3D
	var b=scene.get_node("TileB_Corrugated") as MeshInstance3D
	need(a.mesh==b.mesh,"shared material/mesh")
	need(a.mesh.size==Vector2(1.12,1.12) and is_equal_approx(b.position.x-a.position.x,1.12),"exact repeat metres")
	print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"rows":rows,"native_repeat_m":1.12,"wrong_uv_repeat_rejected":not correct(wrongscale),"wrong_texture_channel_role_rejected":not correct(wrongrough),"wrong_metal_mask_rejected":not correct(wrongmetal),"wrong_metal_multiplier_rejected":not correct(wrongmult),"wrong_metal_channel_rejected":not correct(wrongchannel),"actual_source_pixel_mask_codes":expected["metallic"],"separate_residual_normal_role":true,"scope":"headless actual material and exact native flat specimen, no pixels, no gameplay"}))
	quit(0 if fails.is_empty() else 1)
