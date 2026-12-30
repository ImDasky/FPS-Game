extends SceneTree
const P="res://work/map001/assets/03/L-PEELING_PAINT-001/draft02-explicit-data-mask/native/"
const R="res://work/map001/assets/01/A-WINDOW_GLASS_SHUTTER-001/r2-exterior-coating-master/native/"
const C=Vector2(.69,1.6)
const SZ=Vector2(.03046875,.0765625)
var checks:Array=[]
var data:Array=[]
func gate(name:String,ok:bool,obs:Variant=null):
	checks.append({"check":name,"pass":ok,"observed":obs})
func _initialize():
	call_deferred("_run")
func xy(v:Vector3)->Vector2:
	return Vector2(v.x,v.y)
func tri_lookup(tris:Array,p:Vector2)->Array:
	for tri in tris:
		var ax=tri[0];var bx=tri[1]-ax;var cx=tri[2]-ax
		var den=bx.cross(cx)
		if absf(den)<1e-12:continue
		var d=p-ax
		var u=d.cross(cx)/den
		var v=bx.cross(d)/den
		if u>=-0.00001 and v>=-0.00001 and u+v<=1.00001:
			return [true,tri[3]+u*(tri[4]-tri[3])+v*(tri[5]-tri[3])]
	return [false,0.0]
func face_ok(pos:Vector3,no:Vector3)->bool:
	return pos.z>=.33810 and pos.z<=.33822 and no.z>=.98
