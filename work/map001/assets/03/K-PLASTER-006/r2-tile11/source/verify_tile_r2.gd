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
	var s=load(folder+"/PF_Rosewick_PhysicalDryDashPeriod_R2Tile11.tscn")
	var a=s.instantiate()
	root.add_child(a)
	gate("instance count",a.get_child_count()==32,a.get_child_count())
	gate("actual wall upward layout and forward +Z surface",a.global_transform.basis.y.distance_to(Vector3(0,0,1))<0.00001 and a.global_transform.basis.z.distance_to(Vector3(0,-1,0))<0.00001 and abs(a.position.y-1.56)<0.00001,a.transform)
	var mesh_data={}
	for q in expected.patches:
		var x=q.cell[0];var z=q.cell[1];var tier=q.tier;var n=a.get_node("Tile%d%d%s"%[x,z,tier]);var m=n.mesh
		mesh_data["%d%d%s"%[x,z,tier]]=m
		var data=m.surface_get_arrays(0);var v=data[Mesh.ARRAY_VERTEX];var normals=data[Mesh.ARRAY_NORMAL];var uv=data[Mesh.ARRAY_TEX_UV];var inds=data[Mesh.ARRAY_INDEX]
		var tris=inds.size()/3 if inds.size()>0 else v.size()/3
		gate("triangle exact "+n.name, int(tris)==int(q.triangles),tris)
		gate("one surface + UV + normal "+n.name,m.get_surface_count()==1 and normals.size()==v.size() and uv.size()==v.size())
		var bb=m.get_aabb()
		gate("native scale + real signed relief "+n.name,abs(bb.size.x-.39)<0.00001 and abs(bb.size.z-.39)<0.00001 and abs(bb.position.y-q.y_mm[0]/1000.)<0.00001 and abs(bb.end.y-q.y_mm[1]/1000.)<0.00001 and bb.size.y>0.0006,bb)
		gate("LOD mode "+n.name,(abs(n.visibility_range_end-1.6)<0.00001 and abs(n.visibility_range_begin)<0.00001) if tier=="Near" else (abs(n.visibility_range_begin-1.6)<0.00001 and abs(n.visibility_range_end-24.0)<0.00001))
	var base_folder=folder.path_join("../../r1/production").simplify_path()
	var original=load(base_folder+"/PF_Rosewick_PhysicalDryDashPeriod.tscn").instantiate()
	root.add_child(original)
	var matched_other=0
	for old in original.get_children():
		var new=a.get_node(str(old.name))
		if old.name=="Tile11Near":
			gate("only selected Tile11Near uses new actual native resource",old.mesh.resource_path!=new.mesh.resource_path and new.mesh.resource_path.ends_with("Near_R2.obj"))
		else:
			var eq=old.mesh.resource_path==new.mesh.resource_path and old.mesh.surface_get_arrays(0)==new.mesh.surface_get_arrays(0)
			gate("unchanged actual resource arrays "+old.name,eq)
			matched_other+=1 if eq else 0
		gate("actual inherited material exact "+old.name,old.material_override==new.material_override)
	gate("all 31 other native sources preserved",matched_other==31,matched_other)
	var old_vertices:PackedVector3Array=original.get_node("Tile11Near").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var new_vertices:PackedVector3Array=a.get_node("Tile11Near").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	# Compare actual decoded native float32 Vector3 objects; previous rounded decimal JSON-to-int key mismatches were not actual geometry differences. Original and revised imported arrays must both contain the actual same point.
	var new_map={}
	var old_map={}
	for v in new_vertices:new_map[v]=true
	for v in old_vertices:old_map[v]=true
	var actual=JSON.parse_string(FileAccess.get_file_as_string("res://fixed-centres.json"))
	var count=0
	var old_count=0
	var max_err=0.0
	for v in actual.centres:
		var k=Vector3(v[0],v[1],v[2])
		# Source decimal is interpreted by OBJ importer using native fast parsing, may differ <one float32 ULP. Find closest actual old native vertex, then compare exactly that actual Vector3 to new native array.
		var closest=Vector3.ZERO
		var distance=INF
		for q in old_vertices:
			var d=k.distance_squared_to(q)
			if d<distance:distance=d;closest=q
		if distance<0.0000000000001:
			old_count+=1
			max_err=max(max_err,sqrt(distance))
			if new_map.has(closest):count+=1
	gate("602 prior physical crown center actual native-to-native exact equality",old_count==602 and count==602,[old_count,count,max_err])
	var physical=load(base_folder+"/MAT_Rosewick_Physical.tres")
	var flat=load(base_folder+"/MAT_Rosewick_FlatFallback.tres")
	gate("physical and flat share true color and ORM",physical.albedo_texture==flat.albedo_texture and physical.roughness_texture==flat.roughness_texture and physical.normal_texture!=flat.normal_texture)
	gate("dielectric and actual roughness",physical.metallic==0.0 and physical.normal_enabled and physical.roughness_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_GREEN and physical.ao_texture_channel==StandardMaterial3D.TEXTURE_CHANNEL_RED)
	for mt in [physical,flat]:
		for tex in [mt.albedo_texture,mt.normal_texture,mt.roughness_texture]:
			var im=tex.get_image();gate("runtime imported 1K mips "+tex.resource_path,im.get_width()==1024 and im.get_height()==1024 and im.has_mipmaps(),im.get_mipmap_count())
	for z in range(4):
		for x in range(4):
			for ta in ["Near","Far"]:
				for tb in ["Near","Far"]:
					for axis in [0,2]:
						var nx=(x+1)%4 if axis==0 else x
						var nz=(z+1)%4 if axis==2 else z
						var wrap=(x==3 if axis==0 else z==3)
						var v=(x+1)*.39 if axis==0 else (z+1)*.39
						var w=0.0 if wrap else v
						var sh=Vector3(1.56,0,0) if axis==0 and wrap else (Vector3(0,0,1.56) if axis==2 and wrap else Vector3.ZERO)
						# Godot import flips v to top-left convention, so the native repeated Y UV shifts positively along +Z.
						var su=Vector2(1,0) if axis==0 and wrap else (Vector2(0,1) if axis==2 and wrap else Vector2.ZERO)
						var aa=edge(mesh_data["%d%d%s"%[x,z,ta]],axis,v)
						var bb=edge(mesh_data["%d%d%s"%[nx,nz,tb]],axis,w)
						var r=compare(aa,bb,sh,su)
						gate("mixed physical seam %d%d%s %d%s"%[x,z,ta,axis,tb],r.count==65 and r.position_m<0.000002 and r.normal<0.00002 and r.uv<0.00002 and r.negative_0p5mm>=0.00049,r)
	# Native receiver structural wall remains the only collider. Actual installed geometry is physical source facing +Z, source top is +Y.
	var host=Node3D.new()
	root.add_child(host)
	var support=StaticBody3D.new();var coll=CollisionShape3D.new();var b=BoxShape3D.new();b.size=Vector3(3.12,1.56,0.10)
	coll.shape=b;support.add_child(coll);host.add_child(support);support.position=Vector3(1.56,.78,-.05)
	var second=s.instantiate();host.add_child(second);second.position.x=1.56
	gate("native second source period uses world vertical axes",second.global_transform.basis.y.distance_to(Vector3(0,0,1))<0.00001 and abs(second.global_position.y-1.56)<0.00001,second.transform)
	await physics_frame
	await physics_frame
	var hits=0
	for j in range(8):
		for i in range(16):
			var p=Vector3(.095+i*.19,.095+j*.19,1.)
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
