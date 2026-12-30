extends SceneTree
const S="res://work/map001/assets/03/"
const W="res://work/map001/assets/02/C-TABLE-003/r2-native/production/Map001/Props/C-TABLE-003/textures/"
const M="res://work/map001/assets/04/F-TWISTED_METAL-003/r2/author/stock/"
const G="res://work/map001/assets/01/A-WINDOW_FRAME-003/r1-holbeck/native/"
var rows:Array=[]
var facts:Dictionary={}
func gate(name:String,ok:bool,fact:Variant=null):
	rows.append({"check":name,"pass":ok,"observed":fact})
func sha(data:PackedByteArray)->String:
	var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(data);return h.finish().hex_encode()
func texture_read(t:Texture2D,path:String,expected_size:Vector2i,expected_mips:int)->Dictionary:
	if t==null:return {"valid":false}
	var i:Image=t.get_image()
	if i==null or i.is_empty():return {"valid":false}
	var fmt=i.get_format();var size=i.get_size();var mips=i.get_mipmap_count();var bytes=i.get_data().size()
	i.clear_mipmaps();i.convert(Image.FORMAT_RGB8);var native=i.get_data()
	var d=Image.load_from_file(path)
	if d==null or d.is_empty():return {"valid":false}
	var dfmt=d.get_format();d.convert(Image.FORMAT_RGB8)
	var direct=d.get_data()
	var cfg:=ConfigFile.new();var e=cfg.load(path+".import")
	var params= e==OK and cfg.get_value("params","compress/mode",-1)==0 and cfg.get_value("params","mipmaps/generate",false) and not cfg.get_value("params","process/normal_map_invert_y",true) and cfg.get_value("params","process/size_limit",-1)==0
	return {"valid":true,"path":t.resource_path,"dimensions":[size.x,size.y],"imported_format":fmt,"direct_format":dfmt,"mips":mips,"decoded_all_bytes":bytes,"direct_rgb_sha256":sha(direct),"native_rgb_sha256":sha(native),"exact_native_vs_direct":native==direct,"flags":params,"pass":t.resource_path==path and size==expected_size and mips==expected_mips and native==direct and params}
func _initialize():
	call_deferred("_run")
