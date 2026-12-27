extends SceneTree
const ROOT := "res://Map001/Materials/K-CONCRETE-003/"
var checks: Array = []
var errors: Array = []
var records: Array = []
func check(label: String, ok: bool) -> void:
	checks.append({"name":label,"pass":ok})
	if not ok: errors.append(label)
func _initialize() -> void:
	call_deferred("run_all")
func run_all() -> void:
	var recipe = JSON.parse_string(FileAccess.get_file_as_string("res://native_expected.json"))
	var reg = JSON.parse_string(FileAccess.get_file_as_string("res://native_optics.json"))
	var packed = load(ROOT+"PF_URB_Serrin_BoardCast_003.tscn") as PackedScene
	var ctrl = load(ROOT+"PF_URB_Serrin_FlatControl.tscn") as PackedScene
	check("both actual native scenes load",packed != null and ctrl != null)
	if not packed or not ctrl: finish();return
	var node = packed.instantiate()
	var blank = ctrl.instantiate()
	check("one near one far, flat outside actual prefab",node.get_child_count()==2 and blank.get_child_count()==1 and not node.has_node("FlatControl"))
	for t in recipe.tiers:
		var kind:String=t.tier
		var host=blank if kind=="FlatControl" else node
		var inst=host.get_node(kind) as MeshInstance3D
		var mesh=inst.mesh as ArrayMesh
		check(kind+" actual native mesh",mesh!=null and mesh.get_surface_count()==2)
		if not mesh: continue
		var total:=0
		var face=mesh.surface_get_arrays(0)
		var pts:PackedVector3Array=face[Mesh.ARRAY_VERTEX]
		var nrm:PackedVector3Array=face[Mesh.ARRAY_NORMAL]
		var uv:PackedVector2Array=face[Mesh.ARRAY_TEX_UV]
		var tangent:PackedFloat32Array=face[Mesh.ARRAY_TANGENT]
		var inds:PackedInt32Array=face[Mesh.ARRAY_INDEX]
		for s in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(s)
			var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			total+=int(ix.size()/3)
		check(kind+" native triangle totals preserved",total==int(t.triangles) and inds.size()==3*int(t.front_triangles))
		check(kind+" authored normals, UVs, tangent frame",pts.size()>0 and nrm.size()==pts.size() and uv.size()==pts.size() and tangent.size()==4*pts.size())
		var bounds=mesh.get_aabb()
		check(kind+" meter dimensions",abs(bounds.size.x-.768)<.00009 and abs(bounds.size.y-.512)<.00009)
		var mi=inst.get_surface_override_material(0) as StandardMaterial3D
		var cut=inst.get_surface_override_material(1) as StandardMaterial3D
		check(kind+" separate finished face and return",mi!=null and cut!=null and mi!=cut)
		if mi:
			check(kind+" native resolved PBR policies",mi.albedo_texture!=null and mi.roughness_texture!=null and mi.ao_texture==mi.roughness_texture and mi.normal_enabled and mi.normal_texture!=null and mi.metallic==0 and mi.ao_enabled and mi.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN)
			var npath:String=mi.normal_texture.resource_path.get_file()
			check(kind+" appropriate matched or flat optics",npath==("Serrin_NormalFlatGL.png" if kind=="FlatControl" else "Serrin_Normal"+kind+"MatchedGL.png"))
			check(kind+" texture resolutions",mi.albedo_texture.get_size()==Vector2(1920,1280) and mi.normal_texture.get_size()==Vector2(1920,1280))
		var lo:float=INF;var hi:float=-INF;var nonfinite:=0;var facing:=0;var cpos={}
		for i in pts.size():
			var pt=pts[i]
			if not pt.is_finite() or not nrm[i].is_finite() or not uv[i].is_finite():nonfinite+=1
			if nrm[i].z>.48: facing+=1
			lo=minf(lo,pt.z*1000.0);hi=maxf(hi,pt.z*1000.0)
			var key=Vector2i(roundi(pt.x*100000),roundi(pt.y*100000))
			cpos[key]=pt.z*1000.
		var miss:=0;var maxerr:=0.0
		for v in t.front_vertex_probes_xyz_mm:
			var key=Vector2i(roundi(v[0]*100),roundi(v[1]*100))
			var best:=INF
			for dx in [-1,0,1]:
				for dy in [-1,0,1]:
					var k=key+Vector2i(dx,dy)
					if cpos.has(k): best=minf(best,absf(float(cpos[k])-float(v[2])))
			if best==INF:miss+=1
			else:maxerr=maxf(maxerr,best)
		check(kind+" all data finite and faces point out",nonfinite==0 and facing==pts.size())
		check(kind+" metric point identities transfer",miss==0 and maxerr<.045)
		check(kind+" native relief range transfers",abs(lo-float(t.front_range_mm[0]))<.045 and abs(hi-float(t.front_range_mm[1]))<.045)
		if kind=="Near": check("near contains >1.5mm real topography",hi-lo>1.5)
		if kind=="FlatControl":check("matched flat control has no topography",hi-lo<.01)
		if kind=="Far":check("active distance handoff has distinct reduced geometry",inst.visibility_range_begin==2.25 and node.get_node("Near").visibility_range_end==2.25)
		records.append({"kind":kind,"triangles":total,"face_vertices":pts.size(),"actual_zrange_mm":[lo,hi],"missing_registered_samples":miss,"sample_count":t.front_vertex_probes_xyz_mm.size(),"max_vertex_z_error_mm":maxerr,"outward_points":facing,"native_first_uv":[uv[0].x,uv[0].y],"surface_names":[mesh.surface_get_name(0),mesh.surface_get_name(1)]})
	for e in reg:
		check(str(e.tier)+" optically registered source and deliberate wrong-normal negative control",e.sampled_actual_triangular_surface_points==1920*1280 and e.p50_p95_p99_max_residual_reconstruction_error_degrees[2]<.65 and e.p50_p95_p99_max_wrong_full_normal_on_actual_geometry_degrees[2]>.9)
	node.free();blank.free();finish()
func finish() -> void:
	var out={"engine":Engine.get_version_info().string,"scope":"Godot headless import + native CPU mesh/material and actual geometric coordinates; no Godot rendered pixels, GPU timing or game map placement.","checks":checks,"errors":errors,"native_mesh_readbacks":records}
	var fp=FileAccess.open("res://native-observed.json",FileAccess.WRITE)
	fp.store_string(JSON.stringify(out,"\t")+"\n");fp.close()
	print("Serrin Oracle: ",checks.size()-errors.size(),"/",checks.size()," ",errors)
	quit(0 if errors.is_empty() else 2)

