extends SceneTree
const ROOT:="res://Map001/Materials/K-CONCRETE-003/"
func _initialize() -> void:
	call_deferred("capture")
func bytes(path:String,b:PackedByteArray)->void:
	var f=FileAccess.open(path,FileAccess.WRITE);f.store_buffer(b);f.close()
func capture() -> void:
	var out="res://native-capture/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var regs=[];var failures=[]
	for name in ["Near","Far","FlatControl"]:
		var mesh=load(ROOT+"SM_URB_Serrin_"+name+".obj") as ArrayMesh
		for s in mesh.get_surface_count():
			var ar=mesh.surface_get_arrays(s);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var tan:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT]
			var stem=out+name+"-"+str(s)
			bytes(stem+"-xyz.f32",v.to_byte_array());bytes(stem+"-norm.f32",n.to_byte_array());bytes(stem+"-uv.f32",u.to_byte_array());bytes(stem+"-tri.i32",ix.to_byte_array());bytes(stem+"-tan.f32",tan.to_byte_array())
			var err:=0.;var negated:=0.;var pos:=0.;var c:=0
			if s==0:
				for j in v.size():
					err=maxf(err,maxf(absf(v[j].x/.768-u[j].x),absf(1.-v[j].y/.512-u[j].y)))
				for j in range(0,ix.size(),3):
					var a=v[ix[j]];var b=v[ix[j+1]];var d=v[ix[j+2]]
					var sgn=(b-a).cross(d-a).z
					if sgn<0.: negated+=1.
					if sgn>0.: pos+=1.
					c+=1
				if err>.00004:failures.append(name+" has misregistered UVs: "+str(err))
			regs.append({"tier":name,"s":s,"vertex_count":v.size(),"triangles":int(ix.size()/3),"max_face_uv_error":err,"native_cw_winding_count":negated,"native_ccw_winding_count":pos,"face_triangle_count":c})
	var tex=[]
	for nam in ["BaseColor","ORM","NormalNearMatchedGL","NormalFarMatchedGL","NormalFlatGL"]:
		var tex0=load(ROOT+"Serrin_"+nam+".png") as CompressedTexture2D
		var native_=tex0.get_image()
		var source_=Image.new()
		source_.load_png_from_buffer(FileAccess.get_file_as_bytes(ROOT+"Serrin_"+nam+".png"))
		if native_==null or not native_.get_width():failures.append("No native texture image "+nam);continue
		var mm=native_.get_mipmap_count()
		if mm<8:failures.append(nam+" missing mip levels")
		if native_.is_compressed():native_.decompress()
		var src_full=source_.duplicate()
		var native_full=native_.duplicate()
		native_full.clear_mipmaps();src_full.clear_mipmaps()
		native_full.convert(Image.FORMAT_RGB8);src_full.convert(Image.FORMAT_RGB8)
		var equal_base=src_full.get_data()==native_full.get_data()
		if not equal_base:failures.append(nam+" full level-zero byte mismatch")
		var err=0.
		for ij in [Vector2i(0,0),Vector2i(1919,1279),Vector2i(431,577),Vector2i(362,224),Vector2i(410,174)]:
			var a=native_.get_pixel(ij.x,ij.y);var b=source_.get_pixel(ij.x,ij.y)
			err=maxf(err,maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b))))
		if err>.005:failures.append(nam+" source pixel transfer mismatch: "+str(err))
		tex.append({"role":nam,"mip_levels_below_base":mm,"max_observed_level0_difference_at_5_registered_samples":err,"decoded_size":[native_.get_width(),native_.get_height()],"all_level0_RGB8_bytes_equal":equal_base,"registered_RGB8_bytes":native_full.get_data().size()})
	var out0={"scope":"Actual Godot native mesh triangle buffers for CPU source render plus imported texture data/mips; not a Godot screen capture.","mesh":regs,"textures":tex,"failures":failures}
	var f=FileAccess.open(out+"transfer.json",FileAccess.WRITE);f.store_string(JSON.stringify(out0,"\t")+"\n");f.close();print("Native capture ",failures)
	quit(0 if not failures else 2)

