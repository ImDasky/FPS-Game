extends SceneTree
## Read the instantiated, native Godot mesh, not accessor metadata.
const DIRECTIONS := [Vector3(1, .21, .13), Vector3(-.43, .83, .51),
	Vector3(.31, -.67, .62), Vector3(.52, .10, -.87)]
const ASSET := "res://asset.glb"
func _initialize() -> void:
	call_deferred("run")

func row(v: Vector3) -> Array:
	return [v.x,v.y,v.z]

func measure(node: MeshInstance3D, label: String) -> Dictionary:
	if node.mesh == null:
		return {"node":label,"error":"mesh missing"}
	var faces := node.mesh.get_faces()
	if faces.size()==0 or faces.size()%3!=0:
		return {"node":label,"error":"triangle faces missing"}
	var low := Vector3(INF,INF,INF)
	var high := Vector3(-INF,-INF,-INF)
	var pmin := [INF,INF,INF,INF]
	var pmax := [-INF,-INF,-INF,-INF]
	for local: Vector3 in faces:
		var p := node.global_transform * local
		if not p.is_finite():
			return {"node":label,"error":"non-finite world coordinate"}
		low = low.min(p)
		high = high.max(p)
		for j in range(DIRECTIONS.size()):
			var d: float = p.dot(DIRECTIONS[j])
			pmin[j] = minf(pmin[j],d)
			pmax[j] = maxf(pmax[j],d)
	var extrema: Array = []
	for j in range(DIRECTIONS.size()):
		extrema.append([pmin[j],pmax[j]])
	var compressed := 0
	for i in range(node.mesh.get_surface_count()):
		if node.mesh is ArrayMesh and (node.mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES) != 0:
			compressed += 1
	return {"node":label,"origin_m":row(node.global_position),"min_m":row(low),"max_m":row(high),
		"supports_m":extrema, "triangles":faces.size()/3, "surface_count":node.mesh.get_surface_count(),
		"compressed_surfaces":compressed,"visible":node.is_visible_in_tree()}

func is_physics_part(n: Node) -> bool:
	return n is CollisionObject3D or n is CollisionShape3D or n is CollisionPolygon3D or n is SoftBody3D or (n is CSGShape3D and n.use_collision)

func walk(n: Node, vis_root: Node3D, meshes: Array, coll: Array, anchors: Dictionary) -> void:
	var label := str(vis_root.get_path_to(n))
	if is_physics_part(n):
		coll.append({"node":label,"type":n.get_class()})
	if n is Node3D:
		anchors[label] = row(n.global_position)
	if n is MeshInstance3D:
		meshes.append(measure(n,label))
	for c in n.get_children(true):
		walk(c,vis_root,meshes,coll,anchors)

func run() -> void:
	var user := OS.get_cmdline_user_args()
	var mode := user[0] if user.size()==1 else ""
	if not ["intact","mirror_z","foreign_body"].has(mode):
		push_error("G17 unknown fixture arm")
		quit(2)
		return
	var art := load(ASSET) as PackedScene
	if art==null:
		push_error("G17 missing imported visual PackedScene")
		quit(2)
		return
	var v := art.instantiate() as Node3D
	if v==null:
		push_error("G17 expected Node3D root")
		quit(2)
		return
	var holder := Node3D.new()
	root.add_child(holder)
	holder.add_child(v)
	var meshes: Array = []
	var coll: Array = []
	var anchors := {}
	walk(v,v,meshes,coll,anchors)
	if mode=="mirror_z":
		var near := INF
		var far := -INF
		for m: Dictionary in meshes:
			if m.has("min_m"):
				near = minf(near,m.min_m[2])
				far = maxf(far,m.max_m[2])
		if is_finite(near) and is_finite(far):
			# Preserve aggregate AABB and count while defeating asymmetric placement.
			holder.transform = Transform3D(Basis(Vector3.RIGHT,Vector3.UP,Vector3.FORWARD),Vector3(0,0,near+far))
	elif mode=="foreign_body":
		var body := StaticBody3D.new()
		body.name = "PlantedCollider_NOT_ART"
		v.add_child(body)
		var collider := CollisionShape3D.new()
		collider.shape = BoxShape3D.new()
		body.add_child(collider)
	if mode!="intact":
		meshes.clear()
		coll.clear()
		anchors.clear()
		walk(v,v,meshes,coll,anchors)
	print("G17_RESULT=",JSON.stringify({"arm":mode,"engine":Engine.get_version_info().string,
		"meshes":meshes,"physics_nodes":coll,"node_origins_m":anchors}))
	holder.free()
	quit(0)
