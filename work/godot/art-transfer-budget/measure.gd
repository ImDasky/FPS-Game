extends SceneTree
const ASSET := "res://visual/relay_stock_architecture.glb"
var meshes := {}
var materials := {}
var textures := {}
var shadow_meshes := {}
var digest_to_paths := {}
var information := []
var physics := []
var errors := []
var lo := Vector3(INF, INF, INF)
var hi := Vector3(-INF, -INF, -INF)
var triangle_instances := 0
var material_bindings := 0

func _initialize() -> void:
	call_deferred("run")

func plain(v: Vector3) -> Array:
	return [v.x, v.y, v.z]

func digest(values: Variant) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(var_to_bytes(values))
	return h.finish().hex_encode()

func tex(t: Texture2D) -> String:
	if not textures.has(t.get_instance_id()):
		var img := t.get_image()
		var info := {"width":t.get_width(),"height":t.get_height(),"decoded_bytes":null,"mipmaps":null,"decoded_format":null}
		if img != null and not img.is_empty():
			if img.is_compressed() and img.decompress()!=OK:
				errors.append("texture decode failed")
			else:
				info.decoded_bytes = img.get_data().size()
				info.mipmaps = img.has_mipmaps()
				info.decoded_format = img.get_format()
		else:
			errors.append("texture cannot read image")
		textures[t.get_instance_id()] = info
	return digest(textures[t.get_instance_id()])

func mat(m: Material) -> String:
	if m == null:
		return ""
	var id := m.get_instance_id()
	if not materials.has(id):
		var state := [m.get_class(),m.resource_name]
		for p: Dictionary in m.get_property_list():
			if (int(p.usage) & PROPERTY_USAGE_STORAGE)==0 or String(p.name).begins_with("resource_") or p.name=="script":
				continue
			var v: Variant = m.get(p.name)
			if v is Texture2D:
				state.append([p.name,tex(v)])
			elif not v is Object:
				state.append([p.name,v])
		materials[id] = {"name":m.resource_name,"class":m.get_class(),"digest":digest(state)}
	return materials[id].digest

func payload_bytes(v: Variant) -> int:
	if v == null: return 0
	if v is PackedVector3Array: return v.size()*12
	if v is PackedVector2Array: return v.size()*8
	if v is PackedColorArray: return v.size()*16
	if v is PackedFloat32Array or v is PackedInt32Array: return v.size()*4
	if v is PackedByteArray: return v.size()
	errors.append("unexpected typed surface array")
	return 0

func shadow(sm: ArrayMesh) -> void:
	if sm == null or shadow_meshes.has(sm.get_instance_id()):
		return
	var bytes := 0
	var faces := 0
	for s in range(sm.get_surface_count()):
		var a := sm.surface_get_arrays(s)
		var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var ii: Variant = a[Mesh.ARRAY_INDEX]
		faces += int((p.size() if ii == null else ii.size())/3.0)
		for v in a: bytes += payload_bytes(v)
	shadow_meshes[sm.get_instance_id()] = {"surfaces":sm.get_surface_count(),"triangles":faces,"cpu_array_bytes":bytes}

func surface_budget(m: ArrayMesh) -> Dictionary:
	var rec := {"surfaces":0,"triangles":0,"vertices":0,"position_repeats_same_surface":0,
		"exact_render_vertex_repeats_same_surface":0,"indices":0,"cpu_array_bytes":0,
		"attribute_array_bytes":{},"material_bindings":0,"compressed_surfaces":0,"surface_digests":[]}
	for s in range(m.get_surface_count()):
		if m.surface_get_primitive_type(s)!=Mesh.PRIMITIVE_TRIANGLES:
			errors.append("non-triangle surface")
		var a := m.surface_get_arrays(s)
		var positions: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var tangents: PackedFloat32Array = a[Mesh.ARRAY_TANGENT]
		var ii: Variant = a[Mesh.ARRAY_INDEX]
		if normals.size()!=positions.size() or tangents.size()!=4*positions.size() or positions.is_empty():
			errors.append("missing position/normal/tangent channel")
			continue
		var count: int = positions.size() if ii == null else ii.size()
		if count%3!=0:
			errors.append("incomplete triangle")
		var unique_position := {}
		var unique_render_vertex := {}
		for vi in range(positions.size()):
			var pv := positions[vi]
			unique_position[pv] = true
			var ti := 4*vi
			unique_render_vertex[[pv,normals[vi],Vector4(tangents[ti],tangents[ti+1],tangents[ti+2],tangents[ti+3])]] = true
		rec.position_repeats_same_surface += positions.size()-unique_position.size()
		rec.exact_render_vertex_repeats_same_surface += positions.size()-unique_render_vertex.size()
		var seen := []
		for k in range(a.size()):
			var b := payload_bytes(a[k])
			if b:
				seen.append(k)
				rec.cpu_array_bytes += b
				rec.attribute_array_bytes[String.num_int64(k)] = rec.attribute_array_bytes.get(String.num_int64(k),0)+b
		# Guard full-vertex duplicate inference: this stock asset uses exactly position, normal and tangent.
		if seen != [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_INDEX]:
			errors.append("unexpected nonempty stock vertex attributes")
		var bind := m.surface_get_material(s)
		var mat_sha := mat(bind)
		if bind != null:
			rec.material_bindings += 1
		if (m.surface_get_format(s) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)!=0:
			rec.compressed_surfaces+=1
		rec.surface_digests.append(digest([a, mat_sha]))
		rec.surfaces += 1
		rec.triangles += int(count/3.0)
		rec.vertices += positions.size()
		rec.indices += 0 if ii == null else ii.size()
	return rec

