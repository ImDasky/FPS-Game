extends SceneTree
## Runs in a new Godot process; reads imported triangles instead of GLB metadata.
const N_TRI := 59760
const LOSS := 530.3008
const MM_TOL := 0.03
const VOLUME_TOL := 1.0
const SHAPES := ["control","jamb","wrong_units","backwards"]
func _initialize() -> void:
	call_deferred("run")

func record(label: String) -> Dictionary:
	var path := "res://%s.glb" % label
	var packed := ResourceLoader.load(path, "PackedScene", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	if packed == null:
		return {"error":"scene did not import"}
	var scene := packed.instantiate() as Node3D
	if scene == null:
		return {"error":"non-spatial root"}
	root.add_child(scene)
	var inst: MeshInstance3D = scene as MeshInstance3D
	var descend := scene.find_children("*","MeshInstance3D",true,false)
	if (1 if inst != null else 0)+descend.size() != 1:
		scene.free()
		return {"error":"expected one mesh"}
	if inst == null:
		inst = descend[0] as MeshInstance3D
	var faces := inst.mesh.get_faces()
	if faces.is_empty():
		scene.free()
		return {"error":"missing triangles"}
	var lo := Vector3(INF,INF,INF)
	var hi := Vector3(-INF,-INF,-INF)
	var transform_to_world := inst.global_transform
	var volume := 0.0
	var front := -INF
	var back := -INF
	for i in range(0,faces.size(),3):
		var a: Vector3 = 1000.0 * (transform_to_world * faces[i])
		var b: Vector3 = 1000.0 * (transform_to_world * faces[i+1])
		var c: Vector3 = 1000.0 * (transform_to_world * faces[i+2])
		volume += float(a.dot((b-a).cross(c-a))) / 6.0
		for p: Vector3 in [a,b,c]:
			lo = lo.min(p)
			hi = hi.max(p)
			if absf(p.x-60.0)<MM_TOL and absf(p.z)<MM_TOL:
				front = maxf(front,p.y)
			if absf(p.x-60.0)<MM_TOL and absf(p.z+60.0)<MM_TOL:
				back = maxf(back,p.y)
	scene.free()
	return {"triangles":int(faces.size()/3),"min_mm":[lo.x,lo.y,lo.z],"max_mm":[hi.x,hi.y,hi.z],
		"volume_mm3":absf(volume),"import_winding_signed_mm3":volume,
		"front_top_mm":front if is_finite(front) else null, "back_top_mm":back if is_finite(back) else null}

func bounds_ok(r: Dictionary) -> bool:
	if not r.has("min_mm"): return false
	for j in range(3):
		if absf(float(r.min_mm[j])-float([0,0,-60][j]))>MM_TOL or absf(float(r.max_mm[j])-float([120,40,0][j]))>MM_TOL: return false
	return true

func top_ok(x: Variant,h: float) -> bool:
	return x != null and absf(float(x)-h)<=MM_TOL

func run() -> void:
	var out: Dictionary = {}
	for id: String in SHAPES: out[id] = record(id)
	var ok := true
	for id: String in SHAPES:
		var r: Dictionary = out[id]
		if not r.has("volume_mm3"):
			ok=false
			continue
		var test_as_intact := id=="control"
		var vol_target := 288000.0 if test_as_intact else (288000.0-LOSS)
		r["gates"]={"base_triangles":r.triangles==N_TRI,"world_bounds":bounds_ok(r),
			"volume":absf(float(r.volume_mm3)-vol_target)<=VOLUME_TOL,
			"chip_on_correct_edge":top_ok(r.front_top_mm,40.0 if test_as_intact else 36.0) and top_ok(r.back_top_mm,40.0)}
		r["verdict"] = "accept" if not r.gates.values().has(false) else "reject"
		if id=="control" or id=="jamb":
			ok=ok and r.verdict=="accept"
		elif id=="wrong_units":
			ok=ok and r.verdict=="reject" and not r.gates.world_bounds and not r.gates.volume and r.gates.base_triangles
		elif id=="backwards":
			ok=ok and r.verdict=="reject" and r.gates.world_bounds and r.gates.volume and not r.gates.chip_on_correct_edge and r.gates.base_triangles
	var report={"passed":ok,"engine":Engine.get_version_info().string,"platform":OS.get_name(),"units":"metres in Godot, measured world-space millimetres here","world_bounds_mm":[[0,0,-60],[120,40,0]],"tolerances":{"position_mm":MM_TOL,"absolute_volume_mm3":VOLUME_TOL},"scope":"Offline native Godot imported synthetic geometry. No Relay map, collision, game, export, human, or performance proof.","records":out}
	print("G02_RESULT=",JSON.stringify(report))
	quit(0 if ok else 1)
