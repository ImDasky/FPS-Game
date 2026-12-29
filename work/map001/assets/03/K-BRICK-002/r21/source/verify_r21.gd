extends SceneTree
var checks=[]
func gate(name, ok, detail=""):
	checks.append({"test":name,"pass":bool(ok),"detail":str(detail)})
func edge(mesh:Mesh, axis:int, value:float)->Dictionary:
	var d={}
	var a=mesh.surface_get_arrays(0)
	var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var other=2 if axis==0 else 0
	for i in range(v.size()):
		if abs(v[i][axis]-value)<0.000002:
			var k=int(round(v[i][other]*100000.0))
			d[k]=[v[i],n[i],u[i]]
	return d
func compare(a,b,shift:Vector3,shift_uv:Vector2)->Dictionary:
	var count=0
	var dp=0.
	var dn=0.
	var du=0.
	var wrong=0.
	for k in a:
		var target=k-int(round((shift.x+shift.z)*100000.0))
		# shift may be perpendicular to along-edge coordinate; use the counterpart key unchanged if possible.
		if b.has(k):target=k
		if not b.has(target):continue
		var x=a[k];var y=b[target];count+=1
		dp=max(dp,x[0].distance_to(y[0]+shift));dn=max(dn,x[1].distance_to(y[1]));du=max(du,x[2].distance_to(y[2]+shift_uv));wrong=max(wrong,x[0].distance_to(y[0]+shift+Vector3(0,0.0005,0)))
	return {"count":count,"position_m":dp,"normal":dn,"uv":du,"negative_0p5mm":wrong}
