extends SceneTree
const S="res://work/map001/assets/03/"
const G="res://work/map001/assets/01/A-WALL-006/r1/native/"
const W="res://work/map001/assets/03/K-CONCRETE-007/r1/production/"
var checks:Array=[]
var info:Dictionary={}
func gate(name:String,ok:bool,fact:Variant=null):
	checks.append({"check":name,"pass":ok,"observed":fact})
func sha(data:PackedByteArray)->String:
	var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(data);return h.finish().hex_encode()
func texdata(t:Texture2D,fmt:Image.Format)->Dictionary:
	if t==null:return {"valid":false}
	var im:Image=t.get_image()
	if im==null or im.is_empty():return {"valid":false}
	var mips=im.get_mipmap_count();var size=im.get_size();var bytes=im.get_data().size()
	im.clear_mipmaps();im.convert(fmt)
	return {"valid":true,"sha256":sha(im.get_data()),"size":[size.x,size.y],"mips":mips,"decoded_all_bytes":bytes}
func alpha_metrics(img:Image)->Dictionary:
	var i=img.duplicate()
	i.clear_mipmaps();i.convert(Image.FORMAT_RGBA8)
	var d=i.get_data()
	var nonzero=0;var opaque=0;var partial=0
	for j in range(3,d.size(),4):
		if d[j]>0:nonzero+=1
		if d[j]==255:opaque+=1
		if d[j]>0 and d[j]<255:partial+=1
	var n=i.get_width()*i.get_height()
	var corners=[int(d[3]),int(d[(i.get_width()-1)*4+3]),int(d[(n-i.get_width())*4+3]),int(d[n*4-1])]
	return {"n":n,"alpha_nonzero":nonzero,"opaque":opaque,"partial_alpha":partial,"coverage":float(nonzero)/n,"corner_alpha":corners,"rgba_hash":sha(d)}
func _initialize():
	call_deferred("_run")
