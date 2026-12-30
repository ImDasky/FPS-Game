extends SceneTree
const B="res://work/map001/assets/03/K-CONCRETE-001/revision/production/textures/"
const E="res://work/map001/production/validation/concrete040-mip-policy-candidate-1230/"
var checks:Array=[]
var allrows:Array=[]
func gate(k:String,v:bool,d:Variant=null):
	checks.append({"check":k,"pass":v,"observed":d})
func digest(b:PackedByteArray)->String:
	var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func image_mip(im:Image,level:int)->Image:
	var data=im.get_data()
	var off=im.get_mipmap_offset(level)
	var end=data.size() if level==im.get_mipmap_count() else im.get_mipmap_offset(level+1)
	var w=maxi(1,im.get_width()>>level)
	var h=maxi(1,im.get_height()>>level)
	return Image.create_from_data(w,h,false,im.get_format(),data.slice(off,end))
func rgb8(c:Color)->Array:
	return [roundi(c.r*255),roundi(c.g*255),roundi(c.b*255)]
func _initialize():call_deferred("run")
func run():
	for role in ["BaseColor","NormalGL","Roughness","AO"]:
		var uri=B+"TEX_URB_Concrete_Cast_001_"+role+".png"
		var t=load(uri) as Texture2D
		var im:Image=t.get_image().duplicate() as Image
		var direct=Image.load_from_file(uri)
		var n=im.get_mipmap_count()
		var fmt=im.get_format()
		var m0=image_mip(im,0)
		var direct0=direct.duplicate() as Image
		direct0.convert(fmt)
		gate(role+" exact native candidate mip0 original source code bytes",m0.get_data()==direct0.get_data(),[m0.get_data().size(),digest(m0.get_data()),digest(direct0.get_data()),fmt])
		gate(role+" actual source 2048² and 11 lower mips",im.get_size()==Vector2i(2048,2048) and n==11,[str(im.get_size()),n])
		var cfg=ConfigFile.new();cfg.load(uri+".import")
		var normal=role=="NormalGL"
		gate(role+" actual candidate import policy exact role lossless and mips",cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")== (1 if normal else 2) and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","detect_3d/compress_to")==0)
		var ref=direct0.duplicate() as Image
		ref.generate_mipmaps(normal)
		var ref_count=ref.get_mipmap_count()
		gate(role+" independent native direct-source reference generates complete chain",ref_count==11,ref_count)
		var levels:Array=[]
		var prev=m0
		var matches=0
		for i in range(1,n+1):
			var v=image_mip(im,i);var ref_level=image_mip(ref,i)
			var w=v.get_width();var h=v.get_height()
			var same=v.get_data()==ref_level.get_data()
			if same:matches+=1
			var samples:Array=[];var seen={}
			for a in [0.0,.25,.5,.75,1.0]:
				for b in [0.0,.25,.5,.75,1.0]:
					var x=roundi((w-1)*a);var y=roundi((h-1)*b)
					var key=Vector2i(x,y)
					if seen.has(key):continue
					seen[key]=true
					var parents=[]
					for dy in [0,1]:
						for dx in [0,1]:
							parents.append(rgb8(prev.get_pixel(mini(prev.get_width()-1,x*2+dx),mini(prev.get_height()-1,y*2+dy))))
					samples.append({"xy":[x,y],"actual":rgb8(v.get_pixel(x,y)),"actual_four_parent_codes":parents})
			levels.append({"level":i,"size":[w,h],"actual_bytes":v.get_data().size(),"actual_sha256":digest(v.get_data()),"direct_native_reference_sha256":digest(ref_level.get_data()),"direct_reference_exact":same,"actual_sample_codes":samples})
			prev=v
		gate(role+" actual every lower mip matches direct-role native generated chain byte exact",matches==11,[matches,n])
		allrows.append({"role":role,"candidate_format":fmt,"mip0_width":im.get_width(),"mip0_height":im.get_height(),"actual_mip_count":n,"actual_levels":levels})
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var report={"scope":"Actual isolated native source imports and actual byte/sample mip readback, not graphics/GPU/target performance. Original source and sidecars unchanged.","engine":Engine.get_version_info(),"passed":passed,"count":checks.size(),"checks":checks,"actual_native_levels":allrows}
	var out=FileAccess.open(E+"actual-native-mip-role-candidate-receipt.json",FileAccess.WRITE);out.store_string(JSON.stringify(report))
	print("ACTUAL CONCRETE040 MIP POLICY ",passed,"/",checks.size())
	quit(0 if passed==checks.size() else 1)
