extends SceneTree
func _initialize():call_deferred("run")
var checks=[]
func gate(k,v,d=""):checks.append({"name":k,"pass":bool(v),"detail":str(d)})
func aabb_of(n):
	var bb=n.mesh.get_aabb()
	var corners=[]
	for i in range(8):corners.append(n.global_transform*bb.get_endpoint(i))
	var lo=corners[0];var hi=corners[0]
	for v in corners:lo=Vector3(min(lo.x,v.x),min(lo.y,v.y),min(lo.z,v.z));hi=Vector3(max(hi.x,v.x),max(hi.y,v.y),max(hi.z,v.z))
	return AABB(lo,hi-lo)
func summarize(n,tier):
	var bounds=AABB();var set=false;var tris=0;var materials={}
	for q in n.get_children():
		if not String(q.name).ends_with(tier):continue
		var b=aabb_of(q);bounds=b if not set else bounds.merge(b);set=true
		var a=q.mesh.surface_get_arrays(0);var idx=a[Mesh.ARRAY_INDEX]
		tris+=(idx.size()/3 if idx!=null and idx.size()>0 else a[Mesh.ARRAY_VERTEX].size()/3)
		materials[str(q.material_override.resource_path)]=true
	return {"size":bounds,"tris":tris,"material_count":materials.size()}
func edge(n,tier,xvalue):
	var d={}
	for q in n.get_children():
		if not String(q.name).ends_with(tier):continue
		var a=q.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var normals=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV]
		for i in range(v.size()):
			var wp=q.global_transform*v[i]
			if abs(wp.x-xvalue)>0.000002:continue
			var floor=String(n.name).begins_with("Floor")
			var key=int(round((wp.z if floor else wp.y)*100000))
			var nor=q.global_transform.basis*normals[i]
			d[key]=[wp,nor,uv[i]]
	return d
func compare(a,b):
	var dp=0.;var dn=0.;var du=0.;var count=0
	for k in a:
		if not b.has(k):continue
		var x=a[k];var y=b[k];count+=1;dp=max(dp,x[0].distance_to(y[0]));dn=max(dn,x[1].distance_to(y[1]));du=max(du,x[2].distance_to(y[2]+Vector2(1,0)))
	return {"matched":count,"a":a.size(),"b":b.size(),"max_position_m":dp,"max_normal_diff":dn,"max_uv_difference":du}
