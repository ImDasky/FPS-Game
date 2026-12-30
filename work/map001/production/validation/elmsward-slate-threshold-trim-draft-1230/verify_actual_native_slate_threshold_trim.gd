extends SceneTree
const A="res://work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-004/"
const P=A+"draft01/native/"
const D=A+"draft02-dielectric-role/native/"
const E="res://work/map001/production/validation/elmsward-slate-threshold-trim-draft-1230/"
const PIX=2.37/2048.0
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
		var uri=P+"TEX_URB_SlateThresholdTrimAtlas_"+role+"_004.png" if role!="ORM" else D+"TEX_URB_SlateThresholdTrimAtlas_ORM_Dielectric_004.png"
		var tex:Texture2D=load(uri);var im=tex.get_image().duplicate() as Image;var direct=Image.load_from_file(uri);direct.convert(im.get_format())
		var zero=mip(im,0)
		gate(role+" actual native atlas mip0 exact decoded source",zero.get_data()==direct.get_data() and zero.get_size()==Vector2i(512,512),[str(zero.get_size()),im.get_format()])
		var cfg=ConfigFile.new();cfg.load(uri+".import")
		var normal="NormalGL" in role
		gate(role+" actual full native 9 lower mips, explicit shader guard required",im.get_mipmap_count()==9 and cfg.get_value("params","mipmaps/limit")==-1 and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")== (1 if normal else 2),[im.get_mipmap_count(),cfg.get_value("params","mipmaps/limit")])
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
		# Intentionally unguarded mip8 combines adjacent 128px regions in a 256px kernel.
		if role=="ORM":
			var beyond=mip(im,8)
			var neg=[]
			for row in range(2):
				for ix in range(2):
					var side0=Vector3.ZERO;var side1=Vector3.ZERO
					for j in range(256):
						for y in range(128):
							side0+=rgb(direct.get_pixel(ix*256+j,row*256+y))
							side1+=rgb(direct.get_pixel(ix*256+j,row*256+128+y))
					side0/=32768.0;side1/=32768.0
					var pix=rgb(beyond.get_pixel(ix,row))
					var e0=(pix-side0).abs().length();var e1=(pix-side1).abs().length()
					if e0>0.5 and e1>0.5:neg.append([ix,row,str(side0),str(side1),str(pix),e0,e1])
			gate("actual unguarded mip8 cross-band ORM mixing control",not neg.is_empty(),neg)
	var raworm=(load(P+"TEX_URB_SlateThresholdTrimAtlas_ORM_004.png") as Texture2D).get_image().duplicate() as Image
	var activeorm=(load(D+"TEX_URB_SlateThresholdTrimAtlas_ORM_Dielectric_004.png") as Texture2D).get_image().duplicate() as Image
	var old0=mip(raworm,0);var active0=mip(activeorm,0)
	var old_max=0;var old_cnt=0;var active_bad=0;var rg_bad=0
	for j in range(512):
		for i in range(512):
			var a=old0.get_pixel(i,j);var b=active0.get_pixel(i,j)
			var code=roundi(a.b*255.0)
			old_max=maxi(old_max,code)
			if code>0:old_cnt+=1
			if roundi(b.b*255.0)!=0:active_bad+=1
			if roundi(a.r*255.0)!=roundi(b.r*255.0) or roundi(a.g*255.0)!=roundi(b.g*255.0):rg_bad+=1
	gate("actual raw failed native ORM preserved, active corrected native mip0 zero B and all AO/Rough codes exact",old_max>=75 and old_cnt>0 and active_bad==0 and rg_bad==0,[old_max,old_cnt,active_bad,rg_bad])
	for lv in range(10):
		var aa=mip(activeorm,lv);var count=0
		for j in range(aa.get_height()):
			for i in range(aa.get_width()):
				if roundi(aa.get_pixel(i,j).b*255.0)!=0:count+=1
		gate("active corrected dielectric B zero actual native mip "+str(lv),count==0,count)
	var f=load(D+"PF_URB_SlateThresholdTrimAtlas_ActualMetricDiagnostic_004.tscn").instantiate()
	root.add_child(f)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://actual-native-arrays"))
	for role in ["Near","RawControl"]:
		var old_role="Near" if role=="Near" else "Raw"
		var original_mesh=load(P+"SM_URB_SlateThresholdTrimAtlas_"+old_role+"_Diagnostic.obj")
		var b=f.get_node(role) as MeshInstance3D
		var m=b.material_override as ShaderMaterial;var orig=load(D+"MAT_URB_SlateThresholdTrimAtlas_"+old_role+"_004.tres") as ShaderMaterial
		gate(role+" actual one native mesh surface shared guarded material, exact original physical mesh identity",original_mesh==b.mesh and b.mesh.get_surface_count()==1 and b.position== (Vector3.ZERO if role=="Near" else Vector3(0.58,0,0)) and m is ShaderMaterial)
		gate(role+" exact same original atlas native PBR texture identities and explicit LOD=4 guard",orig==m and m.get_shader_parameter("atlas_color")==load(P+"TEX_URB_SlateThresholdTrimAtlas_Color_004.png") and m.get_shader_parameter("atlas_normal")==load(P+"TEX_URB_SlateThresholdTrimAtlas_"+("ResidualNormalGL" if role=="Near" else "RawNormalGL")+"_004.png") and m.get_shader_parameter("atlas_orm")==load(D+"TEX_URB_SlateThresholdTrimAtlas_ORM_Dielectric_004.png") and m.get_shader_parameter("guarded_max_lod")==4.0)
		var arr=b.mesh.surface_get_arrays(0)
		var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var no:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
		var count=0;var err=0.0;var ambiguous=0;var tangent_ok=true;var role_counts={}
		for i in range(v.size()):
			var px=uv[i]*512.0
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
		gate(role+" actual shared mesh all UV vertices map to exactly one metric source atlas strip and native tangent valid",ambiguous==0 and count==v.size() and err<.00005 and tangent_ok and role_counts.size()==4,[count,ambiguous,err,tangent_ok,role_counts])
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
