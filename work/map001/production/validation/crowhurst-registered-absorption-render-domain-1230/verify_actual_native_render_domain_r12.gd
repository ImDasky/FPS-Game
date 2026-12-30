extends SceneTree
func _initialize():call_deferred("run")
var checks=[]
func gate(k,v,d=""):checks.append({"name":k,"pass":bool(v),"detail":str(d)})
func digest(im,fmt):
	var x=im.duplicate()
	x.clear_mipmaps()
	x.convert(fmt)
	var h=HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(x.get_data())
	return h.finish().hex_encode()
func run():
	var base=OS.get_cmdline_user_args()[0]
	var f=base+"/L-RUST_STAIN-001/r1/production/"
	var f11=base+"/L-RUST_STAIN-001/r12/production/"
	var tav=base+"/K-CONCRETE-007/r1/production/"
	var con=base+"/K-CONCRETE-001/revision/production/textures/"
	var dec=load(f+"PF_Crowhurst_ActualOchreStreak_Decal.tscn").instantiate()
	var c=load(f+"TEX_Crowhurst_ActualOchreStreak_AlbedoAlpha.png")
	var o=load(f+"TEX_Crowhurst_ActualOchreStreak_ORM.png")
	gate("actual native decal and authentic textures",dec is Decal and dec.texture_albedo==c and dec.texture_orm==o and dec.texture_normal==null and dec.texture_emission==null)
	gate("real declared source dimension and fade",dec.size.distance_to(Vector3(.100599101,.028,.113943879))<.000001 and dec.distance_fade_enabled and dec.distance_fade_begin==10. and dec.distance_fade_length==6. and dec.cull_mask==1,dec.size)
	gate("actual native vertical projection toward -Z and UV top to bottom", (dec.transform.basis*Vector3(0,-1,0)).distance_to(Vector3(0,0,-1))<.00001 and (dec.transform.basis*Vector3(0,0,1)).distance_to(Vector3(0,-1,0))<.00001,dec.transform.basis)
	var im=c.get_image();var orm=o.get_image();var exp=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	gate("native exact 98x111 mip resources",im.get_size()==Vector2i(98,111) and orm.get_size()==im.get_size() and im.has_mipmaps() and orm.has_mipmaps())
	gate("native source decoded RGBA exact",digest(im,Image.FORMAT_RGBA8)==exp.rgba,digest(im,Image.FORMAT_RGBA8))
	gate("native source ORM decoded exact",digest(orm,Image.FORMAT_RGB8)==exp.orm,digest(orm,Image.FORMAT_RGB8))
	var cnt=0;var mx=0;var border=0;var invalid=0
	for y in range(111):
		for x in range(98):
			var a=int(round(im.get_pixel(x,y).a*255.));var p=orm.get_pixel(x,y)
			if a>0:cnt+=1
			mx=max(mx,a)
			if (x==0 or y==0 or x==97 or y==110) and a!=0:border+=1
			if abs(p.r-1.)>.0001 or abs(p.b)>.0001:invalid+=1
	gate("actual mask exact count maximum and zero border",cnt==1343 and mx==230 and border==0,[cnt,mx,border])
	gate("dielectric thin optical residue, neutral not dark AO",invalid==0,invalid)
	var regular=load(tav+"PF_Tavernell_PhysicalSurfacePeriod.tscn").instantiate()
	var wetlook=load(f11+"PF_Crowhurst_TavernellReceiver.tscn").instantiate()
	gate("actual physical 8 native mesh sections and unchanged vertical receiver root",regular.get_child_count()==8 and wetlook.get_child_count()==8 and regular.transform==wetlook.transform,wetlook.transform)
	for n in regular.get_children():
		var dst=wetlook.get_node(NodePath(String(n.name)))
		gate("native exact mesh and physical transform and LOD "+str(n.name),dst.mesh==n.mesh and dst.transform==n.transform and dst.visibility_range_begin==n.visibility_range_begin and dst.visibility_range_end==n.visibility_range_end)
		var m=dst.material_override;var old=n.material_override
		if String(n.name) in ["Tile00Near","Tile00Far"]:
			gate("actual same stock color, normals, roughness and AO with local runoff "+str(n.name),m is ShaderMaterial and m.get_shader_parameter("base_color")==old.albedo_texture and m.get_shader_parameter("base_normal")==old.normal_texture and m.get_shader_parameter("base_roughness")==old.roughness_texture and m.get_shader_parameter("base_ao")==old.ao_texture and m.get_shader_parameter("stain_color")==c and m.get_shader_parameter("stain_orm")==o)
		else:gate("untouched stock material "+str(n.name),m==old)
	var w=load(f11+"PF_Crowhurst_Concrete040Receiver.tscn").instantiate();var m=w.material_override
	gate("actual native 1.4m vertical probe receiver",w.mesh is PlaneMesh and w.mesh.size==Vector2(1.4,1.4) and (w.transform.basis*Vector3.UP).distance_to(Vector3(0,0,1))<.00001)
	gate("actual concrete source RGBA resource dependence",m.get_shader_parameter("base_color")==load(con+"TEX_URB_Concrete_Cast_001_BaseColor.png") and m.get_shader_parameter("base_normal")==load(con+"TEX_URB_Concrete_Cast_001_NormalGL.png") and m.get_shader_parameter("base_roughness")==load(con+"TEX_URB_Concrete_Cast_001_Roughness.png") and m.get_shader_parameter("base_ao")==load(con+"TEX_URB_Concrete_Cast_001_AO.png"))
	gate("same actual residue stamp on second true concrete source",m.get_shader_parameter("stain_color")==c and m.get_shader_parameter("stain_orm")==o and m.get_shader_parameter("receiver_period_m")==Vector2(1.4,1.4))
	var uniforms=[]
	for v in m.shader.get_shader_uniform_list():uniforms.append(str(v.name))
	gate("actual compatible shader named parameters with locked vertical direction",uniforms.has("stamp_center_uv") and uniforms.has("stamp_extent_m") and uniforms.has("stain_color") and uniforms.has("stain_orm") and not uniforms.has("stamp_angle_rad"),uniforms)
	gate("native explicit actual constant measured linear absorption ratio",m.get_shader_parameter("measured_absorption_ratio_linear").distance_to(Vector3(.9875054016,.8766463993,.7151094999))<.000001 and uniforms.has("measured_absorption_ratio_linear") and not uniforms.has("measured_clean_reference_linear"))
	var materials=[["Tavernell",wetlook.get_node("Tile00Near").material_override],["Concrete040",m]]
	for pair in materials:
		var label=pair[0]
		var cand=pair[1]
		var prior=load(base+"/L-RUST_STAIN-001/r11/production/MAT_Crowhurst_"+label+".tres")
		var exact=true
		for u in ["base_color","base_normal","base_roughness","base_ao","stain_color","stain_orm","base_roughness_weights","base_ao_weights","receiver_period_m","stamp_center_uv","stamp_extent_m","stamp_strength","receiver_specular"]:
			exact=exact and prior.get_shader_parameter(u)==cand.get_shader_parameter(u)
		gate(label+" exact original native geometry-dependent UV and PBR/mask parameters, only ratio domain corrected",exact)
		gate(label+" shared measured constant attenuation ratio matches actual original source",cand.get_shader_parameter("measured_absorption_ratio_linear").distance_to(Vector3(.9875054016,.8766463993,.7151094999))<.000001)
		for param in ["base_color","base_normal","base_roughness","base_ao"]:
			var tex:Texture2D=cand.get_shader_parameter(param)
			var actual:Image=tex.get_image()
			if actual==null:
				gate(label+" "+param+" actual native source texture decode",false);continue
			var original=Image.load_from_file(tex.resource_path)
			var fmt=Image.FORMAT_RGB8
			gate(label+" "+param+" actual imported source RGB8 byte exact + mip chain",digest(actual,fmt)==digest(original,fmt) and actual.has_mipmaps(),[tex.resource_path,actual.get_size(),actual.get_mipmap_count()])
	var count=0
	for ch in checks:
		if ch.pass:count+=1
		else:print("FAIL ",ch)
	var r={"engine":Engine.get_version_info().string,"scope":"Actual headless native Decal/resource and GL Compatibility receiver shader import/parameter readback; not a native graphical support, pixel or GPU performance claim.","total":checks.size(),"passed":count,"checks":checks}
	var out=FileAccess.open("res://work/map001/production/validation/crowhurst-registered-absorption-render-domain-1230/actual-native-domain-r12.json",FileAccess.WRITE);out.store_string(JSON.stringify(r,"  "));print("Crowhurst R12 ",count,"/",checks.size());w.free();wetlook.free();regular.free();dec.free();quit(0 if count==checks.size()else 1)