func _run():
	var glass=load(S+"K-GLASS-002/draft01/native/MAT_URB_BackPaintedSpandrel_002.tres")
	var gp=load(S+"K-GLASS-002/draft01/native/PF_URB_BackPaintedSpandrel_DraftFixture.tscn")
	var gold=load(G+"MAT_URB_SeatedCommercialGlass_006.tres")
	gate("spandrel actual native material, original clear control and fixture",glass is StandardMaterial3D and gp is PackedScene and gold is StandardMaterial3D)
	if glass is StandardMaterial3D and gp is PackedScene and gold is StandardMaterial3D:
		gate("spandrel opaque dielectric distinct from exact original clear material",glass.transparency==0 and is_equal_approx(glass.albedo_color.a,1.0) and is_zero_approx(glass.metallic) and gold.transparency==1 and is_equal_approx(gold.albedo_color.a,.16),[glass.transparency,glass.albedo_color.a,gold.transparency,gold.albedo_color.a])
		gate("spandrel actual authored base and clear coating params",glass.clearcoat_enabled and is_equal_approx(glass.clearcoat,.62) and is_equal_approx(glass.clearcoat_roughness,.08) and is_equal_approx(glass.roughness,.18) and is_equal_approx(glass.metallic_specular,.52),[glass.clearcoat_enabled,glass.clearcoat,glass.clearcoat_roughness,glass.roughness,glass.metallic_specular])
		gate("spandrel homogeneous coating does not pretend fabricated texture/height",glass.albedo_texture==null and glass.normal_texture==null and not glass.heightmap_enabled)
		var scene=gp.instantiate();root.add_child(scene)
		var found:Array=scene.find_children("*","MeshInstance3D",true,false)
		gate("spandrel actual 2 original mesh fixture nodes",found.size()==2,found.size())
		var rec:Array=[]
		for p in [1,2]:
			var resource="res://work/map001/assets/01/A-WINDOW_FRAME-003/r1-holbeck/native/SM_URB_HolbeckGlassCassette%d_003.obj"%p
			var mesh=load(resource)
			var n=scene.get_node("Pane%d"%p)
			var aabb:AABB=mesh.get_aabb()
			gate("spandrel pane %d exact original native mesh/material/transform"%p,n.mesh==mesh and n.material_override==glass and n.transform.is_equal_approx(Transform3D.IDENTITY),mesh.resource_path)
			gate("spandrel pane %d actual source 6mm thickness"%p,absf(aabb.size.z-.006)<.00001,[aabb.size.x,aabb.size.y,aabb.size.z])
			rec.append({"pane":p,"size":[aabb.size.x,aabb.size.y,aabb.size.z]})
		info["actual_original_holbeck_panes_m"]=rec
		gate("spandrel no collision introduced",scene.find_children("*","CollisionObject3D",true,false).is_empty())
		if found.size()>0:
			var first=found[0];first.material_override=gold
			var c=0
			for q in found:
				if q.material_override==glass:c+=1
			first.material_override=glass
			gate("spandrel deliberate clear/opaque material misbinding rejected and restored",c==1 and first.material_override==glass,c)
		scene.free()
	var stock=load(W+"PF_Tavernell_PhysicalSurfacePeriod.tscn")
	var sm=load(W+"MAT_Tavernell_Physical.tres")
	gate("original actual Tavernell source fixture and material",stock is PackedScene and sm is StandardMaterial3D)
	if not stock is PackedScene or not sm is StandardMaterial3D:
		_finish();return
	var control=stock.instantiate()
	root.add_child(control)
	var cm:Dictionary={}
	for n in control.find_children("*","MeshInstance3D",true,false):
		cm[str(control.get_path_to(n))]=n
	gate("original wall control 8 native source meshes and no collision fixture",cm.size()==8 and control.find_children("*","CollisionObject3D",true,false).is_empty(),cm.size())
	var roles=[
		["base_color",sm.albedo_texture,"TEX_Tavernell_CastPanelAlbedo.jpg","734929d0aec3ff837c1cbad33ea63f26f5bc413ed09202eb60960064f8c04999"],
		["base_normal",sm.normal_texture,"TEX_Tavernell_ResidualNormalGL.png","dbf56a4f6b0ac0f2ceba466b3d66c07d4b0d3ea2392943e9228f0dfe784d7404"],
		["base_orm",sm.roughness_texture,"TEX_Tavernell_ORM.png","b135593660ea1168c62487fd79ecd72c0aa149f6fd45e0ea98533a8a0015634e"]
	]
	gate("original exact channel roles reference",sm.roughness_texture==sm.ao_texture and sm.roughness_texture_channel==1 and sm.ao_texture_channel==0 and absf(sm.metallic_specular-.45)<.0001)
	for r in roles:
		var fact=texdata(r[1],Image.FORMAT_RGB8)
		gate("shared real wall native exact stock RGB mip0 "+r[0],fact.get("valid",false) and r[1].resource_path==W+r[2] and fact.get("size",[])==[2048,2048] and fact.get("mips",0)==11 and fact.get("sha256","")==r[3],fact)
	var defs=[
		["L-ORIGINAL_GRAFFITI-002","RiverRemembersChalk","TEX_URB_RiverRemembers_OriginalMark_002.svg",0,Vector2(.42,1209.0/2048),Vector2(.40,.20),Vector2i(560,280),.05,.45,.69,.94,"L-ORIGINAL_GRAFFITI-001","TEX_URB_GrowHere_OriginalStencil_001.svg"],
		["L-ORIGINAL_POSTER-002","LostMisoNotice","TEX_URB_LostMiso_OriginalNotice_002.svg",1,Vector2(.68,625.5/2048),Vector2(.16,.24),Vector2i(512,768),.62,.95,.97,.86,"L-ORIGINAL_POSTER-001","TEX_URB_RepairDay_OriginalNotice_001.svg"]
	]
	var mats:Array=[]
	var native_art:Array=[]
	for d in defs:
		var path=S+d[0]+"/draft01/native/"
		var mat=load(path+"MAT_URB_"+d[1]+"_002.tres")
		var fp=load(path+"PF_URB_"+d[1]+"_DraftFixture.tscn")
		gate(d[0]+" actual shader material and packed native fixture resource",mat is ShaderMaterial and fp is PackedScene)
		if not mat is ShaderMaterial or not fp is PackedScene:continue
		mats.append(mat)
		gate(d[0]+" exact distinct native coating/metric placement",mat.get_shader_parameter("film_kind")==d[3] and mat.get_shader_parameter("center_uv").is_equal_approx(d[4]) and mat.get_shader_parameter("extent_m").is_equal_approx(d[5]))
		gate(d[0]+" actual distinct matte film strength and roughness settings",absf(float(mat.get_shader_parameter("strength"))-d[9])<.00001 and absf(float(mat.get_shader_parameter("film_roughness"))-d[10])<.00001)
		for r in roles:
			gate(d[0]+" exact shared original texture resource "+r[0],mat.get_shader_parameter(r[0])==r[1])
		var art=mat.get_shader_parameter("overlay_art")
		gate(d[0]+" actual distinct native original SVG texture resource",art is Texture2D and art.resource_path==path+d[2])
		if art is Texture2D:
			var im:Image=art.get_image()
			var facts=alpha_metrics(im)
			var direct:=Image.new()
			var direct_err=direct.load_svg_from_buffer(FileAccess.get_file_as_bytes(path+d[2]),1.0)
			var direct_facts=alpha_metrics(direct) if direct_err==OK else {}
			var cfg:=ConfigFile.new();var ie:=cfg.load(path+d[2]+".import")
			var flags=ie==OK and cfg.get_value("params","compress/mode",-1)==0 and cfg.get_value("params","mipmaps/generate",false) and not cfg.get_value("params","process/fix_alpha_border",true) and cfg.get_value("params","detect_3d/compress_to",-1)==0
			gate(d[0]+" actual native direct SVG versus imported mip0 exact RGBA, lossless mips",direct_err==OK and facts["rgba_hash"]==direct_facts.get("rgba_hash","") and im.get_size()==d[6] and im.has_mipmaps() and flags,{"native":facts,"direct":direct_facts,"mips":im.get_mipmap_count(),"flags":flags})
			gate(d[0]+" actual source alpha distinct occupancy and clear corners",facts.coverage>=d[7] and facts.coverage<=d[8] and facts.corner_alpha==[0,0,0,0] and facts.partial_alpha>0,facts)
			var oldart=load(S+d[11]+"/draft01/native/"+d[12])
			if oldart is Texture2D:
				var oa:Image=oldart.get_image()
				oa.clear_mipmaps();oa.convert(Image.FORMAT_RGBA8)
				var na:Image=im.duplicate();na.clear_mipmaps();na.convert(Image.FORMAT_RGBA8)
				var o=oa.get_data();var a=na.get_data();var intersection=0;var union=0;var alpha_diff=0
				if o.size()==a.size():
					for j in range(3,a.size(),4):
						if o[j]!=a[j]:alpha_diff+=1
						if o[j]>127 and a[j]>127:intersection+=1
						if o[j]>127 or a[j]>127:union+=1
				gate(d[0]+" actual different alpha geometry and original artwork vs first existing slot",oldart!=art and alpha_diff>1000 and union>0 and facts["rgba_hash"]!=sha(o),{"alpha_difference_pixels":alpha_diff,"opaque_intersection_over_union":float(intersection)/maxi(union,1)})
			else:
				gate(d[0]+" actual prior distinct original artwork comparison",false)
			native_art.append(art)
		var node=fp.instantiate()
		root.add_child(node)
		var nroot=node.get_node("OriginalReceiver")
		var found:Array=nroot.find_children("*","MeshInstance3D",true,false)
		var exact=0;var bound=0;var original_ok=0
		for n in found:
			var other=cm.get(str(nroot.get_path_to(n)))
			if other!=null and n.mesh==other.mesh and n.global_transform.is_equal_approx(other.global_transform) and is_equal_approx(n.visibility_range_begin,other.visibility_range_begin) and is_equal_approx(n.visibility_range_end,other.visibility_range_end):exact+=1
			if n.material_override==mat:bound+=1
			if other!=null and other.material_override==sm:original_ok+=1
		gate(d[0]+" actual original 8 wall mesh resource/transform/LOD preserved",exact==8 and found.size()==8,[exact,found.size()])
		gate(d[0]+" actual native material binds all 8, original untouched",bound==8 and original_ok==8,[bound,original_ok])
		gate(d[0]+" no collision added to original surface fixture",node.find_children("*","CollisionObject3D",true,false).is_empty())
		if found.size()>0:
			var n=found[0];n.material_override=sm
			var b=0
			for q in found:
				if q.material_override==mat:b+=1
			n.material_override=mat
			gate(d[0]+" deliberate material bind omission detected and restored",b==7 and n.material_override==mat,b)
		node.free()
	gate("two distinct original art native resources, shared shader separate film roles",mats.size()==2 and native_art.size()==2 and mats[0].shader==mats[1].shader and mats[0].get_shader_parameter("film_kind")!=mats[1].get_shader_parameter("film_kind") and native_art[0]!=native_art[1])
	control.free()
	_finish()
func _finish():
	var passed=0
	for row in checks:
		if row["pass"]:passed+=1
	var report={"scope":"Actual Godot native resources and imported artwork code readback, original native mesh identity/fixture bindings, no GPU shader execution or optical approval","engine":Engine.get_version_info(),"pass_count":passed,"count":checks.size(),"checks":checks,"info":info}
	var args=OS.get_cmdline_user_args()
	if args.size()>0:
		var f=FileAccess.open(args[0],FileAccess.WRITE)
		if f!=null:f.store_string(JSON.stringify(report,"\t"))
	print("ACTUAL NATIVE SPANDREL AND WALL GRAPHICS ",passed,"/",checks.size())
	quit(0 if passed==checks.size() else 1)
