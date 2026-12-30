extends SceneTree
func _initialize():call_deferred("run")
var checks=[]
func gate(name,p,detail=""):checks.append({"name":name,"pass":bool(p),"detail":str(detail)})
func data_hash(im):
	var a=im.duplicate()
	a.clear_mipmaps()
	var h=HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(a.get_data())
	return h.finish().hex_encode()
func run():
	var rootdir=OS.get_cmdline_user_args()[0]
	var folder=rootdir+"/L-DIRT_STAIN-001/r1/production/"
	var c=rootdir+"/K-CERAMIC_TILE-002/r1/production/"
	var t=rootdir+"/K-CONCRETE-001/revision/production/textures/"
	var decal=load(folder+"PF_Hartward_PartialFootprint_Decal.tscn").instantiate()
	var tex=load(folder+"TEX_Hartward_PartialDirtFootprint_AlbedoAlpha.png")
	var orm=load(folder+"TEX_Hartward_PartialDirtFootprint_ORM.png")
	gate("standalone actual native Decal resource",decal is Decal and decal.texture_albedo==tex and decal.texture_orm==orm and decal.texture_normal==null and decal.texture_emission==null)
	gate("true original photo scale tiny projected volume",decal.size.distance_to(Vector3(.1765625,.024,.1898046875))<.000001 and decal.normal_fade>.5 and decal.distance_fade_enabled and decal.distance_fade_begin==12. and decal.distance_fade_length==6. and decal.cull_mask==1,decal.size)
	var im=tex.get_image();var rm=orm.get_image()
	gate("actual 160x172 with mips",im.get_size()==Vector2i(160,172) and rm.get_size()==im.get_size() and im.has_mipmaps() and rm.has_mipmaps())
	var expected=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	var ir=im.duplicate();ir.convert(Image.FORMAT_RGBA8);var rr=rm.duplicate();rr.convert(Image.FORMAT_RGB8)
	gate("actual native exact lexical RGBA level zero",data_hash(ir)==expected.rgba,data_hash(ir))
	gate("actual native exact ORM RGB level zero",data_hash(rr)==expected.orm,data_hash(rr))
	var hits=0;var border=0;var min_a=255;var max_a=0;var bad=0
	for y in range(172):
		for x in range(160):
			var a=int(round(im.get_pixel(x,y).a*255.))
			var q=rm.get_pixel(x,y)
			if a>0:hits+=1
			if (x==0 or x==159 or y==0 or y==171) and a!=0:border+=1
			min_a=min(min_a,a);max_a=max(max_a,a)
			if abs(q.r-1.)>.0001 or abs(q.b)>.0001:bad+=1
	gate("actual nonzero opacity and clean zero border",hits==15563 and min_a==0 and max_a==219 and border==0,[hits,min_a,max_a,border])
	gate("dielectric neutral AO, no fake occlusion",bad==0,bad)
	var b=load(c+"PF_Bramridge_OpticalTierFloorPeriod.tscn").instantiate()
	var q=load(folder+"PF_Hartward_BramridgeReceiver.tscn").instantiate()
	gate("32 unchanged physical native sections",q.get_child_count()==32 and b.get_child_count()==32)
	for n in b.get_children():
		var dst=q.get_node(NodePath(String(n.name)))
		gate("native exact geometry/transform/tier "+str(n.name),dst.mesh==n.mesh and dst.transform==n.transform and dst.visibility_range_begin==n.visibility_range_begin and dst.visibility_range_end==n.visibility_range_end)
		var m=dst.material_override
		if String(n.name) in ["Tile11Near","Tile11Far"]:
			var stock=n.material_override
			gate("actual source color/normal/rough/AO and only stamp "+str(n.name),m is ShaderMaterial and m.get_shader_parameter("base_color")==stock.albedo_texture and m.get_shader_parameter("base_normal")==stock.normal_texture and m.get_shader_parameter("base_roughness")==stock.roughness_texture and m.get_shader_parameter("base_ao")==stock.ao_texture and m.get_shader_parameter("dirt_color")==tex and m.get_shader_parameter("dirt_orm")==orm and m.get_shader_parameter("receiver_period_m")==Vector2(2.26,2.26))
		else:gate("unchanged source material "+str(n.name),m==n.material_override)
	var plane=load(folder+"PF_Hartward_Concrete040Receiver.tscn").instantiate()
	var mat=plane.material_override
	gate("actual Concrete040 1.4m plane",plane.mesh is PlaneMesh and plane.mesh.size==Vector2(1.4,1.4))
	gate("same exact original concrete RG texture references",mat.get_shader_parameter("base_color")==load(t+"TEX_URB_Concrete_Cast_001_BaseColor.png") and mat.get_shader_parameter("base_roughness")==load(t+"TEX_URB_Concrete_Cast_001_Roughness.png") and mat.get_shader_parameter("base_ao")==load(t+"TEX_URB_Concrete_Cast_001_AO.png") and mat.get_shader_parameter("base_normal")==load(t+"TEX_URB_Concrete_Cast_001_NormalGL.png"))
	gate("same decal for two distinct native receivers",mat.get_shader_parameter("dirt_color")==tex and mat.get_shader_parameter("dirt_orm")==orm and mat.get_shader_parameter("receiver_period_m")==Vector2(1.4,1.4))
	var ul=[]
	for u in mat.shader.get_shader_uniform_list():ul.append(str(u.name))
	gate("actual native resource shader uniforms",ul.has("stamp_strength") and ul.has("stamp_center_uv") and ul.has("stamp_extent_m") and ul.has("base_normal") and ul.has("base_ao"),ul)
	var count=0
	for e in checks:
		if e.pass:count+=1
		else:print("FAIL ",e)
	var outcome={"engine":Engine.get_version_info().string,"renderer_selected":str(ProjectSettings.get_setting("rendering/renderer/rendering_method")),"passed":count,"total":checks.size(),"scope":"Headless actual native source resource and uniform readback. No native graphical Decal support, shader visual parity or performance claims.","checks":checks}
	var f=FileAccess.open("res://decal-result.json",FileAccess.WRITE);f.store_string(JSON.stringify(outcome,"  "));print("Hartward ",count,"/",checks.size());plane.free();q.free();b.free();decal.free();quit(0 if count==checks.size()else 1)