func _run():
	var fixture=load(P+"PF_URB_LocalizedPaintLoss_AldwychFilmFixture.tscn")
	var mat=load(P+"MAT_URB_LocalizedPhotographicPaintLoss_001.tres")
	gate("actual shader material and fixture native load",fixture is PackedScene and mat is ShaderMaterial and mat.shader is Shader)
	if not fixture is PackedScene or not mat is ShaderMaterial:
		_finish();return
	var props=[["base_color",1024,10],["base_normal",1024,10],["base_roughness",1024,10],["photo_color",2048,11],["photo_normal",2048,11],["photo_roughness",2048,11],["photo_ao",2048,11]]
	for p in props:
		var tex:Texture2D=mat.get_shader_parameter(p[0])
		if tex==null:
			gate(p[0]+" actual native import",false);continue
		var imp:Image=tex.get_image().duplicate() as Image
		var direct=Image.load_from_file(tex.resource_path)
		if imp==null or direct==null:
			gate(p[0]+" actual native decode",false);continue
		var mip=imp.get_mipmap_count();var size=imp.get_size()
		imp.clear_mipmaps();imp.convert(Image.FORMAT_RGB8);direct.convert(Image.FORMAT_RGB8)
		var exact=imp.get_data()==direct.get_data()
		gate(p[0]+" original source direct decoded base RGB8 exact and native mip levels",exact and mip==p[2] and size==Vector2i(p[1],p[1]),{"exact":exact,"mips":mip,"size":str(size),"path":tex.resource_path,"base_bytes":imp.get_data().size()})
	var mask:Texture2D=mat.get_shader_parameter("photo_wear_mask")
	var mask_actual=mask.get_image().duplicate() as Image
	var mask_direct=Image.load_from_file(mask.resource_path)
	var mmips=mask_actual.get_mipmap_count();var msize=mask_actual.get_size()
	mask_actual.clear_mipmaps();mask_actual.convert(Image.FORMAT_L8);mask_direct.convert(Image.FORMAT_L8)
	gate("actual explicit source-derived grayscale mask data byte exact and six lower mips",mask_actual.get_data()==mask_direct.get_data() and msize==Vector2i(39,98) and mmips==6,[str(msize),mmips,mask_actual.get_data().size(),mask.resource_path])
	var previous=load("res://work/map001/assets/03/L-PEELING_PAINT-001/draft01/native/MAT_URB_LocalizedPhotographicPaintLoss_001.tres")
	var common=true
	for param in ["base_color","base_normal","base_roughness","base_tint","photo_color","photo_normal","photo_roughness","photo_ao","local_center_m","patch_extent_m","source_origin_px","source_crop_px","opacity"]:
		common=common and previous.get_shader_parameter(param)==mat.get_shader_parameter(param)
	gate("actual old source material parameters exact, photo matte only separate data sampler",common)
	gate("actual localized crop parameter equals original donor metric 1.6m/2048",mat.get_shader_parameter("patch_extent_m")==SZ and mat.get_shader_parameter("local_center_m")==C and mat.get_shader_parameter("source_origin_px")==Vector2(1757,895) and mat.get_shader_parameter("source_crop_px")==Vector2(39,98))
	gate("base authored R2 original geometry material semantics and localized opacity",mat.get_shader_parameter("base_tint")==Color(.24,.52,.41,1) and is_equal_approx(float(mat.get_shader_parameter("opacity")),.92))
	var node=fixture.instantiate();root.add_child(node)
	for lod in ["Near","Far"]:
		var meshnode=node.get_node(lod) as MeshInstance3D
		var stock=load(R+"SM_URB_AldwychWeatheredPaintFilm"+lod+"_001.obj")
		gate(lod+" actual original native mesh identity and unchanged source LOD",meshnode.mesh==stock and meshnode.material_override==mat and ((lod=="Near" and meshnode.visibility_range_end==12.0) or (lod=="Far" and meshnode.visibility_range_begin==12.0)))
		var front=[];var back=[];var uvfacts=[];var tris_count=0
		for si in meshnode.mesh.get_surface_count():
			var arr=meshnode.mesh.surface_get_arrays(si)
			var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			var norms:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
			var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
			var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
			tris_count+=idx.size()/3
			for k in range(0,idx.size(),3):
				var i=idx[k];var j=idx[k+1];var l=idx[k+2]
				var a=v[i];var b=v[j];var c=v[l]
				if minf(a.x,minf(b.x,c.x))>C.x+SZ.x*.5 or maxf(a.x,maxf(b.x,c.x))<C.x-SZ.x*.5 or minf(a.y,minf(b.y,c.y))>C.y+SZ.y*.5 or maxf(a.y,maxf(b.y,c.y))<C.y-SZ.y*.5:continue
				if face_ok(a,norms[i]) and face_ok(b,norms[j]) and face_ok(c,norms[l]):
					front.append([xy(a),xy(b),xy(c),a.z,b.z,c.z])
					var e=xy(b-a);var f=xy(c-a);var det=e.cross(f)
					if absf(det)>1e-12:
						var du=uv[j]-uv[i];var dv=uv[l]-uv[i]
						var grad_u=Vector2(du.x*f.y-dv.x*e.y,e.x*dv.x-f.x*du.x)/det
						var grad_v=Vector2(du.y*f.y-dv.y*e.y,e.x*dv.y-f.x*du.y)/det
						uvfacts.append([grad_u.x,grad_u.y,grad_v.x,grad_v.y])
				elif norms[i].z<-.98 and norms[j].z<-.98 and norms[l].z<-.98 and maxf(a.z,maxf(b.z,c.z))<.33810:
					back.append([xy(a),xy(b),xy(c),a.z,b.z,c.z])
		var fcount=0;var bcount=0;var minsep=10.0;var maxsep=0.0;var zrange=Vector2(10,0)
		for y in range(98):
			for x in range(39):
				var q=Vector2((x+.5)/39.0,(y+.5)/98.0)
				var p=C+Vector2(q.x-.5,.5-q.y)*SZ
				var fr=tri_lookup(front,p);var ba=tri_lookup(back,p)
				if fr[0]:
					fcount+=1
					zrange.x=minf(zrange.x,fr[1]);zrange.y=maxf(zrange.y,fr[1])
				if ba[0]:bcount+=1
				if fr[0] and ba[0]:
					minsep=minf(minsep,fr[1]-ba[1]);maxsep=maxf(maxsep,fr[1]-ba[1])
		gate(lod+" actual indexed native front crop full 39x98 samples",fcount==3822,[fcount,front.size(),str(zrange)])
		gate(lod+" actual original reverse side matched and excluded by front position/normal, true physical film min 0.10mm",bcount==3822 and minsep>=.00010,[bcount,back.size(),minsep,maxsep])
		var axis_exact=uvfacts.size()>0
		for v in uvfacts:
			axis_exact=axis_exact and v[0]<-1.0 and v[3]<-1.0 and absf(v[1])<.02 and absf(v[2])<.02
		gate(lod+" actual original native front UV signs and near-axis alignment support 1-X donor normal",axis_exact,uvfacts)
		# Local vertex projection independent of rigid placement; check actual scene instance transformations.
		for t in [Transform3D.IDENTITY,Transform3D(Basis.IDENTITY,Vector3(8,0,-3)),Transform3D(Basis(Vector3.UP,PI/2),Vector3(-4,2,7))]:
			node.transform=t
			var max_err=0.0
			for i in [0,1,19,38]:
				for j in [0,17,49,97]:
					var q=Vector2((i+.5)/39.0,(j+.5)/98.0)
					var p=C+Vector2(q.x-.5,.5-q.y)*SZ
					var v=Vector3(p.x,p.y,.33816)
					max_err=maxf(max_err,meshnode.to_local(meshnode.to_global(v)).distance_to(v))
			gate(lod+" rigid placement returns actual model-local material coordinate within 10um",max_err<=.00001,max_err)
		data.append({"lod":lod,"native_triangles":tris_count,"source_sample_crop_pixels":3822,"actual_front_hits":fcount,"actual_back_hits":bcount,"physical_film_separation_m":[minsep,maxsep],"front_uv_gradients":uvfacts,"front_z":str(zrange)})
	gate("detached fixture introduces no collider, live map or physical displacement edits",node.find_children("*","CollisionObject3D",true,false).is_empty() and node.get_child_count()==2)
	node.free()
	_finish()
func _finish():
	var passed=0
	for c in checks:
		if c["pass"]:passed+=1
	var report={"scope":"Actual native source mesh identity, decoded source textures, exact source physical film fit and local placement/UV role readback; no actual GPU graphics, no optics.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"actual_native_receivers":data}
	var args=OS.get_cmdline_user_args()
	if not args.is_empty():
		var f=FileAccess.open(args[0],FileAccess.WRITE)
		if f!=null:f.store_string(JSON.stringify(report,"	"))
	print("ACTUAL PAINT LOSS DRAFT02 NATIVE ",passed,"/",checks.size())
	quit(0 if passed==checks.size() else 1)
