extends SceneTree
const A="res://work/map001/assets/03/K-BRICK-003/draft01/native/"
const S="res://work/map001/assets/04/F-BRICK-004/r1/author/stock/"
const E="res://work/map001/production/validation/bricks093-long-pale-face-kit-1230/"
var checks:Array=[]
var data:Array=[]
func gate(k:String,ok:bool,obs:Variant=null):
	checks.append({"check":k,"pass":ok,"observed":obs})
func digest(b:PackedByteArray)->String:
	var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func decode(im:Image)->PackedByteArray:
	var x=im.duplicate() as Image;x.clear_mipmaps();x.convert(Image.FORMAT_RGB8);return x.get_data()
func _initialize():call_deferred("run")
func run():
	var fixture=load(A+"PF_URB_LongPaleMasonry_ActualMaterialMetricDiagnostic_003.tscn").instantiate()
	root.add_child(fixture)
	gate("actual source material diagnostic 6 mesh nodes",fixture.get_child_count()==6 and fixture.find_children("*","CollisionObject3D",true,false).is_empty())
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://actual-native-arrays"))
	var rows=[["Light","stocklight",530,52],["Warm","stockwarm",450,48],["Mortar","mortar0",350,10]]
	for r in rows:
		var label=r[0];var prefix=r[1];var w=int(r[2]);var h=int(r[3])
		var expected=Vector2(w*2.1/4096.,h*2.1/4096.)
		var a=fixture.get_node(label+"PhysicalNear") as MeshInstance3D
		var b=fixture.get_node(label+"Raw") as MeshInstance3D
		for matnode in [a,b]:
			var m=matnode.material_override as StandardMaterial3D
			var physical=matnode==a
			var normal_path=A+"TEX_URB_LongPaleMasonry_"+label+"_ResidualNormalGL.png" if physical else S+prefix+"_n.png"
			gate(String(matnode.name)+" actual native PBR mapped original source C/R/A and correct raw vs residual normal",m.albedo_texture.resource_path==S+prefix+"_c.png" and m.roughness_texture.resource_path==S+prefix+"_r.png" and m.ao_texture.resource_path==S+prefix+"_a.png" and m.normal_texture.resource_path==normal_path and m.metallic==0.0 and m.normal_enabled and m.ao_enabled and not m.texture_repeat)
			var sz=matnode.mesh.get_aabb().size
			gate(String(matnode.name)+" actual native source metre geometry dimensions",absf(sz.x-expected.x)<.00002 and absf(sz.z-expected.y)<.00002,[str(sz),str(expected)])
			var arr=matnode.mesh.surface_get_arrays(0)
			var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
			var err=0.0;var ty=1.0;var tangent_sign_exact=true;var dot_max=0.0
			for i in range(v.size()):
				err=maxf(err,Vector2(v[i].x,v[i].z).distance_to(uv[i]*expected))
				var tangent=Vector3(t[4*i],t[4*i+1],t[4*i+2])
				ty=minf(ty,n[i].y)
				dot_max=maxf(dot_max,absf(tangent.dot(n[i])))
				tangent_sign_exact=tangent_sign_exact and t[4*i+3]>.99 and tangent.x>.8
			gate(String(matnode.name)+" actual native UV metres, positive normal, correct +X native tangent and +w source green-up basis",err<=.00002 and ty>.7 and tangent_sign_exact and dot_max<.002,[err,ty,tangent_sign_exact,dot_max])
			if physical:
				gate(label+" actual native source-derived nonflat geometry significant true relief and editable triangle topology",sz.y>.0004 and ix.size()>300,[sz.y,ix.size()/3])
				var hashes={}
				for pair in [["xyz",v.to_byte_array()],["normal",n.to_byte_array()],["uv",uv.to_byte_array()],["tangent",t.to_byte_array()],["index",ix.to_byte_array()]]:
					var path="res://actual-native-arrays/"+label+"."+pair[0]
					var file=FileAccess.open(path,FileAccess.WRITE);file.store_buffer(pair[1]);file.close()
					hashes[pair[0]]=digest(pair[1])
				data.append({"role":label,"vertices":v.size(),"triangles":ix.size()/3,"source_native_aabb":str(sz),"native_array_sha256":hashes,"actual_native_uv_error_m":err,"actual_native_normal_y_min":ty,"actual_native_tangent_dot_error_max":dot_max})
			else:
				gate(label+" raw flat normal control actual plane with zero source vertex y",v.size()>=4 and ix.size()==6 and absf(v[0].y)<.000001,sz.y)
		for q in [S+prefix+"_c.png",S+prefix+"_n.png",S+prefix+"_r.png",S+prefix+"_a.png",A+"TEX_URB_LongPaleMasonry_"+label+"_ResidualNormalGL.png"]:
			var t=load(q) as Texture2D
			var im=t.get_image()
			var old=Image.load_from_file(q)
			var nm=int(floor(log(float(maxi(w,h)))/log(2.0)))
			gate(label+" "+q.get_file()+" actual native exact source RGB8 codes and full lower mips",decode(im)==decode(old) and im.get_size()==Vector2i(w,h) and im.get_mipmap_count()==nm,[str(im.get_size()),im.get_mipmap_count(),nm])
			var cfg=ConfigFile.new();cfg.load(q+".import")
			var normal=q.ends_with("_n.png") or q.ends_with("ResidualNormalGL.png")
			gate(q.get_file()+" actual lossless correct role mip import metadata",cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")== (1 if normal else 2) and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","detect_3d/compress_to")==0)
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var out=FileAccess.open(E+"actual-native-masonry-face-material-and-basis.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Actual native material source/metric geometry/UV basis and texture code/mips readback; actual native arrays transient for independent numeric reconstruction. Not GPU/optical or production structure.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"native_geometry_data":data},"  "))
	print("ACTUAL NATIVE PALE MASONRY FACE KIT ",passed,"/",checks.size())
	fixture.free()
	quit(0 if passed==checks.size()else 1)