func _run():
	var wood=load(S+"K-WOOD-005/draft01/native/MAT_URB_Wood_FinePlanedInterior_005.tres")
	gate("wood actual native StandardMaterial3D",wood is StandardMaterial3D)
	if wood is StandardMaterial3D:
		gate("wood actual metric .8m period and repeat, no tint/metal",wood.uv1_scale.is_equal_approx(Vector3(1.25,1.25,1)) and wood.texture_repeat and wood.texture_filter==5 and wood.albedo_color==Color.WHITE and is_zero_approx(wood.metallic))
		gate("wood actual direct color/roughness/normal roles no fabricated AO or height",wood.normal_enabled and wood.roughness_texture_channel==0 and is_equal_approx(wood.normal_scale,1) and not wood.ao_enabled and not wood.heightmap_enabled)
		for r in [["color",wood.albedo_texture,"Wood092_Color.png"],["normal",wood.normal_texture,"Wood092_NormalGL.png"],["rough",wood.roughness_texture,"Wood092_Roughness.png"]]:
			var f=texture_read(r[1],W+r[2],Vector2i(1024,1024),10)
			gate("wood "+r[0]+" actual direct/import native level-zero code/mip exact",f.get("pass",false),f)
			if r[0]=="normal":facts["wood_original16_actual_native_normal"]=f
	var metal=load(S+"K-METAL-007/draft01/native/MAT_URB_Aluminum_ScratchedExtrusionPatch_007.tres")
	gate("metal actual native StandardMaterial3D",metal is StandardMaterial3D)
	if metal is StandardMaterial3D:
		gate("metal localized no repeat and no authored fake tint/height",not metal.texture_repeat and metal.texture_filter==5 and metal.albedo_color==Color.WHITE and not metal.heightmap_enabled and not metal.ao_enabled)
		gate("metal actual source channel and material parameters",is_equal_approx(metal.metallic,1) and metal.metallic_texture_channel==0 and metal.roughness_texture_channel==0 and metal.normal_enabled and is_equal_approx(metal.normal_scale,1) and is_equal_approx(metal.roughness,1))
		var roles=[["color",metal.albedo_texture,"aluminum_0_Color.png"],["normal",metal.normal_texture,"aluminum_0_NormalGL.png"],["rough",metal.roughness_texture,"aluminum_0_Roughness.png"],["metalness",metal.metallic_texture,"aluminum_0_Metalness.png"]]
		for r in roles:
			var f=texture_read(r[1],M+r[2],Vector2i(970,326),9)
			gate("metal "+r[0]+" actual direct/import native level-zero stock crop codes and mips exact",f.get("pass",false),f)
			var cfg=ConfigFile.new()
			var err=cfg.load(M+r[2]+".import")
			gate("metal "+r[0]+" exact actual declared new source import role",err==OK and cfg.get_value("params","compress/normal_map",0)==(1 if r[0]=="normal" else 2) and cfg.get_value("params","detect_3d/compress_to",-1)==0)
	var glass=load(S+"K-GLASS-003/draft01/native/MAT_URB_EtchedPrivacyScreenProxy_003.tres")
	var gp=load(S+"K-GLASS-003/draft01/native/PF_URB_EtchedPrivacy_DraftFixture.tscn")
	var clear=load(S+"K-GLASS-001/draft01/native/MAT_URB_ClearGlazingAngular_001.tres")
	var opaque=load(S+"K-GLASS-002/draft01/native/MAT_URB_BackPaintedSpandrel_002.tres")
	gate("etched glass actual native material/fixture and existing clear/opaque controls",glass is ShaderMaterial and gp is PackedScene and clear is ShaderMaterial and opaque is StandardMaterial3D)
	if glass is ShaderMaterial and gp is PackedScene and clear is ShaderMaterial and opaque is StandardMaterial3D:
		gate("etched glass actual new dedicated source shader screen mip proxy role",glass.shader!=null and glass.shader.code.contains("hint_screen_texture") and glass.shader.code.contains("textureLod(scene_opaque_snapshot,SCREEN_UV,blur_lod)") and glass.shader!=clear.shader)
		gate("etched glass actual parameters distinct from clear and opaque controls",absf(float(glass.get_shader_parameter("blur_lod"))-3.5)<.0001 and absf(float(glass.get_shader_parameter("diffuse_transmission_weight"))-.78)<.0001 and absf(float(glass.get_shader_parameter("surface_roughness"))-.60)<.0001 and absf(float(glass.get_shader_parameter("dielectric_ior"))-1.52)<.0001 and opaque.transparency==0 and float(clear.get_shader_parameter("surface_roughness"))<.2)
		var scene=gp.instantiate();root.add_child(scene)
		var found:Array=scene.find_children("*","MeshInstance3D",true,false)
		gate("etched glass actual two original native source panes",found.size()==2,found.size())
		var sizes:Array=[]
		for p in [1,2]:
			var path=G+"SM_URB_HolbeckGlassCassette%d_003.obj"%p
			var mesh=load(path)
			var n=scene.get_node("Pane%d"%p)
			var aabb:AABB=mesh.get_aabb()
			gate("etched glass pane %d exact original mesh identity/transform/material bind"%p,n.mesh==mesh and n.material_override==glass and n.transform.is_equal_approx(Transform3D.IDENTITY))
			gate("etched glass pane %d original actual 6mm thickness"%p,absf(aabb.size.z-.006)<.00001,[aabb.size.x,aabb.size.y,aabb.size.z])
			sizes.append([aabb.size.x,aabb.size.y,aabb.size.z])
		facts["actual_original_glass_panes"]=sizes
		gate("etched glass detached fixture no collider change",scene.find_children("*","CollisionObject3D",true,false).is_empty())
		if found.size()>0:
			var first=found[0];first.material_override=opaque
			var count=0
			for n in found:
				if n.material_override==glass:count+=1
			first.material_override=glass
			gate("etched glass deliberately wrong opaque material bind detected/restored",count==1 and first.material_override==glass,count)
		scene.free()
	var pass_count=0
	for row in rows:
		if row["pass"]:pass_count+=1
	var r={"scope":"Actual native Godot resource/material roles and source texture direct/import level-zero values, native source glass geometry identity; no GPU shader execution, actual optical approval or performance claims","engine":Engine.get_version_info(),"pass_count":pass_count,"count":rows.size(),"checks":rows,"facts":facts}
	var args=OS.get_cmdline_user_args()
	if args.size()>0:
		var f=FileAccess.open(args[0],FileAccess.WRITE)
		if f!=null:f.store_string(JSON.stringify(r,"\t"))
	print("ACTUAL NATIVE FOURTH WAVE MATERIAL ROLES ",pass_count,"/",rows.size())
	quit(0 if pass_count==rows.size() else 1)
