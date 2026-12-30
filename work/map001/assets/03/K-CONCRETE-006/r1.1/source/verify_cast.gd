extends SceneTree
var checks=[]
func gate(name,ok,detail=""):
	checks.append({"test":name,"pass":bool(ok),"detail":str(detail)})
func _initialize():
	call_deferred("run")
func native_edge(m,axis,pos,zfilter=-100.):
	var ar=m.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var n=ar[Mesh.ARRAY_NORMAL];var u=ar[Mesh.ARRAY_TEX_UV];var out={}
	for i in range(v.size()):
		if abs(v[i][axis]-pos)<0.000001 and (zfilter< -99 or abs(v[i].z-zfilter)<0.000001):
			var k=int(round(v[i][1-axis]*100000.0))
			out[k]=[v[i],n[i],u[i]]
	return out
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var ref=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	var sc=load(folder+"/PF_Bexley_PairedCastMaterialWitness.tscn");var a=sc.instantiate();root.add_child(a);gate("two distinct panel captures and shared returns",a.get_child_count()==6)
	var geom={}
	for q in ref.native_geometry:
		var name="Panel%d%s"%[q.panel,q.tier];var n=a.get_node(name);var m=n.mesh;geom[name]=m;var ar=m.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var nn=ar[Mesh.ARRAY_NORMAL];var uv=ar[Mesh.ARRAY_TEX_UV];var inds=ar[Mesh.ARRAY_INDEX];var tris=inds.size()/3 if inds.size() else v.size()/3
		gate("actual imported triangle count "+name,int(tris)==int(q.triangles),tris)
		var bb=m.get_aabb();gate("true 0.8×1.6m swatch "+name,abs(bb.size.x-.8)<0.000006 and abs(bb.size.y-1.6)<0.000006,bb)
		gate("valid native UV + normals "+name,uv.size()==v.size() and nn.size()==v.size() and m.get_surface_count()==1)
		var ulo=1.0;var uhi=0.0;var vlo=1.0;var vhi=0.0
		for t in uv:ulo=min(ulo,t.x);uhi=max(uhi,t.x);vlo=min(vlo,t.y);vhi=max(vhi,t.y)
		gate("actual isolated atlas interior "+name,ulo>=q.panel*.5+.0077 and uhi<=q.panel*.5+.4923 and vlo>=.0077 and vhi<=.9923,[ulo,uhi,vlo,vhi])
		if q.tier!="Return":gate("true incoming source relief depth "+name,abs(bb.position.z-q.source_y_mm_minmax[0]/1000.)<0.00001 and abs(bb.end.z-q.source_y_mm_minmax[1]/1000.)<0.00001 and bb.size.z>0.002,bb)
		else:gate("true closed return depth "+name,abs(bb.position.z)<0.000002 and abs(bb.end.z-.0292)<0.000002,bb)
	gate("actual 8mm geometry joint, not texture",abs(a.get_node("Panel1Near").position.x-a.get_node("Panel0Near").mesh.get_aabb().end.x-.008)<0.000006)
	for k in range(2):
		for ax in [0,1]:
			for pos in [0.,.8] if ax==0 else [0.,1.6]:
				var near=native_edge(geom["Panel%dNear"%k],ax,pos);var far=native_edge(geom["Panel%dFar"%k],ax,pos);var ret=native_edge(geom["Panel%dReturn"%k],ax,pos,.0292);var count=0;var d=0.;var rd=0.;var wrong=0.
				for v in near:
					if not far.has(v) or not ret.has(v):continue
					count+=1;var nn=near[v];var ff=far[v];var rr=ret[v];d=max(d,max(nn[0].distance_to(ff[0]),max(nn[1].distance_to(ff[1]),nn[2].distance_to(ff[2]))));rd=max(rd,nn[0].distance_to(rr[0]));wrong=max(wrong,nn[0].distance_to(ff[0]+Vector3(0,0,.0005)))
				gate("actual mixed/front-return edge "+str([k,ax,pos]),count==(161 if ax==0 else 81) and d<0.000012 and rd<0.000002 and wrong>=.00049,[count,d,rd,wrong])
	var m=load(folder+"/MAT_Bexley_Physical.tres");var f=load(folder+"/MAT_Bexley_FlatAtlas.tres")
	gate("actual native dielectric PBR atlas",m.metallic==0. and m.normal_enabled and not m.texture_repeat and m.roughness_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_RED)
	gate("standalone full normal differs from physical residual; actual albedo ORM shared",m.normal_texture!=f.normal_texture and m.albedo_texture==f.albedo_texture and m.roughness_texture==f.roughness_texture)
	for x in [m.albedo_texture,m.normal_texture,m.roughness_texture,f.normal_texture]:
		var img=x.get_image();gate("actual 2K native atlas + mip chain "+x.resource_path,img.get_width()==2048 and img.get_height()==2048 and img.has_mipmaps(),img.get_mipmap_count())
		var raw=Image.load_from_file(ProjectSettings.globalize_path(x.resource_path));img.convert(Image.FORMAT_RGBA8);raw.convert(Image.FORMAT_RGBA8);gate("actual exported-ready level zero unchanged "+x.resource_path,img.get_data().slice(0,2048*2048*4)==raw.get_data())
	var host=StaticBody3D.new();root.add_child(host);var c=CollisionShape3D.new();var shape=BoxShape3D.new();shape.size=Vector3(1.608,1.6,.1);c.shape=shape;host.add_child(c);host.position=Vector3(.804,.8,-.06)
	await physics_frame
	await physics_frame
	var hit=0
	for i in range(16):
		for j in range(8):
			var p=Vector3(.05+i*.1,.1+j*.2,1.);var q=root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p,p-Vector3(0,0,2.)))
			if q.has("collider") and q.collider==host and abs(q.position.z+.01)<.00001:hit+=1
	gate("128 actual original wall support contacts unchanged",hit==128,hit)
	var count=0
	for q in checks:
		if q.pass:count+=1
		else:print("FAIL ",q)
	FileAccess.open("res://checked.json",FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Actual native resource/mesh/texture/collision checks, not a Godot GPU visual frame.","passed":count,"total":checks.size(),"checks":checks},"  "));print("NATIVE ",count,"/",checks.size());quit(0 if count==checks.size() else 1)
