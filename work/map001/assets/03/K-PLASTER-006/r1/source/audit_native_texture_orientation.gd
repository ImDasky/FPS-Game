extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var exp=JSON.parse_string(FileAccess.get_file_as_string("res://expected-texture.json"))
	var results=[]
	for name in exp.keys():
		var t=load(folder+"/"+name) as Texture2D
		var im=t.get_image();var n=im.get_mipmap_count();var dims=Vector2i(im.get_width(),im.get_height());var compressed=im.is_compressed()
		if compressed:im.decompress()
		im.clear_mipmaps();im.convert(Image.FORMAT_RGB8)
		var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(im.get_data());var actual=ctx.finish().hex_encode()
		results.append({"name":name,"native_level_zero_rgb_sha256":actual,"expected_decoded_level_zero_sha256":exp[name],"exact":actual==exp[name],"native_imported_mipmaps":n,"dimensions":[dims.x,dims.y],"native_compressed":compressed})
	var good=0
	for row in results:
		if row.exact and row.native_imported_mipmaps>=10 and row.dimensions==[1024,1024]:good+=1
	var out={"passed":good,"total":results.size(),"results":results,"scope":"Actual native Godot Import level-zero, normalized RGB8 only, no target GPU."};FileAccess.open("res://actual-texture-report.json",FileAccess.WRITE).store_string(JSON.stringify(out,"  "))
	print("Texture native exact level zero ",good,"/",results.size());quit(0 if good==results.size() else 1)
