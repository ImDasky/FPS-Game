extends SceneTree
const S="res://work/map001/assets/01/A-WINDOW_GLASS_SHUTTER-001/r3-registered-painted-timber/native/"
const E="res://work/map001/production/validation/aldwych-painted-timber-trim-atlas-draft-1230/"
const D="res://work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-002/draft01/native/"
var checks:Array=[]
var rows:Array=[]
var bandrows:Array=[]
func gate(k:String,ok:bool,obs:Variant=null):
	checks.append({"check":k,"pass":ok,"observed":obs})
func digest(b:PackedByteArray)->String:
	var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func mip(im:Image,l:int)->Image:
	var d=im.get_data()
	var off=im.get_mipmap_offset(l)
	var en=d.size() if l==im.get_mipmap_count() else im.get_mipmap_offset(l+1)
	return Image.create_from_data(maxi(1,im.get_width()>>l),maxi(1,im.get_height()>>l),false,im.get_format(),d.slice(off,en))
func rgb(c:Color)->Vector3:return Vector3(c.r,c.g,c.b)*255.
func angle(a:Vector3,b:Vector3)->float:return rad_to_deg(a.normalized().angle_to(b.normalized()))
func _initialize():call_deferred("run")
func run():
	var meta=JSON.parse_string(FileAccess.get_file_as_string(E+"actual-source-timber-atlas-pixel-band-receipt.json"))
	var build=JSON.parse_string(FileAccess.get_file_as_string(E+"actual-native-subset-build-source-selection.json"))
	var all_negative=[]
	for role in ["Color","NormalGL","ORM"]:
		var uri=D+"TEX_URB_PaintedTimberTrimAtlas_"+role+"_002.png"
		var texture=load(uri) as Texture2D
		var actual=texture.get_image().duplicate() as Image
		var direct=Image.load_from_file(uri)
		direct.convert(actual.get_format())
		var normal=role=="NormalGL"
		gate(role+" actual native texture exact decoded 512² original atlas mip0 and full9 lower mips",mip(actual,0).get_data()==direct.get_data() and actual.get_size()==Vector2i(512,512) and actual.get_mipmap_count()==9,[str(actual.get_size()),actual.get_mipmap_count()])
		var cfg=ConfigFile.new();cfg.load(uri+".import")
		gate(role+" actual native lossless source role import metadata",cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")== (1 if normal else 2) and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","detect_3d/compress_to")==0)
		var matches=0;var role_bands=[]
		for reg in meta["regions"]:
			var x0=int(reg["atlas_band_x"][0]);var x1=int(reg["atlas_band_x"][1])
			var base=direct.get_region(Rect2i(x0,0,x1-x0,512))
			base.generate_mipmaps(normal)
			var exact=0;var hashes=[]
			for l in range(5):
				var z=mip(actual,l).get_region(Rect2i(x0>>l,0,(x1-x0)>>l,512>>l))
				var expected=mip(base,l)
				var same=z.get_data()==expected.get_data()
				if same:exact+=1;matches+=1
				hashes.append([l,same,digest(z.get_data()),digest(expected.get_data())])
			gate(role+" "+str(reg["source_member"])+" actual isolated source column native mip0..4 codes exact",exact==5,exact)
			role_bands.append({"region":reg["source_member"],"exact_matches":exact,"actual_vs_direct_isolated_mip_sha256":hashes})
		bandrows.append({"role":role,"exact_native_safe_band_mips":matches,"bands":role_bands})
		if role!="NormalGL":
			var m8=mip(actual,8)
			for x in [0,1]:
				for y in [0,1]:
					var aa=Vector3.ZERO;var bb=Vector3.ZERO
					for i in range(y*256,(y+1)*256):
						for j in range(x*256,x*256+128):
							aa+=rgb(direct.get_pixel(j,i))
							bb+=rgb(direct.get_pixel(j+128,i))
					aa/=32768.;bb/=32768.
					var obs=rgb(m8.get_pixel(x,y));var d0=(obs-aa).abs();var d1=(obs-bb).abs()
					var e0=maxf(d0.x,maxf(d0.y,d0.z));var e1=maxf(d1.x,maxf(d1.y,d1.z))
					if e0>1.0 and e1>1.0:all_negative.append([role,x,y,str(aa),str(bb),str(obs),e0,e1])
	gate("unguarded actual mip8 mixes adjacent independent board columns, deliberate beyond-safe negative",all_negative.size()>0,all_negative)
	var fixture=load(D+"PF_URB_PaintedTimberJoineryTrimAtlas_Diagnostic_002.tscn").instantiate()
	root.add_child(fixture)
	var mat=load(D+"MAT_URB_PaintedTimberJoineryTrimAtlas_002.tres")
	gate("actual native shared source PBR atlas material exact roles and explicit guard",mat is ShaderMaterial and mat.get_shader_parameter("atlas_color").resource_path==D+"TEX_URB_PaintedTimberTrimAtlas_Color_002.png" and mat.get_shader_parameter("atlas_normal").resource_path==D+"TEX_URB_PaintedTimberTrimAtlas_NormalGL_002.png" and mat.get_shader_parameter("atlas_orm").resource_path==D+"TEX_URB_PaintedTimberTrimAtlas_ORM_002.png" and mat.get_shader_parameter("max_guarded_lod")==4.0)
	for entry in build["rows"]:
		var lod=entry["lod"]
		var original=load(S+"SM_URB_AldwychRegisteredPaintFilm"+lod+"_001.obj") as Mesh
		var actual_node=fixture.get_node(lod+"SourceSubset") as MeshInstance3D
		var mesh=actual_node.mesh
		gate(lod+" actual native shared material single-surface subset resource reopened",mesh.get_surface_count()==1 and actual_node.material_override==mat)
		var a=original.surface_get_arrays(0)
		var b=mesh.surface_get_arrays(0)
		var av:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var an:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var au:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var at:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ai:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var bv:PackedVector3Array=b[Mesh.ARRAY_VERTEX];var bn:PackedVector3Array=b[Mesh.ARRAY_NORMAL];var bu:PackedVector2Array=b[Mesh.ARRAY_TEX_UV];var bt:PackedFloat32Array=b[Mesh.ARRAY_TANGENT];var bi:PackedInt32Array=b[Mesh.ARRAY_INDEX]
		var pmax=0.;var nmax=0.;var tmax=0.;var uvmax=0.;var exact_pos=0;var w_ok=true
		var extra=0
		for row in entry["vertex_mapping"]:
			var i=int(row["source_index"]);var j=int(row["new_index"]);var region=meta["regions"][int(row["source_region"])]
			var crop=region["source_integral_crop_xyxy"];var rect=region["atlas_content_xyxy"]
			var expected=(au[i]*2048.-Vector2(float(crop[0]),float(crop[1]))+Vector2(float(rect[0]),float(rect[1])))/512.
			pmax=maxf(pmax,av[i].distance_to(bv[j]));nmax=maxf(nmax,angle(an[i],bn[j]))
			if av[i]==bv[j]:exact_pos+=1
			var oldt=Vector3(at[i*4],at[i*4+1],at[i*4+2]);var newt=Vector3(bt[j*4],bt[j*4+1],bt[j*4+2])
			tmax=maxf(tmax,angle(oldt,newt));w_ok=w_ok and absf(at[i*4+3]-bt[j*4+3])<.00001
			uvmax=maxf(uvmax,(bu[j]-expected).length()*512.)
			var px=bu[j]*512.
			if px.x<float(rect[0])-.03 or px.x>float(rect[2])+.03 or px.y<float(rect[1])-.03 or px.y>float(rect[3])+.03:extra+=1
		gate(lod+" actual reopened subset native source position parity within predeclared 20um",pmax<=.00002 and bv.size()==entry["subset_native_input_vertices"],[pmax,exact_pos,bv.size()])
		gate(lod+" actual reopened source native normal/tangent handedness within predeclared .1deg",nmax<=.10 and tmax<=.10 and w_ok,[nmax,tmax,w_ok])
		gate(lod+" actual atlas-only UV remap within .03px and contained physical source region",uvmax<=.03 and extra==0,[uvmax,extra])
		var count=0;var nface=0
		for face in entry["triangle_mapping"]:
			var oldix=int(face["source_triangle_index"])*3
			var ok=true
			for j in range(3):
				ok=ok and ai[oldix+j]==int(face["source_indices"][j]) and bi[nface*3+j]==int(face["new_indices"][j])
			if ok:count+=1
			nface+=1
		gate(lod+" actual original indexed triangle order/winding exact on selected faces, no other geometry",count==entry["subset_triangles"] and bi.size()==count*3,[count,bi.size()])
		rows.append({"lod":lod,"actual_subset_native_vertices":bv.size(),"actual_subset_native_triangles":bi.size()/3,"actual_positions_exact_count":exact_pos,"actual_max_source_position_delta_m":pmax,"actual_max_native_normal_delta_deg":nmax,"actual_max_native_tangent_delta_deg":tmax,"actual_max_atlas_remap_error_px":uvmax,"source_region_triangles":entry["source_region_triangles"]})
	gate("actual subset detached diagnostic 2 shared material mesh controls with no collision",fixture.get_child_count()==2 and fixture.find_children("*","CollisionObject3D",true,false).is_empty())
	fixture.free()
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var out=FileAccess.open(E+"actual-native-timber-atlas-guard-and-subset-reopen.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Actual native imported source atlas mips and independent isolated band data. Actual native source subset resource reopened with exact original geometry and atlas-only UV; explicit source sampler guard, no actual GPU optical.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"actual_native_bands":bandrows,"actual_native_subset_reopen":rows},"  "))
	print("ACTUAL TIMBER TRIM NATIVE ",passed,"/",checks.size())
	quit(0 if passed==checks.size()else 1)
