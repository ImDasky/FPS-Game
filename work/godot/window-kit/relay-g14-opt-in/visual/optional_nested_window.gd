extends RefCounted
## Exact opt-in: replace one part of the existing G14 graphite batch, in place.
## Do not preload or call from the default scene. A rejected install is non-mutating.

const Contract := preload("res://visual/g84_geometry_contract.gd")
const RECEIVER := "StockArchitecture/StockFacade/Facade_007"
const PORT := "res://visual/relay_nested_window.glb"
const LO := Vector3(4.281,1.380,-.119) - Vector3.ONE * .000003
const HI := Vector3(4.379,2.416,.257) + Vector3.ONE * .000003
const ORIGINAL_TRIANGLES := 864
const CUT_TRIANGLES := 108
const SIBLING_TRIANGLES := 756
const FINAL_TRIANGLES := 1020

class Swap:
	extends RefCounted
	var receiver_ref: WeakRef
	var stock: ArrayMesh
	var installed: ArrayMesh

	func restore() -> bool:
		if receiver_ref == null or stock == null or installed == null:
			return false
		var target := receiver_ref.get_ref() as MeshInstance3D
		# A later caller owns its own edits. Never overwrite them during rollback.
		if target == null or target.mesh != installed:
			return false
		target.mesh = stock
		receiver_ref = null
		stock = null
		installed = null
		return true

static func install(relay: Node3D) -> Swap:
	var receiver := exact_receiver(relay)
	if receiver == null:
		return null
	var old := receiver.mesh as ArrayMesh
	var stock_arrays := read_arrays(old)
	if stock_arrays.is_empty() or signature(stock_arrays) != Contract.STOCK_SHA or signature(stock_arrays,PackedInt32Array(),true) != Contract.STOCK_WINDING_SHA:
		return null
	var plain := old.surface_get_material(0) as StandardMaterial3D
	if not graphite(plain):
		return null
	var selected := triangle_partition(stock_arrays)
	if selected.cut.size() != CUT_TRIANGLES * 3 or selected.keep.size() != SIBLING_TRIANGLES * 3:
		return null
	if signature(stock_arrays,selected.cut) != Contract.OLD_TARGET_SHA 			or signature(stock_arrays,selected.keep) != Contract.SIBLINGS_SHA:
		return null
	var parts := candidate_arrays(plain)
	if parts.is_empty():
		return null
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var tangents := PackedFloat32Array()
	var indices := PackedInt32Array()
	var groups: Array = [{"arrays":stock_arrays,"indices":selected.keep}]
	for arrays: Array in parts:
		groups.append({"arrays":arrays,"indices":arrays[Mesh.ARRAY_INDEX]})
	for group: Dictionary in groups:
		var vertices: PackedVector3Array = group.arrays[Mesh.ARRAY_VERTEX]
		var direction: PackedVector3Array = group.arrays[Mesh.ARRAY_NORMAL]
		var tangent: PackedFloat32Array = group.arrays[Mesh.ARRAY_TANGENT]
		var rewritten: Dictionary[int,int] = {}
		for old_index: int in group.indices:
			if not rewritten.has(old_index):
				rewritten[old_index] = verts.size()
				verts.append(vertices[old_index])
				normals.append(direction[old_index])
				for component in 4:
					tangents.append(tangent[4*old_index+component])
			indices.append(rewritten[old_index])
	var combined: Array = []
	combined.resize(Mesh.ARRAY_MAX)
	combined[Mesh.ARRAY_VERTEX] = verts
	combined[Mesh.ARRAY_NORMAL] = normals
	combined[Mesh.ARRAY_TANGENT] = tangents
	combined[Mesh.ARRAY_INDEX] = indices
	if indices.size() != FINAL_TRIANGLES * 3 or signature(combined) != Contract.ASSEMBLY_SHA \
			or signature(combined,PackedInt32Array(),true) != Contract.ASSEMBLY_WINDING_SHA:
		return null
	var replacement := ArrayMesh.new()
	replacement.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,combined)
	replacement.surface_set_material(0,plain)
	replacement.resource_name = "Relay 05 optional backed window · G84"
	var retest := read_arrays(replacement)
	if retest.is_empty() or signature(retest) != Contract.ASSEMBLY_SHA or replacement.get_aabb() != old.get_aabb() \
			or signature(retest,PackedInt32Array(),true) != Contract.ASSEMBLY_WINDING_SHA:
		return null
	var handle := Swap.new()
	handle.receiver_ref = weakref(receiver)
	handle.stock = old
	handle.installed = replacement
	# Only now, and only this one property. Candidate instances never enter the tree.
	receiver.mesh = replacement
	return handle

