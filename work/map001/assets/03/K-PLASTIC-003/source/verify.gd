extends SceneTree
const P="res://work/map001/assets/03/K-PLASTIC-003/production/"
var err:Array[String]=[]
func _init()->void:call_deferred("run")
func check(y:bool,why:String)->void:
	if not y:err.append(why)
func sha(bytes:PackedByteArray)->String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256);h.update(bytes)
	return h.finish().hex_encode()
func writeout(path:String,data)->void:
	var f=FileAccess.open("user://"+path,FileAccess.WRITE);f.store_line(JSON.stringify(data));f.close()
func mesh_probe(mesh:Mesh,key:String,mat:Material)->Dictionary:
	var inst:=MeshInstance3D.new();inst.mesh=mesh;inst.material_override=mat;root.add_child(inst)
	var ar=inst.mesh.surface_get_arrays(0);var ps:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var ts:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var id:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
	var verts=[];var norms=[];var tex=[];var tg=[];var ids=[];var bad:=0;var tbad:=0;var used_indices=[]
	for i in ps.size():
		verts.append([ps[i].x,ps[i].y,ps[i].z]);norms.append([ns[i].x,ns[i].y,ns[i].z]);tex.append([uv[i].x,uv[i].y])
		if ts.size()>=i*4+4:
			tg.append([ts[i*4],ts[i*4+1],ts[i*4+2],ts[i*4+3]])
			if Vector3(ts[i*4],ts[i*4+1],ts[i*4+2]).length()<.95 or absf(absf(ts[i*4+3])-1.0)>.01:tbad+=1
	for j in range(0,id.size(),3):
		var ia:=id[j];var ib:=id[j+1];var ic:=id[j+2];var cr:Vector3=(ps[ib]-ps[ia]).cross(ps[ic]-ps[ia])
		if cr.length()<1e-12:bad+=1;continue
		ids.append([ia,ib,ic]);used_indices.append_array([ia,ib,ic])
	var file=key+"-native.json";writeout(file,{"positions":verts,"normals":norms,"godot_top_left_uv":tex,"native_tangent_sign":tg,"godot_indices":ids,"metres_per_uv":[mat.uv1_scale.x*.064,mat.uv1_scale.y*.048],"scope":"Actual Godot imported/indexed stream, CCW export requires flipping Godot winding."})
	var bb:=mesh.get_aabb();check(mat==inst.get_active_material(0),key+" not assigned");check(not ids.is_empty() and uv.size()==ps.size() and ns.size()==ps.size() and tg.size()==ps.size() and tbad==0,key+" incomplete channels")
	var dat={"path":key,"vertices":ps.size(),"valid_triangles":ids.size(),"degenerate_skipped":bad,"native_tangents":tg.size(),"invalid_tangents":tbad,"bounds_m":[[bb.position.x,bb.position.y,bb.position.z],[bb.end.x,bb.end.y,bb.end.z]],"stream_sha256":FileAccess.get_sha256("user://"+file)}
	inst.free();return dat
func run()->void:
	var base:StandardMaterial3D=load(P+"MAT_URB_MouldLayIvory_003.tres");var factory=load(P+"MouldLayFinish.gd")
	check(base!=null and factory!=null,"native source not loaded")
	var actual:StandardMaterial3D=factory.for_uv_extent();var small:StandardMaterial3D=factory.for_uv_extent(Vector2(.064,.048));var wrong:StandardMaterial3D=factory.for_uv_extent(Vector2(.064,.048),0.)
	check(factory.for_uv_extent(Vector2.ZERO)==null and factory.for_uv_extent(Vector2.ONE,2.)==null and factory.for_uv_extent(Vector2(NAN,0.1))==null,"bad scale accepted")
	check(small.uv1_scale.is_equal_approx(Vector3.ONE) and actual.uv1_scale.is_equal_approx(Vector3(15.625,20.833333,1)),"metric pitch")
	check(is_equal_approx(base.normal_scale,.25) and is_equal_approx(base.metallic,0.) and is_equal_approx(base.metallic_specular,.45) and is_equal_approx(wrong.normal_scale,0.),"wrong default roll")
	var fields:=[]
	for pack in [["albedo_texture","BaseColor"],["normal_texture","NormalGL"],["roughness_texture","Roughness"]]:
		var name_:String=pack[0];var imgtex:Texture2D=base.get(name_);check(imgtex!=null and imgtex==small.get(name_) and imgtex==actual.get(name_),"duplicate texture");var got=imgtex.get_image();var raw=Image.load_from_file(imgtex.resource_path);var lv=got.get_mipmap_count();var sz:=Vector2i(got.get_width(),got.get_height());check(lv>0 and (sz==Vector2i(1024,768) or (name_=="albedo_texture" and sz==Vector2i(128,96))),"unexpected native size/mips");if got.is_compressed():got.decompress()
		got.clear_mipmaps();got.convert(Image.FORMAT_RGBA8);raw.convert(Image.FORMAT_RGBA8);var equal=got.get_data()==raw.get_data();check(equal,"native raster differs: "+name_)
		fields.append({"role":name_,"source":imgtex.resource_path,"source_sha256":FileAccess.get_sha256(imgtex.resource_path),"native_base_mip_byte_equal":equal,"native_rgba_sha256":sha(got.get_data()),"mips_after_base":lv,"dimensions":[sz.x,sz.y]})
	var coupon:Mesh=load("res://fixtures/mould-frontage.obj");var cross:Mesh=load("res://fixtures/mould-frontage-cross-axis.obj");var sphere:=SphereMesh.new();sphere.radius=.013;sphere.height=.026;sphere.radial_segments=80;sphere.rings=48;var flat:=PlaneMesh.new();flat.size=Vector2(.128,.096)
	var receipts=[mesh_probe(coupon,"coupon",actual),mesh_probe(cross,"cross-axis",actual),mesh_probe(sphere,"sphere",factory.for_uv_extent(Vector2(TAU*.013,PI*.013))),mesh_probe(flat,"flat",factory.for_uv_extent(Vector2(.128,.096)))]
	check(receipts[0].valid_triangles==8832 and receipts[0].degenerate_skipped==0 and receipts[1].valid_triangles==8832,"coupon topology")
	var r={"id":"K-PLASTIC-003","engine":Engine.get_version_info().string,"scope":"Cold Godot import, actual native material/geometry/tangent/byte probes. No native graphical framebuffer/hardware claim.","actual_default_tres":base.resource_path,"source_fields":fields,"instances_reuse_three_original_handles":true,"test_geometry":receipts,"physical_tile_m":[.064,.048],"dielectric":true,"errors":err,"pass":err.is_empty()}
	writeout("native-receipt.json",r);print("K003_NATIVE ",JSON.stringify(r));quit(0 if err.is_empty() else 1)
