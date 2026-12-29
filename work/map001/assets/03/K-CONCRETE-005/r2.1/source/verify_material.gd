extends SceneTree
var checks=[]
func gate(s,v,detail=""):
	checks.append({"test":s,"pass":bool(v),"detail":str(detail)})
func _initialize():
	call_deferred("run")
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var m=load(folder+"/MAT_Bramwell_Floated_R21.tres")
	gate("standalone authentic tile dielectric",m.metallic==0.0 and m.normal_enabled and m.texture_repeat and m.roughness_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_RED)
	for tex in [m.albedo_texture,m.normal_texture,m.roughness_texture]:
		var img=tex.get_image();gate("runtime actual 2K mip chain "+tex.resource_path,img.get_width()==2048 and img.get_height()==2048 and img.has_mipmaps(),img.get_mipmap_count())
		var raw=Image.load_from_file(tex.resource_path);img.convert(Image.FORMAT_RGBA8);raw.convert(Image.FORMAT_RGBA8)
		var data=img.get_data().slice(0,2048*2048*4);gate("native runtime level-zero exact revised photo "+tex.resource_path,data==raw.get_data(),data.size())
	var count=0
	for g in checks:
		if g.pass:count+=1
		else:print("FAIL ",g)
	var out={"engine":Engine.get_version_info().string,"scope":"Actual imported native material textures/mips/level-zero; not GPU render","passed":count,"total":checks.size(),"checks":checks}
	FileAccess.open("res://checked.json",FileAccess.WRITE).store_string(JSON.stringify(out,"  "));print("NATIVE ",count,"/",checks.size());quit(0 if count==checks.size() else 1)