static func exact_receiver(relay: Node3D) -> MeshInstance3D:
	if not is_instance_valid(relay) or not relay.is_inside_tree() or relay.global_transform != Transform3D.IDENTITY:
		return null
	var a := relay.get_node_or_null("StockArchitecture") as Node3D
	var b := relay.get_node_or_null("StockArchitecture/StockFacade") as Node3D
	var r := relay.get_node_or_null(RECEIVER) as MeshInstance3D
	if a == null or b == null or r == null or not r.is_visible_in_tree():
		return null
	if a.transform != Transform3D.IDENTITY or b.transform != Transform3D.IDENTITY 			or r.transform != Transform3D.IDENTITY or r.global_transform != Transform3D.IDENTITY:
		return null
	if r.get_script() != null or r.mesh is not ArrayMesh or r.mesh.get_surface_count() != 1 			or r.material_override != null or r.material_overlay != null or r.get_surface_override_material(0) != null:
		return null
	if relay.get_node_or_null("Shell") is not StaticBody3D:
		return null
	var anchor := {
		"StartLeft": Vector3(-.6,0,9), "StartCenter": Vector3(0,0,9), "StartRight": Vector3(.6,0,9),
		"EndLeft": Vector3(-.6,0,-3.1), "EndCenter": Vector3(0,0,-3.1), "EndRight": Vector3(.6,0,-3.1)
	}
	for key: String in anchor:
		var marker := relay.get_node_or_null(NodePath("Markers/"+key)) as Marker3D
		if marker == null or marker.position != anchor[key] or marker.basis != Basis.IDENTITY:
			return null
	return r

static func read_arrays(m: ArrayMesh) -> Array:
	if m == null or m.get_surface_count() != 1 or m.surface_get_primitive_type(0) != Mesh.PRIMITIVE_TRIANGLES 			or (m.surface_get_format(0) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES) != 0:
		return []
	var arrays := m.surface_get_arrays(0)
	if arrays.size() != Mesh.ARRAY_MAX or not arrays[Mesh.ARRAY_VERTEX] is PackedVector3Array 			or not arrays[Mesh.ARRAY_NORMAL] is PackedVector3Array or not arrays[Mesh.ARRAY_INDEX] is PackedInt32Array:
		return []
	for slot in [Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,
			Mesh.ARRAY_CUSTOM0,Mesh.ARRAY_CUSTOM1,Mesh.ARRAY_CUSTOM2,Mesh.ARRAY_CUSTOM3,Mesh.ARRAY_BONES,Mesh.ARRAY_WEIGHTS]:
		if arrays[slot] != null and not arrays[slot].is_empty():
			return []
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	if not arrays[Mesh.ARRAY_TANGENT] is PackedFloat32Array:
		return []
	var tangents: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT]
	if tangents.size() != 4 * verts.size():
		return []
	for v in tangents:
		if not is_finite(v):
			return []
	if verts.is_empty() or verts.size() != normals.size() or indices.is_empty() or indices.size() % 3 != 0:
		return []
	for i in indices:
		if i < 0 or i >= verts.size():
			return []
	for i in verts.size():
		if not verts[i].is_finite() or not normals[i].is_finite() or absf(normals[i].length_squared()-1.0) > .001:
			return []
	return arrays