func _initialize():
	call_deferred("run")
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var expected=JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	var s=load(folder+"/PF_Tallowick_LocalizedLipR21.tscn")
	var a=s.instantiate()
	root.add_child(a)
	gate("instance count",a.get_child_count()==8,a.get_child_count())
	gate("actual wall upward layout and forward +Z surface",a.global_transform.basis.y.distance_to(Vector3(0,0,1))<0.00001 and a.global_transform.basis.z.distance_to(Vector3(0,-1,0))<0.00001 and abs(a.position.y-1.0)<0.00001,a.transform)
	var mesh_data={}
	var r1dir=folder.get_base_dir().get_base_dir()+"/r1/production"
	for q in expected.patches:
		var x=q.cell[0];var z=q.cell[1];var tier=q.tier;var n=a.get_node("Tile%d%d%s"%[x,z,tier]);var m=n.mesh
		mesh_data["%d%d%s"%[x,z,tier]]=m
		gate("native exact shared R1 or local R2.1 mesh path "+n.name,m.resource_path.ends_with(q.dependency),m.resource_path)
		gate("native shared original R1 material "+n.name,n.material_override.resource_path.ends_with("/r1/production/MAT_Tallowick_Physical.tres"),n.material_override.resource_path)
		var data=m.surface_get_arrays(0);var v=data[Mesh.ARRAY_VERTEX];var normals=data[Mesh.ARRAY_NORMAL];var uv=data[Mesh.ARRAY_TEX_UV];var inds=data[Mesh.ARRAY_INDEX]
		var tris=inds.size()/3 if inds.size()>0 else v.size()/3
		gate("triangle exact "+n.name, int(tris)==int(q.triangles),tris)
		gate("one surface + UV + normal "+n.name,m.get_surface_count()==1 and normals.size()==v.size() and uv.size()==v.size())
		var bb=m.get_aabb()
		gate("native scale + real signed relief "+n.name,abs(bb.size.x-.5)<0.00001 and abs(bb.size.z-.5)<0.00001 and abs(bb.position.y-q.y_mm[0]/1000.)<0.00001 and abs(bb.end.y-q.y_mm[1]/1000.)<0.00001 and bb.size.y>0.0006,bb)
		gate("LOD mode "+n.name,(abs(n.visibility_range_end-2.7)<0.00001 and abs(n.visibility_range_begin)<0.00001) if tier=="Near" else (abs(n.visibility_range_begin-2.7)<0.00001 and abs(n.visibility_range_end-36.0)<0.00001))
	var physical=load(r1dir+"/MAT_Tallowick_Physical.tres")
	var flat=load(r1dir+"/MAT_Tallowick_FlatFallback.tres")
	gate("physical and flat share true color and ORM",physical.albedo_texture==flat.albedo_texture and physical.roughness_texture==flat.roughness_texture and physical.normal_texture!=flat.normal_texture)
	gate("dielectric and actual roughness",physical.metallic==0.0 and physical.normal_enabled and physical.roughness_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_GREEN and physical.ao_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_RED)
	for mt in [physical,flat]:
		for tex in [mt.albedo_texture,mt.normal_texture,mt.roughness_texture]:
			var im=tex.get_image();gate("runtime imported 2K mips "+tex.resource_path,im.get_width()==2048 and im.get_height()==2048 and im.has_mipmaps(),im.get_mipmap_count())
	for z in range(2):
		for x in range(2):
			for ta in ["Near","Far"]:
				for tb in ["Near","Far"]:
					for axis in [0,2]:
						var nx=(x+1)%2 if axis==0 else x
						var nz=(z+1)%2 if axis==2 else z
						var wrap=(x==1 if axis==0 else z==1)
						var v=(x+1)*.5 if axis==0 else (z+1)*.5
						var w=0.0 if wrap else .5
						var sh=Vector3(1.0,0,0) if axis==0 and wrap else (Vector3(0,0,1.0) if axis==2 and wrap else Vector3.ZERO)
						# Godot import flips v to top-left convention, so the native repeated Y UV shifts positively along +Z.
						var su=Vector2(1,0) if axis==0 and wrap else (Vector2(0,1) if axis==2 and wrap else Vector2.ZERO)
						var aa=edge(mesh_data["%d%d%s"%[x,z,ta]],axis,v)
						var bb=edge(mesh_data["%d%d%s"%[nx,nz,tb]],axis,w)
						var r=compare(aa,bb,sh,su)
						gate("mixed physical seam %d%d%s %d%s"%[x,z,ta,axis,tb],r.count==121 and r.position_m<0.000002 and r.normal<0.00002 and r.uv<0.00002 and r.negative_0p5mm>=0.00049,r)
	# Native receiver structural wall remains the only collider. Actual installed geometry is physical source facing +Z, source top is +Y.
	var host=Node3D.new()
	root.add_child(host)
	var support=StaticBody3D.new();var coll=CollisionShape3D.new();var b=BoxShape3D.new();b.size=Vector3(2.0,1.0,0.10)
	coll.shape=b;support.add_child(coll);host.add_child(support);support.position=Vector3(1.0,.5,-.05)
	var second=s.instantiate();host.add_child(second);second.position.x=1.0
	gate("native second source period uses world vertical axes",second.global_transform.basis.y.distance_to(Vector3(0,0,1))<0.00001 and abs(second.global_position.y-1.0)<0.00001,second.transform)
	await physics_frame
	await physics_frame
	var hits=0
	for j in range(8):
		for i in range(16):
			var p=Vector3(.06+i*.125,.06+j*.125,1.)
			var ray=PhysicsRayQueryParameters3D.create(p,p-Vector3(0,0,2));var hit=root.world_3d.direct_space_state.intersect_ray(ray)
			if hit.has("collider") and hit.collider==support and abs(hit.position.z)<0.00002:hits+=1
	gate("128 collision rays retain original vertical substrate",hits==128,hits)
	var passed=0
	for g in checks:
		if g.pass:passed+=1
		else:print("FAIL ",g)
	var out={"passed":passed,"total":checks.size(),"checks":checks,"engine":Engine.get_version_info().string,"scope":"Godot native CPU resource + physical seam + substrate ray checks, not GPU visual"}
	var f=FileAccess.open("res://checked.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "))
	print("NATIVE",passed,"/",checks.size());quit(0 if passed==checks.size() else 1)
