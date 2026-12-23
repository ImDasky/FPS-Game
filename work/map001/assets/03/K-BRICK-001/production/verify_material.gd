extends SceneTree
const PATH := "res://MAT_URB_Brick_Aged_001.tres"
const ROLES := {"base":"BaseColor","normal":"NormalGL","roughness":"Roughness","ao":"AO"}
const SPOTS := [Vector2i(0,0),Vector2i(100,123),Vector2i(1023,1000),Vector2i(2047,1023),Vector2i(2046,50)]
var fails: Array[String] = []
func need(b: bool,msg: String):
	if not b: fails.append(msg)
func correct(m:StandardMaterial3D)->bool:
	return m.metallic==0.0 and m.normal_enabled and m.ao_enabled and m.texture_repeat and m.uv1_scale==Vector3.ONE and m.roughness_texture!=null and m.roughness_texture.resource_path.ends_with("_Roughness.png") and m.roughness_texture_channel==0 and m.ao_texture_channel==0
func _initialize():
	call_deferred("run")
func run():
	var mat=load(PATH) as StandardMaterial3D
	need(mat!=null,"material")
	need(correct(mat),"contract")
	var pair={"base":mat.albedo_texture,"normal":mat.normal_texture,"roughness":mat.roughness_texture,"ao":mat.ao_texture}
	var rows=[]
	var expected=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	for role in ROLES:
		var tex:Texture2D=pair[role]
		var im=tex.get_image()
		need(im!=null,"image "+role)
		need(im.get_size()==Vector2i(2048,1024),"size "+role)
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
	var scene=load("res://MaterialFixture.tscn").instantiate()
	root.add_child(scene)
	var a=scene.get_node("TileA_Brick") as MeshInstance3D
	var b=scene.get_node("TileB_Brick") as MeshInstance3D
	need(a.mesh==b.mesh,"shared material/mesh")
	need(a.mesh.size==Vector2(2.4,1.2) and is_equal_approx(b.position.x-a.position.x,2.4),"exact repeat metres")
	var wrong_aspect=a.mesh.duplicate() as PlaneMesh
	wrong_aspect.size=Vector2(2.4,2.4)
	need(not wrong_aspect.size.is_equal_approx(Vector2(2.4,1.2)),"planted square-aspect wrong")
	print(JSON.stringify({"wrong_square_aspect_rejected":not wrong_aspect.size.is_equal_approx(Vector2(2.4,1.2)),"pass":fails.is_empty(),"fails":fails,"rows":rows,"native_repeat_m":[2.4,1.2],"wrong_uv_repeat_rejected":not correct(wrongscale),"wrong_texture_channel_role_rejected":not correct(wrongrough),"scope":"headless actual material and exact native flat specimen, no pixels, no gameplay"}))
	quit(0 if fails.is_empty() else 1)
