extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var names=JSON.parse_string(FileAccess.get_file_as_string("res://names.json"))
	var rows=[]
	for n in names:
		var path="res://shared/"+n
		var t=load(path) as Texture2D;assert(t!=null)
		var im=t.get_image();assert(im!=null)
		var row={"name":n,"dimensions":[im.get_width(),im.get_height()],"format_enum":int(im.get_format()),"mipmap_count":im.get_mipmap_count(),"decoded_image_data_bytes":im.get_data().size(),"compressed":im.is_compressed()}
		if im.is_compressed():im.decompress()
		im.clear_mipmaps();im.convert(Image.FORMAT_RGB8)
		var raw=Image.load_from_file(ProjectSettings.globalize_path(path));raw.convert(Image.FORMAT_RGB8)
		row["native_level_zero_rgb_exact"]=im.get_data()==raw.get_data()
		assert(row.native_level_zero_rgb_exact)
		rows.append(row)
	FileAccess.open("res://output.json",FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))
	print("Native exact registered shared image bodies ",rows.size())
	quit()
