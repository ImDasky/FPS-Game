extends SceneTree
const S="res://work/map001/assets/03/"
const V="res://work/map001/production/validation/detail-damage-materials-fifth-wave-1230/"
const RAW="res://work/map001/assets/04/F-BRICK-005/r2/author/stock/grain_exposedEdge_n.png"
var checks:Array=[]
var meta:Dictionary={}
func gate(name:String,ok:bool,fact:Variant=null):
	checks.append({"check":name,"pass":ok,"observed":fact})
func sha(b:PackedByteArray)->String:
	var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func get_rgb(t:Texture2D)->PackedByteArray:
	if t==null:return PackedByteArray()
	var image:Image=t.get_image()
	if image==null or image.is_empty():return PackedByteArray()
	image.clear_mipmaps();image.convert(Image.FORMAT_RGB8)
	return image.get_data()
func read_texture(t:Texture2D,path:String,sz:Vector2i,normal:bool)->Dictionary:
	if t==null:return {"pass":false}
	var image:Image=t.get_image()
	if image==null or image.is_empty():return {"pass":false}
	var size=image.get_size();var mips=image.get_mipmap_count();var dtype=image.get_format();var full=image.get_data().size()
	image.clear_mipmaps();image.convert(Image.FORMAT_RGB8)
	var native=image.get_data()
	var direct:=Image.new()
	var decode=direct.load_png_from_buffer(FileAccess.get_file_as_bytes(path))
	if decode!=OK:return {"pass":false,"direct_decode_error":decode}
	var rawfmt=direct.get_format();direct.convert(Image.FORMAT_RGB8)
	var d=direct.get_data()
	var cfg:=ConfigFile.new();var err=cfg.load(path+".import")
	var flags=err==OK and cfg.get_value("params","compress/mode",-1)==0 and cfg.get_value("params","compress/normal_map",0)==(1 if normal else 2) and cfg.get_value("params","mipmaps/generate",false) and not cfg.get_value("params","process/normal_map_invert_y",true) and cfg.get_value("params","detect_3d/compress_to",-1)==0
	var expected_mips=floori(log(float(maxi(sz.x,sz.y)))/log(2.0))
	var invalid=0
	if normal:
		for i in range(0,native.size(),3):
			var x=int(native[i])*2-255;var y=int(native[i+1])*2-255
			if x*x+y*y>65025:invalid+=1
	return {"pass":t.resource_path==path and size==sz and native==d and mips==expected_mips and flags,"native_path":t.resource_path,"dimensions":[size.x,size.y],"native_format":dtype,"direct_format":rawfmt,"native_rgb_sha256":sha(native),"direct_rgb_sha256":sha(d),"native_mips":mips,"full_decoded_bytes":full,"actual_import_flags":flags,"actual_invalid_rg_count":invalid}
func _initialize():
	call_deferred("_run")