func walk(n: Node, art: Node3D) -> void:
	var path := str(art.get_path_to(n))
	if n is CollisionObject3D or n is CollisionShape3D or n is CollisionPolygon3D or n is SoftBody3D or (n is CSGShape3D and n.use_collision):
		physics.append([path,n.get_class()])
	if n is MeshInstance3D:
		if not n.mesh is ArrayMesh:
			errors.append("non-ArrayMesh render node")
			return
		var m: ArrayMesh = n.mesh
		var id := m.get_instance_id()
		if not meshes.has(id):
			meshes[id]=surface_budget(m)
			var k := digest(meshes[id].surface_digests)
			if not digest_to_paths.has(k):
				digest_to_paths[k]=[]
			digest_to_paths[k].append(path)
		shadow(m.shadow_mesh)
		var b: Dictionary = meshes[id]
		triangle_instances+=b.triangles
		material_bindings+=b.material_bindings
		for si in range(m.get_surface_count()):
			var a := m.surface_get_arrays(si)
			var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ii: Variant = a[Mesh.ARRAY_INDEX]
			var count: int = p.size() if ii == null else ii.size()
			for i in range(count):
				var index: int = i if ii == null else ii[i]
				if index<0 or index>=p.size():
					errors.append("out-of-range surface index")
					continue
				var v: Vector3 = n.global_transform * p[index]
				if not v.is_finite():
					errors.append("non-finite vertex")
					continue
				lo=lo.min(v)
				hi=hi.max(v)
		information.append([path,b.surface_digests,digest(n.global_transform),n.is_visible_in_tree()])
	for c in n.get_children(true):
		walk(c,art)

func run() -> void:
	var arm := OS.get_cmdline_user_args()[0]
	var a := load(ASSET) as PackedScene
	if a == null:
		push_error("G48 could not open asset import")
		quit(1)
		return
	var root_node := Node3D.new()
	var art := a.instantiate() as Node3D
	root.add_child(root_node)
	root_node.add_child(art)
	if arm=="scale_10x":
		root_node.scale = Vector3(10,10,10)
	elif arm=="foreign_collider":
		var body := StaticBody3D.new()
		body.name="PlantedCollider_NOT_ART"
		art.add_child(body)
		var col := CollisionShape3D.new()
		col.name="PlantedShape"
		col.shape=BoxShape3D.new()
		body.add_child(col)
	elif arm!="control":
		push_error("Unknown G48 arm")
		quit(2)
		return
	walk(art,art)
	var groups := []
	for ids: Array in digest_to_paths.values():
		if ids.size()>1:
			groups.append(ids)
	var sum_counts := {"surfaces":0,"triangles":0,"vertices":0,"position_repeats_same_surface":0,
		"exact_render_vertex_repeats_same_surface":0,"indices":0,"cpu_array_bytes":0,"compressed_surfaces":0}
	var attributes := {}
	for q: Dictionary in meshes.values():
		for k in sum_counts: sum_counts[k]+=q[k]
		for k in q.attribute_array_bytes: attributes[k]=attributes.get(k,0)+q.attribute_array_bytes[k]
	var sm_counts := {"surfaces":0,"triangles":0,"cpu_array_bytes":0}
	for q: Dictionary in shadow_meshes.values():
		for k in sm_counts: sm_counts[k]+=q[k]
	var decode_bytes := 0
	for t: Dictionary in textures.values():
		if t.decoded_bytes != null:
			decode_bytes += int(t.decoded_bytes)
	print("G48_RESULT=",JSON.stringify({"arm":arm,"engine":Engine.get_version_info().string,
		"engine_commit":Engine.get_version_info().hash,"mesh_instances":information.size(),
		"unique_mesh_resources":meshes.size(),"material_bindings":material_bindings,
		"unique_material_resources":materials.size(),"texture_count":textures.size(),
		"decoded_texture_image_bytes":decode_bytes,"textures":textures.values(),
		"per_mesh_render_arrays_material_and_transform_sha256":digest(information),
		"exact_duplicate_mesh_groups_same_material":groups,"triangle_instances":triangle_instances,
		"mesh_arrays":sum_counts,"attribute_array_bytes_by_slot":attributes,
		"unique_shadow_mesh_resources":shadow_meshes.size(),"shadow_mesh_arrays":sm_counts,
		"world_min_m":plain(lo),"world_max_m":plain(hi),"physics_nodes":physics,"errors":errors}))
	root_node.free()
	quit(0 if errors.is_empty() else 1)
