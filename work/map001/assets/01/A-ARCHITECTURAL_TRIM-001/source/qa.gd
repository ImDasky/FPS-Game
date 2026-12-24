extends SceneTree
const SCENE := "res://map001/architecture/A-ARCHITECTURAL_TRIM-001/PF_URB_Shopfront_Pilaster_Base_050_001.tscn"
var bad: PackedStringArray = []
var rows := {}
func check(ok:bool, what:String) -> void:
	if not ok: bad.append(what)
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var scene:PackedScene=load(SCENE)
	if not scene: printerr("scene-load-failed"); quit(2); return
	var n := scene.instantiate()
	root.add_child(n)
	await process_frame
	await physics_frame
	await physics_frame
	var out := OS.get_environment("SHOE_QA_DIR")
	for pick in ["Near","Distant"]:
		var node:MeshInstance3D=n.get_node(pick)
		var mesh:Mesh=node.mesh
		if not mesh or mesh.get_surface_count()!=1: printerr("mesh absent: ",pick); quit(2); return
		var a=mesh.surface_get_arrays(0)
		var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]; var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]; var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var ts:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]; var box: AABB = mesh.get_aabb()
		var deg:int=0; var flipped:int=0; var uv_zero:int=0; var max_n_err:=0.; var max_t_err:=0.
		var weld:Dictionary={}; var bound_edges:int=0; var nonmanifold:int=0
		for i in range(0,idx.size(),3):
			var i0:=idx[i]; var i1:=idx[i+1]; var i2:=idx[i+2]
			var cross: Vector3 = (v[i2]-v[i0]).cross(v[i1]-v[i0])
			if cross.length()<0.000000001: deg+=1
			if cross.normalized().dot((normal[i0]+normal[i1]+normal[i2]).normalized()) < 0.45: flipped+=1
			if absf((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))<0.0000000001: uv_zero+=1
			for pair in [[i0,i1],[i1,i2],[i2,i0]]:
				var a1:Vector3i=Vector3i((v[pair[0]]*100000.0).round()); var a2:Vector3i=Vector3i((v[pair[1]]*100000.0).round())
				var key: String=str(a1)+"|"+str(a2) if a1<a2 else str(a2)+"|"+str(a1)
				weld[key]=weld.get(key,0)+1
		for key in weld:
			if weld[key]==1: bound_edges+=1
			elif weld[key]!=2: nonmanifold+=1
		for i in range(normal.size()):
			max_n_err=maxf(max_n_err,absf(normal[i].length()-1.))
			var tang:=Vector3(ts[i*4],ts[i*4+1],ts[i*4+2])
			max_t_err=maxf(max_t_err,absf(normal[i].dot(tang)))
		var mat:StandardMaterial3D=node.material_override
		var deps:=mat and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture
		check(deps,pick+" material"); check(v.size()>80 and idx.size() %3==0,pick+" topology count")
		check(deg==0 and flipped==0 and uv_zero==0 and bound_edges==0 and nonmanifold==0,pick+" winding, UV or closed surface")
		check(max_n_err<0.01 and max_t_err<0.02,pick+" vertex frames")
		check(box.position.is_equal_approx(Vector3(-.25,0,0)) and box.size.is_equal_approx(Vector3(.5,.32,.242)),pick+" dimension")
		rows[pick]={"points":v.size(),"triangles":idx.size()/3,"aabb_m":[box.position.x,box.position.y,box.position.z,box.size.x,box.size.y,box.size.z],"normal_length_error":max_n_err,"orthogonality_error":max_t_err,"uv_collapsed":uv_zero,"degenerate":deg,"wrong_winding":flipped,"boundary_edges_welded":bound_edges,"nonmanifold_edges_welded":nonmanifold,"four_pbr_maps_resolve":bool(deps),"material":mat.resource_path}
		var pts:=[]; var ns:=[]; var us:=[]
		for i in range(v.size()):
			pts.append([v[i].x,v[i].y,v[i].z]);ns.append([normal[i].x,normal[i].y,normal[i].z]);us.append([uv[i].x,uv[i].y])
		var f:=FileAccess.open(out+"/"+pick+".mesh.json",FileAccess.WRITE)
		f.store_string(JSON.stringify({"verts":pts,"normals":ns,"uv":us,"indices":Array(idx)}))
	check(rows.Distant.triangles < rows.Near.triangles *0.48,"LOD reduction")
	check(n.get_node("Near").visibility_range_end==n.get_node("Distant").visibility_range_begin,"LOD bound")
	var world:PhysicsDirectSpaceState3D = n.get_world_3d().direct_space_state
	var rays: Dictionary = {}
	for item in [["toe",Vector3(0,.030,.4),Vector3(0,.03,-.03),true],["socket",Vector3(0,.29,.30),Vector3(0,.29,-.03),true],["above",Vector3(0,.33,.4),Vector3(0,.33,-.03),false],["beside",Vector3(.26,.03,.4),Vector3(.26,.03,-.03),false],["behind",Vector3(0,.5,-.02),Vector3(0,-.05,-.02),false]]:
		var result=world.intersect_ray(PhysicsRayQueryParameters3D.create(item[1],item[2]))
		var hit=not result.is_empty()
		rays[item[0]]={"expected":item[3],"hit":hit,"hit_m":null if not hit else [result.position.x,result.position.y,result.position.z]}
		check(hit==item[3],"ray "+str(item[0]))
	rows["rays"]=rays
	rows["engine"]=Engine.get_version_info().get("string")
	rows["errors"]=Array(bad)
	var f:=FileAccess.open(out+"/native-receipt.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(rows,"  ")+"\n")
	print(JSON.stringify(rows))
	n.queue_free()
	quit(0 if bad.size()==0 else 1)