func _run():
	var d=JSON.parse_string(FileAccess.get_file_as_string(V+"draft-recipes-and-frozen-gates.json"))
	var precision=JSON.parse_string(FileAccess.get_file_as_string(V+"actual-independent-crop-role-precision.json"))
	var runtime_normal:Texture2D=null
	var raw=load(RAW)
	var raw_fact=read_texture(raw,RAW,Vector2i(337,123),true)
	gate("actual original raw sandstone normal native data exact, original invalid RG44 explicitly preserved",raw_fact.get("pass",false) and raw_fact.get("actual_invalid_rg_count",0)==44 and raw_fact.get("native_rgb_sha256","")==precision["native_direct_expected_raw_RGB_sha256"],raw_fact)
	for s in d["slots"]:
		var slot:String=s["id"]
		var mat=load(s["material_native_path"])
		var packed=load(s["native_metric_fixture"])
		gate(slot+" actual native StandardMaterial3D and real metric coupon packed resource",mat is StandardMaterial3D and packed is PackedScene)
		if not mat is StandardMaterial3D or not packed is PackedScene:continue
		var size=Vector2i(int(s["size"][0]),int(s["size"][1]))
		var width=float(s["physical_meter_domain"][0]);var height=float(s["physical_meter_domain"][1])
		var scale=Vector3(1.0/width,1.0/height,1.0)
		gate(slot+" actual dielectric color, normal, roughness and AO role settings, no fabricated height",mat.albedo_color==Color.WHITE and is_zero_approx(mat.metallic) and mat.normal_enabled and mat.ao_enabled and is_equal_approx(mat.normal_scale,1.0) and mat.roughness_texture_channel==0 and mat.ao_texture_channel==0 and not mat.heightmap_enabled)
		gate(slot+" actual metric scale and non-repeating local material",mat.uv1_scale.is_equal_approx(scale) and not mat.texture_repeat and mat.texture_filter==5,[str(mat.uv1_scale),mat.texture_repeat,mat.texture_filter])
		var roles=[["c",mat.albedo_texture,false],["n",mat.normal_texture,true],["r",mat.roughness_texture,false],["a",mat.ao_texture,false]]
		for role in roles:
			var f=read_texture(role[1],s["runtime_map_paths"][role[0]],size,role[2])
			gate(slot+" actual imported "+role[0]+" original code/direct mip exact and explicit flags",f.get("pass",false),f)
			if role[0]=="n":
				gate(slot+" native normal RG valid disk",f.get("actual_invalid_rg_count",-1)==0,f.get("actual_invalid_rg_count",-1))
				if slot.ends_with("001"):
					runtime_normal=role[1]
					gate(slot+" corrected normal expected exact original-local derivative RGB native codes",f.get("native_rgb_sha256","")==precision["native_direct_expected_corrected_RGB_sha256"])
			if slot.ends_with("001") and role[0]=="r":
				gate(slot+" roughness original PNG16 actual native nearest8 vs truncation precision",f.get("native_rgb_sha256","")==precision["roughness_nearest8_expected_RGB_sha256"] and f.get("native_rgb_sha256","")!=precision["roughness_truncate8_expected_RGB_sha256"])
		var scene=packed.instantiate();root.add_child(scene)
		var node=scene.get_node("MetricUV")
		var mesh:Mesh=node.mesh
		var a=mesh.get_aabb()
		gate(slot+" actual native material assigned, coupon physical width/height and no fabricated collider",node.material_override==mat and absf(a.size.x-width)<.000001 and absf(a.size.y-height)<.000001 and scene.find_children("*","CollisionObject3D",true,false).is_empty(),[str(a.size),width,height])
		var minuv:=Vector2(INF,INF);var maxuv:=Vector2(-INF,-INF);var triangles=0;var minz=INF;var maxz=-INF
		for i in mesh.get_surface_count():
			var data=mesh.surface_get_arrays(i)
			var uvs:PackedVector2Array=data[Mesh.ARRAY_TEX_UV]
			var inds=data[Mesh.ARRAY_INDEX]
			var verts=data[Mesh.ARRAY_VERTEX]
			triangles+=(inds.size() if inds!=null and inds.size()>0 else verts.size())/3
			for vertex in verts:
				minz=minf(minz,vertex.z);maxz=maxf(maxz,vertex.z)
			for u in uvs:
				minuv=minuv.min(u);maxuv=maxuv.max(u)
		gate(slot+" actual indexed native planar vertices zero thickness (AABB padding separate diagnostic)",absf(minz)<0.00000001 and absf(maxz)<0.00000001,{"indexed_min_z_m":minz,"indexed_max_z_m":maxz,"native_aabb_proxy_z_padding_m":a.size.z,"original_strict_aabb_proxy_gate_result":absf(a.size.z)<.000001})
		var mapped_min=minuv*Vector2(mat.uv1_scale.x,mat.uv1_scale.y)
		var mapped_max=maxuv*Vector2(mat.uv1_scale.x,mat.uv1_scale.y)
		gate(slot+" actual explicit meter-UV coupon spans source full crop normalized, two-triangle data test",minuv.distance_to(Vector2.ZERO)<.000001 and maxuv.distance_to(Vector2(width,height))<.000001 and mapped_min.distance_to(Vector2.ZERO)<.00001 and mapped_max.distance_to(Vector2.ONE)<.00001 and triangles==2,{"meter_uv_min":str(minuv),"meter_uv_max":str(maxuv),"mapped_uv_min":str(mapped_min),"mapped_uv_max":str(mapped_max),"triangles":triangles})
		# Deliberate actual wrong metric material; restored without changing original shared asset.
		var bad=mat.duplicate(false)
		bad.uv1_scale=Vector3.ONE
		node.material_override=bad
		var incorrect=maxuv*Vector2(bad.uv1_scale.x,bad.uv1_scale.y)
		node.material_override=mat
		gate(slot+" deliberate wrong unit UV negative detected and original binder restored",incorrect.distance_to(Vector2.ONE)>.10 and node.material_override==mat,str(incorrect))
		scene.free()
	if raw is Texture2D and runtime_normal!=null:
		var a=get_rgb(raw);var b=get_rgb(runtime_normal)
		var changed=0;var valid_changed=0;var invalid_unchanged=0;var nd=0
		if a.size()==b.size():
			for i in range(0,a.size(),3):
				var x=int(a[i])*2-255;var y=int(a[i+1])*2-255
				var x2=int(b[i])*2-255;var y2=int(b[i+1])*2-255
				var bad=x*x+y*y>65025
				var change=a[i]!=b[i] or a[i+1]!=b[i+1] or a[i+2]!=b[i+2]
				if change:changed+=1
				if change and not bad:valid_changed+=1
				if bad and not change:invalid_unchanged+=1
				if x2*x2+y2*y2>65025:nd+=1
		gate("actual native raw/derived RG correction only exact original 44 invalid pixel coordinates, valid RGB all unchanged, corrected disk0",a.size()==b.size() and changed==44 and valid_changed==0 and invalid_unchanged==0 and nd==0,[changed,valid_changed,invalid_unchanged,nd,a.size()])
	var passed=0
	for q in checks:
		if q["pass"]:passed+=1
	var report={"scope":"Actual Godot native material roles and direct/import decoded texture values; actual metric flat evidence coupon UV/scale; original invalid guard/source-only map separate. No damage geometry appearance or graphical GPU proof.","engine":Engine.get_version_info(),"pass_count":passed,"count":checks.size(),"checks":checks}
	var args=OS.get_cmdline_user_args()
	if args.size()>0:
		var f=FileAccess.open(args[0],FileAccess.WRITE)
		if f!=null:f.store_string(JSON.stringify(report,"\t"))
	print("ACTUAL NATIVE DETAIL MATERIAL ROLE DRAFTS ",passed,"/",checks.size())
	quit(0 if passed==checks.size() else 1)
