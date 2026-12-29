extends SceneTree
var checks=[]
func gate(name, ok, detail=""):
	checks.append({"test":name,"pass":bool(ok),"detail":str(detail)})
func _initialize():
	call_deferred("run")
func edge(m,axis,pos):
	var arr=m.surface_get_arrays(0);var out={}
	var v=arr[Mesh.ARRAY_VERTEX];var n=arr[Mesh.ARRAY_NORMAL];var uv=arr[Mesh.ARRAY_TEX_UV]
	for i in range(v.size()):
		if abs(v[i][axis]-pos)<0.000002:
			var other=2 if axis==0 else 0
			out[int(round(v[i][other]*100000.0))]=[v[i],n[i],uv[i]]
	return out
func run():
	var p=OS.get_cmdline_user_args()[0]
	var ref=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	var sc=load(p+"/PF_Bramwell_RepairContact.tscn")
	var a=sc.instantiate();root.add_child(a)
	gate("two distinct distance tiers",a.get_child_count()==2)
	var meshes={}
	for d in ref.paired_native_meshes:
		var n=a.get_node(d.tier);var m=n.mesh;meshes[d.tier]=m;var arr=m.surface_get_arrays(0);var vv=arr[Mesh.ARRAY_VERTEX];var nn=arr[Mesh.ARRAY_NORMAL];var uv=arr[Mesh.ARRAY_TEX_UV];var ix=arr[Mesh.ARRAY_INDEX];var tr=ix.size()/3 if ix.size() else vv.size()/3
		gate("actual mesh triangle count "+d.tier,int(tr)==int(d.triangles),tr)
		gate("normal and UV bindings "+d.tier,m.get_surface_count()==1 and nn.size()==vv.size() and uv.size()==vv.size())
		var bb=m.get_aabb();gate("1.4m native correct source bounds "+d.tier,abs(bb.size.x-1.4)<0.000006 and abs(bb.size.z-1.4)<0.000006 and abs(bb.position.y-d.physical_y_mm[0]/1000.)<0.00001 and abs(bb.end.y-d.physical_y_mm[1]/1000.)<0.00001,bb)
		var threshold=abs(n.visibility_range_end-2.7)<0.00001 if d.tier=="Near" else abs(n.visibility_range_begin-2.7)<0.00001 and abs(n.visibility_range_end-36.)<0.00001
		gate("independent LOD mode "+d.tier,threshold)
	var control=load("res://planar.obj").surface_get_arrays(0)
	var native_up=control[Mesh.ARRAY_NORMAL][0]
	gate("actual identical imported planar normal encoding reference",native_up.distance_to(Vector3.UP)<0.000025 and control[Mesh.ARRAY_NORMAL].size()==4,native_up)
	for axis in [0,2]:
		for pos in [0.,1.4]:
			var n=edge(meshes.Near,axis,pos);var f=edge(meshes.Far,axis,pos);var count=0;var worst=0.;var wrong=0.;var host=0.
			for k in n:
				if not f.has(k):continue
				count+=1;var x=n[k];var y=f[k]
				worst=max(worst,max(x[0].distance_to(y[0]),max(x[1].distance_to(y[1]),x[2].distance_to(y[2]))));host=max(host,max(abs(x[0].y),x[1].distance_to(native_up)));wrong=max(wrong,x[0].distance_to(y[0]+Vector3(0,.0004,0)))
			gate("actual 161-station planar-compatible mixed boundary axis %d coord %.1f"%[axis,pos],count==161 and worst<.000012 and host<0.000012 and wrong>.00039,[count,worst,host,wrong])
	for name in ["Floated","Repair"]:
		var m=load(p+"/MAT_Bramwell_"+name+".tres")
		gate("dielectric + correctly routed actual roughness and AO "+name,m.metallic==0 and m.normal_enabled and m.roughness_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_RED)
		for tex in [m.albedo_texture,m.normal_texture,m.roughness_texture]:
			var im=tex.get_image();gate("2K imported with mipmaps "+tex.resource_path,im.get_width()==2048 and im.get_height()==2048 and im.has_mipmaps(),im.get_mipmap_count())
		gate("finite witness not forcibly tiled" if name=="Repair" else "standalone independently tileable mortar",m.texture_repeat==(name=="Floated"))
	var b=StaticBody3D.new();root.add_child(b);var c=CollisionShape3D.new();var sh=BoxShape3D.new();sh.size=Vector3(1.4,.15,1.4);c.shape=sh;b.add_child(c);b.position=Vector3(.7,-.075,.7)
	await physics_frame
	await physics_frame
	var hits=0
	for i in range(11):
		for j in range(11):
			var orig=Vector3(.065+i*.127,1,.065+j*.127);var tar=orig-Vector3(0,2,0)
			var h=root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(orig,tar))
			if h.has("collider") and h.collider==b and abs(h.position.y)<0.00002:hits+=1
	gate("121 real original support collider rays; material adds no physics",hits==121,hits)
	var passed=0
	for ch in checks:
		if ch.pass:passed+=1
		else:print("FAIL ",ch)
	var x={"engine":Engine.get_version_info().string,"scope":"Actual native resource/geometry/texture/collision checks. No GPU visual proof","passed":passed,"total":checks.size(),"checks":checks}
	FileAccess.open("res://checked.json",FileAccess.WRITE).store_string(JSON.stringify(x,"  "));print("NATIVE ",passed,"/",checks.size());quit(0 if passed==checks.size() else 1)
