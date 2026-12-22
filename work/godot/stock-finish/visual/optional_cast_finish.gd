extends RefCounted
## Replace only the stock G14 visual batch's surfaces; no collision node, transform, marker or adjacent asset edits.
const BASE_PATH := "StockArchitecture/StockFacade/Facade_004"
const PORT_PATH := "res://visual/relay_cast_panel.glb"
const PAINTED := &"Relay05_Stock_Cast_ProceduralBake"
const PLAIN := &"Forge_Cast_aggregate"
const BATCH_TRIANGLES := 1404

static func install(relay: Node3D) -> bool:
	var receiver := relay.get_node_or_null(BASE_PATH) as MeshInstance3D
	if receiver == null or receiver.mesh == null or receiver.mesh.get_surface_count() != 1:
		return false
	var plain := receiver.mesh.surface_get_material(0) as StandardMaterial3D
	if plain == null or plain.resource_name != PLAIN:
		return false
	var packed := ResourceLoader.load(PORT_PATH, "PackedScene") as PackedScene
	if packed == null:
		return false
	var inst := packed.instantiate() as Node3D
	if inst == null:
		return false
	var made: Mesh
	if inst is MeshInstance3D and inst.get_child_count() == 0:
		made = (inst as MeshInstance3D).mesh
	elif inst.get_child_count() == 1:
		var sub := inst.get_child(0) as MeshInstance3D
		if sub != null and sub.get_child_count() == 0 and sub.transform == Transform3D.IDENTITY:
			made = sub.mesh
	inst.free()
	if made == null or made.get_surface_count() != 2:
		return false
	var orig := signature(receiver.mesh)
	var port := signature(made)
	if orig.size() != BATCH_TRIANGLES or orig != port:
		return false
	if not check_materials(made,plain):
		return false
	receiver.mesh = made
	return true

static func signature(mesh: Mesh) -> PackedStringArray:
	var tags := PackedStringArray()
	for s in range(mesh.get_surface_count()):
		if mesh.surface_get_format(s) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES != 0:
			return PackedStringArray()
		if mesh.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
			return PackedStringArray()
		var data: Array = mesh.surface_get_arrays(s)
		var vs: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = data[Mesh.ARRAY_INDEX]
		var n := ix.size() if not ix.is_empty() else vs.size()
		if n <= 0 or n % 3 != 0:
			return PackedStringArray()
		for i in range(0,n,3):
			var a := _point(vs[ix[i] if not ix.is_empty() else i])
			var b := _point(vs[ix[i+1] if not ix.is_empty() else i+1])
			var c := _point(vs[ix[i+2] if not ix.is_empty() else i+2])
			var cyc := PackedStringArray([a+"|"+b+"|"+c,b+"|"+c+"|"+a,c+"|"+a+"|"+b])
			cyc.sort()
			tags.append(cyc[0])
	tags.sort()
	return tags

static func _point(p: Vector3) -> String:
	return "%.8f,%.8f,%.8f" % [p.x,p.y,p.z]

static func check_materials(mesh: Mesh, original_plain: StandardMaterial3D) -> bool:
	var baked_surfaces := 0
	var background_surfaces := 0
	for s in range(mesh.get_surface_count()):
		var mat := mesh.surface_get_material(s) as StandardMaterial3D
		if mat == null:
			return false
		if mat.resource_name == PAINTED:
			if mat.albedo_texture == null or mat.roughness_texture == null or mat.normal_texture == null or not mat.normal_enabled:
				return false
			if mat.metallic != 0.0:
				return false
			# The new PBR binds only to the existing connected panel in the exact G14 object frame.
			var data: Array = mesh.surface_get_arrays(s)
			var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
			var lo := Vector3(1.423,.8885,-.0195)-Vector3.ONE*.000002
			var hi := Vector3(2.737,1.7665,.1115)+Vector3.ONE*.000002
			for v in vertices:
				if v.x < lo.x or v.y < lo.y or v.z < lo.z or v.x > hi.x or v.y > hi.y or v.z > hi.z:
					return false
			baked_surfaces += 1
		elif mat.resource_name == PLAIN:
			if mat.albedo_color != original_plain.albedo_color or not is_equal_approx(mat.roughness,original_plain.roughness) \
				or not is_equal_approx(mat.metallic,original_plain.metallic) or mat.albedo_texture != null:
				return false
			background_surfaces += 1
		else:
			return false
	return baked_surfaces == 1 and background_surfaces == 1