func run():
	var kit=load("res://work/map001/production/fixtures/material-kit-receiver-qa/PF_Map001_MaterialReceiverKit_QA.tscn").instantiate()
	root.add_child(kit)
	var assetbase="res://work/map001/assets/03/"
	var floor_base=load(assetbase+"K-CERAMIC_TILE-002/r1/production/PF_Bramridge_OpticalTierFloorPeriod.tscn").instantiate()
	var wall_base=load(assetbase+"K-CONCRETE-007/r1/production/PF_Tavernell_PhysicalSurfacePeriod.tscn").instantiate()
	var names=["FloorHartward","FloorBramridgeClean","WallLinmere","WallCrowhurstR1"]
	var swapped={"FloorHartward":["Tile11Near","Tile11Far"],"FloorBramridgeClean":["Tile31Near","Tile31Far","Tile32Near","Tile32Far"],"WallLinmere":["Tile00Near","Tile00Far"],"WallCrowhurstR1":["Tile00Near","Tile00Far"]}
	var materials={"FloorHartward":"MAT_Hartward_","FloorBramridgeClean":"MAT_Bramridge_","WallLinmere":"MAT_Linmere_","WallCrowhurstR1":"MAT_Crowhurst_"}
	var stats={}
	for name in names:
		var inst=kit.get_node(NodePath(name));var floor=name.begins_with("Floor");var b=floor_base if floor else wall_base
		gate("actual unchanged native section count "+name,inst.get_child_count()==b.get_child_count(),inst.get_child_count())
		gate("preserve actual native root orientation "+name,inst.transform.basis==b.transform.basis,inst.transform.basis)
		for q in b.get_children():
			var v=inst.get_node(NodePath(String(q.name)))
			gate("actual mesh/RID and local transform and LOD identical "+name+"/"+str(v.name),v.mesh==q.mesh and v.transform==q.transform and v.visibility_range_begin==q.visibility_range_begin and v.visibility_range_end==q.visibility_range_end)
			if String(v.name) in swapped[name]:
				gate("one intended existing shader per receiver "+name+"/"+str(v.name),v.material_override is ShaderMaterial and String(v.material_override.resource_path).contains(materials[name]),v.material_override.resource_path)
			else:gate("unchanged original material "+name+"/"+str(v.name),v.material_override==q.material_override,v.material_override.resource_path)
		stats[name]={}
		for tier in ["Near","Far"]:
			var m=summarize(inst,tier);var bounds=m.size
			stats[name][tier]={"world_bounds":[[bounds.position.x,bounds.position.y,bounds.position.z],[bounds.end.x,bounds.end.y,bounds.end.z]],"triangles":m.tris,"material_resources":m.material_count}
			gate("true source width installed "+name+"/"+tier,abs(bounds.size.x-(2.26 if floor else 2.1023159))<.00001,bounds)
	# Installed repeats, actual imported vertex/normal/UV interface; source period phase deliberately wraps.
	for item in [["FloorHartward","FloorBramridgeClean",2.26],["WallLinmere","WallCrowhurstR1",2.1023159]]:
		var l=kit.get_node(NodePath(item[0]));var r=kit.get_node(NodePath(item[1]))
		for ta in ["Near","Far"]:
			for tb in ["Near","Far"]:
				var a1=edge(l,ta,item[2]);var a2=edge(r,tb,item[2]);var d=compare(a1,a2)
				gate("installed repeat seam "+item[0]+" "+ta+" to "+tb,d.matched==d.a and d.a==d.b and d.a>2 and d.max_position_m<.000003 and d.max_normal_diff<.00002 and d.max_uv_difference<.00002,d)
	# Deliberately overlap visual veneer's junction: actual wall bottom below minimum actual floor relief and floor extends behind deepest signed wall recession. No claim about physical surface-contact collider; these are actual imported bounds and designed overlap, not GPU image.
	var margins=[]
	for wt in ["Near","Far"]:
		for ft in ["Near","Far"]:
			var w1=summarize(kit.get_node("WallLinmere"),wt).size;var w2=summarize(kit.get_node("WallCrowhurstR1"),wt).size;var z1=summarize(kit.get_node("FloorHartward"),ft).size;var z2=summarize(kit.get_node("FloorBramridgeClean"),ft).size
			var wy=min(w1.position.y,w2.position.y);var wz=min(w1.position.z,w2.position.z)
			var fy=min(z1.position.y,z2.position.y);var fz=max(z1.position.z,z2.position.z)
			gate("real veneer junction overlap margin "+wt+"/"+ft,fy-wy>.001 and wz-fz>.001,[fy-wy,wz-fz])
			margins.append({"wall":wt,"floor":ft,"wall_below_floor_margin_m":fy-wy,"floor_behind_wall_margin_m":wz-fz})
	await physics_frame
	await physics_frame
	var fs=kit.get_node("NominalStructuralFloor");var ws=kit.get_node("NominalStructuralWall");var sp=root.world_3d.direct_space_state;var floor_hits=0;var wall_hits=0
	for z in range(8):
		for x in range(16):
			var f=Vector3(.1+x*.282,1.,.1+z*.26)
			var hit=sp.intersect_ray(PhysicsRayQueryParameters3D.create(f,f+Vector3.DOWN*2))
			if not hit.is_empty() and hit.collider==fs and abs(hit.position.y)<.00005:floor_hits+=1
			var w=Vector3(.12+x*.26,.08+z*.255,1.)
			hit=sp.intersect_ray(PhysicsRayQueryParameters3D.create(w,w+Vector3(0,0,-2)))
			if not hit.is_empty() and hit.collider==ws and abs(hit.position.z)<.00005:wall_hits+=1
	gate("original nominal collision support floor 128/128",floor_hits==128,floor_hits)
	gate("original nominal collision support wall 128/128",wall_hits==128,wall_hits)
	var count=0
	for ck in checks:
		if ck.pass:count+=1
		else:print("FAIL ",ck)
	var a={"native_engine":Engine.get_version_info().string,"scope":"Actual native imported mesh identity, installed repeated edge positions/normals/UV, bounds overlap, nominal independent box collider and shader resource bindings. Headless dummy, no GPU, no integration or gameplay map signoff; all assets remain held.","passed":count,"total":checks.size(),"native_actual_mesh_stats":stats,"junction_bound_margins":margins,"checks":checks}
	var f=FileAccess.open("res://kit-check.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(a,"  "));print("MaterialKit ",count,"/",checks.size());floor_base.free();wall_base.free();quit(0 if count==checks.size() else 1)
