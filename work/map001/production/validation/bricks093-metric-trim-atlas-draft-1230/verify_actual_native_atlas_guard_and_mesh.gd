extends SceneTree
const A="res://work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-001/"
const P=A+"draft01/native/"
const D=A+"draft02-explicit-shader-mip-guard/native/"
const E="res://work/map001/production/validation/bricks093-metric-trim-atlas-draft-1230/"
const PIX=2.1/4096.0
var checks:Array=[]
var bands:Array=[]
func gate(k:String,ok:bool,d:Variant=null):
	checks.append({"check":k,"pass":ok,"observed":d})
func _initialize():call_deferred("run")
func digest(b:PackedByteArray)->String:
	var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func mip(im:Image,l:int)->Image:
	var d=im.get_data();var off=im.get_mipmap_offset(l)
	var en=d.size() if l==im.get_mipmap_count() else im.get_mipmap_offset(l+1)
	return Image.create_from_data(maxi(1,im.get_width()>>l),maxi(1,im.get_height()>>l),false,im.get_format(),d.slice(off,en))
func rgb(c:Color)->Vector3:return Vector3(c.r,c.g,c.b)*255.0
func run():
	var meta=JSON.parse_string(FileAccess.get_file_as_string(E+"actual-atlas-source-pixel-and-geometry-receipt.json"))
	var attributes:Array=[]
	for role in ["Color","RawNormalGL","ResidualNormalGL","ORM"]:
		var uri=P+"TEX_URB_PaleMasonryTrimAtlas_"+role+"_001.png"
		var tex:Texture2D=load(uri);var im=tex.get_image().duplicate() as Image;var direct=Image.load_from_file(uri);direct.convert(im.get_format())
		var zero=mip(im,0)
		gate(role+" actual native atlas mip0 exact decoded source",zero.get_data()==direct.get_data() and zero.get_size()==Vector2i(512,512),[str(zero.get_size()),im.get_format()])
		var cfg=ConfigFile.new();cfg.load(uri+".import")
		var normal="NormalGL" in role
		gate(role+" actual full native 9 lower mips despite original requested limit4, preserved explicit shader guard dependency",im.get_mipmap_count()==9 and cfg.get_value("params","mipmaps/limit")==4 and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")== (1 if normal else 2),[im.get_mipmap_count(),cfg.get_value("params","mipmaps/limit")])
		var exact_count=0;var records=[]
		for row in meta["regions"]:
			var y0=int(row["band_y"][0]);var y1=int(row["band_y"][1])
			var direct_band=direct.get_region(Rect2i(0,y0,512,y1-y0))
			direct_band.generate_mipmaps(normal)
			var matches=0;var hs=[]
			for l in range(5):
				var actual=mip(im,l).get_region(Rect2i(0,y0>>l,512>>l,(y1-y0)>>l))
				var expected=mip(direct_band,l)
				var same=actual.get_data()==expected.get_data()
				if same:matches+=1;exact_count+=1
				hs.append([l,actual.get_width(),actual.get_height(),same,digest(actual.get_data()),digest(expected.get_data())])
			gate(role+" "+str(row["region"])+" actual isolated source band mips0..4 byte exact",matches==5,matches)
			records.append({"region":row["region"],"isolated_band_mip_matches":matches,"actual_vs_independent_band_mip_digests":hs})
		bands.append({"role":role,"actual_safe_band_mip_exact_count":exact_count,"bands":records})
		# Deliberate unguarded negative at mip5: 32px kernel crosses aligned16px boundary y80.
		if role=="Color":
			var level5=mip(im,5)
			var negative=[]
			for ix in range(16):
				var side0=Vector3.ZERO;var side1=Vector3.ZERO
				for j in range(32):
					for y in range(64,80):side0+=rgb(direct.get_pixel(ix*32+j,y))
					for y in range(80,96):side1+=rgb(direct.get_pixel(ix*32+j,y))
				side0/=512.0;side1/=512.0
				var pix=rgb(level5.get_pixel(ix,2))
				var diff0=(pix-side0).abs();var diff1=(pix-side1).abs()
				var e0=maxf(diff0.x,maxf(diff0.y,diff0.z));var e1=maxf(diff1.x,maxf(diff1.y,diff1.z))
				if e0>2.0 and e1>2.0:negative.append([ix,str(side0),str(side1),str(pix),e0,e1])
			gate("actual mip5 unguarded cross-source band kernel genuine mixing negative",negative.size()>0,negative)
	var old_fixture_probe=load(P+"PF_URB_PaleMasonryTrimAtlas_ActualSharedDiagnostic_001.tscn")
	gate("original source-first draft01 fixture parse failure preserved (not used)",old_fixture_probe==null)
	var f=load(D+"PF_URB_PaleMasonryTrimAtlas_ActualSharedDiagnostic_001.tscn").instantiate()
	root.add_child(f)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://actual-native-arrays"))
	for role in ["Near","RawControl"]:
		var old_role="Near" if role=="Near" else "Raw"
		var original_mesh=load(P+"SM_URB_PaleMasonryTrimAtlas_"+old_role+"_Diagnostic.obj")
		var b=f.get_node(role) as MeshInstance3D
		var m=b.material_override as ShaderMaterial;var orig=load(P+"MAT_URB_PaleMasonryTrimAtlas_"+old_role+"_001.tres") as StandardMaterial3D
		gate(role+" actual one native mesh surface shared guarded material, exact original physical mesh identity",original_mesh==b.mesh and b.mesh.get_surface_count()==1 and b.position== (Vector3.ZERO if role=="Near" else Vector3(.24,0,0)) and m is ShaderMaterial)
		gate(role+" exact same original atlas native PBR texture identities and explicit LOD=4 guard",orig.albedo_texture==m.get_shader_parameter("atlas_color") and orig.normal_texture==m.get_shader_parameter("atlas_normal") and orig.roughness_texture==m.get_shader_parameter("atlas_orm") and orig.ao_texture==m.get_shader_parameter("atlas_orm") and m.get_shader_parameter("guarded_max_lod")==4.0)
		var arr=b.mesh.surface_get_arrays(0)
		var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var no:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
		var count=0;var err=0.0;var ambiguous=0;var tangent_ok=true;var role_counts={}
		for i in range(v.size()):
			var px=uv[i]*512.
			var candidate=[]
			for row in meta["regions"]:
				var rect=row["content_xyxy"]
				if px.x>=float(rect[0])-.03 and px.x<=float(rect[2])+.03 and px.y>=float(rect[1])-.03 and px.y<=float(rect[3])+.03:candidate.append(row)
			if candidate.size()!=1:ambiguous+=1;continue
			var reg=candidate[0];var q=reg["content_xyxy"];var origin=reg["physical_mesh_local_origin_m"]
			var target=Vector2((px.x-float(q[0]))*PIX+float(origin[0]),(px.y-float(q[1]))*PIX+float(origin[2]))
			err=maxf(err,target.distance_to(Vector2(v[i].x,v[i].z)));count+=1
			role_counts[reg["region"]]=role_counts.get(reg["region"],0)+1
			var tangent=Vector3(t[i*4],t[i*4+1],t[i*4+2])
			tangent_ok=tangent_ok and absf(tangent.dot(no[i]))<.002 and t[i*4+3]>.99 and tangent.x>.8 and no[i].y>.7
		gate(role+" actual shared mesh all UV vertices map to exactly one metric source atlas strip and native tangent valid",ambiguous==0 and count==v.size() and err<.00005 and tangent_ok and role_counts.size()==8,[count,ambiguous,err,tangent_ok,role_counts])
		gate(role+" original shared topology expected actual native triangles",idx.size()/3==int(meta["mesh_triangle_counts"]["Near" if role=="Near" else "Raw"]),idx.size()/3)
		var hashes={}
		if role=="Near":
			for q in [["xyz",v.to_byte_array()],["normal",no.to_byte_array()],["uv",uv.to_byte_array()],["tangent",t.to_byte_array()],["index",idx.to_byte_array()]]:
				var path="res://actual-native-arrays/Near."+q[0]
				var out=FileAccess.open(path,FileAccess.WRITE);out.store_buffer(q[1]);out.close();hashes[q[0]]=digest(q[1])
		attributes.append({"role":role,"actual_native_vertices":v.size(),"actual_native_triangles":idx.size()/3,"actual_native_surfaces":b.mesh.get_surface_count(),"source_region_vertex_counts":role_counts,"metric_uv_error_max_m":err,"native_arrays_transient_sha256":hashes})
	gate("actual shared trim fixture two separate diagnostic controls no new collider",f.get_child_count()==2 and f.find_children("*","CollisionObject3D",true,false).is_empty())
	f.free()
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var out=FileAccess.open(E+"actual-native-trim-atlas-guard-and-shared-mesh.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Actual native texture bytes and source band-isolation data at safe levels; original unguarded full mip chain negative and corrected shader resource. No actual GPU/sample visual/performance claim.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"actual_mip_band_controls":bands,"native_geometry":attributes},"  "))
	print("ACTUAL NATIVE ATLAS GUARD ",passed,"/",checks.size())
	quit(0 if passed==checks.size()else 1)
