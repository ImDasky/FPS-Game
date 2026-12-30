extends SceneTree
const BASE="res://work/map001/assets/03/K-CONCRETE-001/revision/production/textures/"
func _initialize():call_deferred("run")
func run():
	var rows=[]
	for n in ["BaseColor","NormalGL","Roughness","AO"]:
		var uri=BASE+"TEX_URB_Concrete_Cast_001_"+n+".png"
		var t:Texture2D=load(uri)
		var im:Image=t.get_image().duplicate() as Image
		var direct=Image.load_from_file(uri)
		var mips=im.get_mipmap_count()
		im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);direct.convert(Image.FORMAT_RGB8)
		var cfg=ConfigFile.new();cfg.load(uri+".import")
		rows.append({"role":n,"decoded_rgb8_exact":im.get_data()==direct.get_data(),"actual_mips":mips,"canonical_mipmaps_generate":cfg.get_value("params","mipmaps/generate"),"canonical_compress_mode":cfg.get_value("params","compress/mode"),"canonical_detect_3d":cfg.get_value("params","detect_3d/compress_to"),"canonical_normal_map_mode":cfg.get_value("params","compress/normal_map"),"actual_size":str(im.get_size())})
	var exact=0
	for row in rows:
		if row["decoded_rgb8_exact"]:exact+=1
	var out=FileAccess.open("res://work/map001/production/validation/crowhurst-registered-absorption-render-domain-1230/actual-original-concrete040-native-policy.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Separate diagnosis of existing retained canonical base stock; no importer modification or relaxed strict gate.","decoded_exact_count":exact,"rows":rows}, "  "))
	print("ORIGINAL CONCRETE040 SOURCE DECODE ",exact,"/4; strict mip gate remains 0/4.")
	quit(0 if exact==4 else 1)
