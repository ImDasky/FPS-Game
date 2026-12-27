extends SceneTree
# Direct test of exactly restored materials and all their on-disk samplers in one clean Godot 4.8 host.
var errors:Array=[]
var detail:Array=[]
var bound_paths:Dictionary={}
func ok(name:String,pass_:bool):if not pass_:errors.append(name)
func level(img:Image)->PackedByteArray:
	var c=img.duplicate() as Image
	if c.has_mipmaps():c.clear_mipmaps()
	c.convert(Image.FORMAT_RGBA8)
	return c.get_data()
func hs(b:PackedByteArray)->String:
	var p=HashingContext.new();p.start(HashingContext.HASH_SHA256);p.update(b);return p.finish().hex_encode()
func _initialize():call_deferred("run")
func run():
	var f=FileAccess.open("res://foundation_expected.json",FileAccess.READ);var expected=JSON.parse_string(f.get_as_text());f.close()
	for id in expected:
		var e:Dictionary=expected[id];var mat=load("res://"+str(e["material"])) as StandardMaterial3D
		ok(id+" native material loaded",mat!=null)
		if mat==null:continue
		var rr=[];var fields={"BaseColor":mat.albedo_texture,"NormalGL":mat.normal_texture,"Roughness":mat.roughness_texture,"AO":mat.ao_texture}
		if e["metal"]: fields["Metallic"]=mat.metallic_texture
		ok(id+" opaque nonemissive response and intended scalar metal",mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and not mat.emission_enabled and is_equal_approx(mat.metallic,1.0 if e["metal"] else 0.0))
		ok(id+" enabled physically applicable maps",mat.normal_enabled and mat.ao_enabled and is_equal_approx(mat.normal_scale,1.0))
		for role in fields.keys():
			var object=fields[role] as Texture2D;var path:String="res://textures/"+str(e["map"][role]);ok(id+" mapped role "+role,object!=null and object.resource_path==path)
			if object==null:continue
			var native=object.get_image();var orig=Image.load_from_file(path);ok(id+" own native/source image",native!=null and orig!=null)
			if native==null or orig==null:continue
			var a=level(native);var b=level(orig);var same=a==b;ok(id+" native level-zero RGBA8 pixel transfer "+role,same)
			ok(id+" native width+height "+role,native.get_width()==int(e["w"]) and native.get_height()==int(e["h"]) and orig.get_size()==native.get_size())
			var uid=ResourceLoader.get_resource_uid(path);ok(id+" unique canonical texture "+role,not bound_paths.has(uid) and uid!=ResourceUID.INVALID_ID);bound_paths[uid]=path
			rr.append({"role":role,"path":path,"native_size":[native.get_width(),native.get_height()],"native_format":native.get_format(),"source_format":orig.get_format(),"native_mipmap_count":native.get_mipmap_count(),"level0_rgba8_bytes":a.size(),"native_source_level0_identical":same,"level0_rgba8_sha256":hs(a),"uid":ResourceUID.id_to_text(uid)})
		var witness=BoxMesh.new();witness.size=Vector3(.18,.21,.012);witness.material=mat;var mesh=MeshInstance3D.new();mesh.mesh=witness;root.add_child(mesh)
		ok(id+" actual simultaneous rendering-server mesh binding",mesh.get_active_material(0)==mat and mesh.mesh.get_surface_count()==1 and mesh.get_instance().is_valid())
		detail.append({"id":id,"material":str(e["material"]),"native_slots":rr,"held_visibility":"CPU resource load + material binding, not framebuffer proof"})
	var o={"engine":Engine.get_version_info().get("string",""),"scope":"Six original held/shared Map001 materials in one new, detached res:// fixture. Actual imported Texture2D get_image and source Image level-zero RGBA8 equality, roles and runtime mesh binds. No live game, hardware graphics, renderer profiling, visual approval or integration.","errors":errors,"unique_sampled_texture_uids":bound_paths.size(),"materials":detail}
	var file=FileAccess.open("res://observed-six.json",FileAccess.WRITE);file.store_string(JSON.stringify(o,"\t")+"\n");file.close()
	print("native-foundation ",detail.size()," material instances, ",bound_paths.size()," independently sampled original textures, errors=",errors)
	quit(0 if not errors else 2)