static func point_id(p: Vector3) -> String:
	# Addition normalizes signed zero, not any nonzero vertex bit.
	return PackedVector3Array([Vector3(p.x+0.0,p.y+0.0,p.z+0.0)]).to_byte_array().hex_encode()

static func signature(arrays: Array, which: PackedInt32Array = PackedInt32Array(), oriented: bool = false) -> String:
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = which if not which.is_empty() else arrays[Mesh.ARRAY_INDEX]
	var result := PackedStringArray()
	for j in range(0,ix.size(),3):
		var a := point_id(vertices[ix[j]])
		var b := point_id(vertices[ix[j+1]])
		var c := point_id(vertices[ix[j+2]])
		if oriented:
			var rotations := PackedStringArray([a+"|"+b+"|"+c,b+"|"+c+"|"+a,c+"|"+a+"|"+b])
			rotations.sort()
			result.append(rotations[0])
		else:
			var trio := PackedStringArray([a,b,c])
			trio.sort()
			result.append("|".join(trio))
	result.sort()
	return "\n".join(result).sha256_text()

static func in_bounds(p: Vector3) -> bool:
	return p.x >= LO.x and p.y >= LO.y and p.z >= LO.z and p.x <= HI.x and p.y <= HI.y and p.z <= HI.z

static func triangle_partition(arrays: Array) -> Dictionary:
	var vs: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var cut := PackedInt32Array()
	var keep := PackedInt32Array()
	for i in range(0,ix.size(),3):
		if in_bounds(vs[ix[i]]) and in_bounds(vs[ix[i+1]]) and in_bounds(vs[ix[i+2]]):
			cut.append(ix[i]);cut.append(ix[i+1]);cut.append(ix[i+2])
		else:
			keep.append(ix[i]);keep.append(ix[i+1]);keep.append(ix[i+2])
	return {"cut":cut,"keep":keep}

static func graphite(m: StandardMaterial3D) -> bool:
	return m != null and m.resource_name == &"Forge_Graphite" and m.albedo_color.a == 1.0 		and is_equal_approx(m.roughness,.47) and is_equal_approx(m.metallic,.46) 		and m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED 		and m.albedo_texture == null and m.roughness_texture == null and m.metallic_texture == null and m.normal_texture == null

static func candidate_arrays(material: StandardMaterial3D) -> Array:
	var scene := ResourceLoader.load(PORT,"PackedScene") as PackedScene
	if scene == null:
		return []
	var detached := scene.instantiate() as Node3D
	if detached == null:
		return []
	var result := _detached_geometry(detached,material)
	detached.free()
	return result

static func _detached_geometry(root: Node3D, material: StandardMaterial3D) -> Array:
	if root.get_class() != "Node3D" or root.get_script() != null or root.get_child_count() != 3 			or root.transform != Transform3D.IDENTITY:
		return []
	var result: Array = []
	for name: String in ["G84Carrier","G84Casing","G84Liner"]:
		var leaf := root.get_node_or_null(NodePath(name)) as MeshInstance3D
		if leaf == null or leaf.get_script() != null or leaf.get_child_count() != 0 				or leaf.transform != Transform3D.IDENTITY or leaf.mesh is not ArrayMesh:
			return []
		var arrays := read_arrays(leaf.mesh as ArrayMesh)
		if arrays.is_empty():
			return []
		var mat := leaf.mesh.surface_get_material(0) as StandardMaterial3D
		if not graphite(mat) or mat.albedo_color != material.albedo_color 				or mat.roughness != material.roughness or mat.metallic != material.metallic:
			return []
		var expect: Dictionary = Contract.PARTS[name]
		if arrays[Mesh.ARRAY_INDEX].size() != int(expect.triangles) * 3 or signature(arrays) != expect.positions_sha256 \
				or signature(arrays,PackedInt32Array(),true) != expect.native_clockwise_sha256:
			return []
		for p: Vector3 in arrays[Mesh.ARRAY_VERTEX]:
			if not in_bounds(p):
				return []
		result.append(arrays)
	return result
