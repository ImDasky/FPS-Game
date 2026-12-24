extends SceneTree
# Reads the native imported prefab; uses Godot physics rays as geometric controls.
# This script never claims a pixel, light intensity or a shadow measurement.
var failures: Array[String] = []
var observations := {}
func check(label: String, condition: bool, detail = null) -> void:
	if detail != null:
		observations[label] = detail
	if not condition:
		failures.append(label)

# Area of actual imported upward crown mounting faces that are coplanar with
# the ceiling receiver underside. This checks native vertices, not the recipe.
func seating(p: Node3D, receiver: MeshInstance3D) -> Array:
	var ceil_box: AABB = receiver.global_transform * receiver.mesh.get_aabb()
	var height = ceil_box.position.y
	var out: Array = []
	for part in p.get_node("FoldedShellAndLens").find_children("*Ceiling_Boss_and_Stem","MeshInstance3D",true,false):
		var box: AABB = part.global_transform * part.mesh.get_aabb()
		var plane_gap: float = height-box.end.y
		var seated_area := 0.0
		var normal_face_area := 0.0
		var crown_max_plane = box.end.y
		for s in part.mesh.get_surface_count():
			var data = part.mesh.surface_get_arrays(s)
			var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
			var index: PackedInt32Array = data[Mesh.ARRAY_INDEX]
			var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
			var count = index.size() if index.size()>0 else vertices.size()
			for a in range(0,count,3):
				var i0 = index[a] if index.size()>0 else a
				var i1 = index[a+1] if index.size()>0 else a+1
				var i2 = index[a+2] if index.size()>0 else a+2
				var v0: Vector3 = part.global_transform * vertices[i0]
				var v1: Vector3 = part.global_transform * vertices[i1]
				var v2: Vector3 = part.global_transform * vertices[i2]
				if minf(minf((part.global_basis * normals[i0]).y, (part.global_basis * normals[i1]).y),(part.global_basis * normals[i2]).y)<0.999:
					continue
				if maxf(maxf(abs(v0.y-crown_max_plane),abs(v1.y-crown_max_plane)),abs(v2.y-crown_max_plane))>0.0001:
					continue
				var area = (v1-v0).cross(v2-v0).length() * .5
				normal_face_area += area
				var inside = minf(minf(v0.x,v1.x),v2.x)>ceil_box.position.x and maxf(maxf(v0.x,v1.x),v2.x)<ceil_box.end.x and minf(minf(v0.z,v1.z),v2.z)>ceil_box.position.z and maxf(maxf(v0.z,v1.z),v2.z)<ceil_box.end.z
				if inside and abs(plane_gap)<.0001:
					seated_area += area
		out.append({"part":str(part.name),"signed_gap_mm":plane_gap*1000,"crown_positive_area_mm2":normal_face_area*1000000,"coplanar_actual_contact_mm2":seated_area*1000000})
	return out

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var fixture_prefab = load("res://inspection/receiver.tscn")
	var light_prefab = load("res://O-ILIGHT-001.tscn")
	if fixture_prefab == null or light_prefab == null:
		printerr("FAIL: a PackedScene did not load")
		quit(1)
		return
	var room: Node3D = fixture_prefab.instantiate()
	root.add_child(room)
	var p: Node3D = room.get_node("CeilingMount")
	var lights = [p.get_node("NearEmitter"), p.get_node("FarEmitter")]
	var spare: Node3D = light_prefab.instantiate()
	check("prefabs_native_and_independent", lights[0] is SpotLight3D and spare.get_node("NearEmitter") != lights[0] and not spare.get_node("NearEmitter").is_inside_tree())
	spare.get_node("NearEmitter").light_energy = 0.01
	check("independent_instance_mutation", is_equal_approx(lights[0].light_energy,1.14))
	spare.free()
	check("light_count",p.find_children("*","Light3D",true,false).size() == 2)
	check("no_collision_or_global_environment",p.find_children("*","CollisionObject3D",true,false).size() == 0 and p.find_children("*","WorldEnvironment",true,false).size() == 0)
	var expect_env = room.get_node("NeutralInspectionAmbient").environment
	var material_names := {}
	var total_tris = 0
	var mesh_nodes = p.get_node("FoldedShellAndLens").find_children("*","MeshInstance3D",true,false)
	var box: AABB
	var first = true
	for node in mesh_nodes:
		var mesh: Mesh = node.mesh
		var rel: Transform3D = p.global_transform.affine_inverse() * node.global_transform
		var bounds: AABB = rel * mesh.get_aabb()
		if first:
			box = bounds
			first = false
		else:
			box = box.merge(bounds)
		for s in mesh.get_surface_count():
			var arr: Array = mesh.surface_get_arrays(s)
			var indices: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			var positions: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			total_tris += int((indices.size() if indices.size() > 0 else positions.size())/3.0)
			var m = node.get_active_material(s)
			check("surface_%s_%s" % [node.name,s],m != null and (arr[Mesh.ARRAY_NORMAL] as PackedVector3Array).size()==positions.size() and (arr[Mesh.ARRAY_TEX_UV] as PackedVector2Array).size()==positions.size())
			if m:
				material_names[m.resource_name]=true
	check("native_geometry_parts",mesh_nodes.size()==11,mesh_nodes.size())
	check("native_imported_geometry_triangles",total_tris==1404,total_tris)
	check("native_material_names",material_names.size()==5,material_names.keys())
	check("native_bounds_mm",abs(box.size.x-.922)<.001 and abs(box.size.y-.28348)<.0001 and abs(box.end.y)<.0001 and abs(box.size.z-.166)<.001,[box.position.x*1000,box.position.y*1000,box.position.z*1000,box.size.x*1000,box.size.y*1000,box.size.z*1000])
	var ceiling: MeshInstance3D = room.get_node("CeilingSeat")
	var seated = seating(p,ceiling)
	p.position.y-=.005
	var floated = seating(p,ceiling)
	p.position.y+=.010
	var penetrating = seating(p,ceiling)
	p.position.y-=.005
	var restored = seating(p,ceiling)
	var seat_pass = seated.size()==2 and floated.size()==2 and penetrating.size()==2 and restored.size()==2
	if seat_pass:
		for i in range(2):
			seat_pass = seat_pass and abs(seated[i].signed_gap_mm)<.1 and abs(restored[i].signed_gap_mm)<.1
			seat_pass = seat_pass and abs(seated[i].coplanar_actual_contact_mm2-1242.3314)<.3 and abs(restored[i].coplanar_actual_contact_mm2-1242.3314)<.3
			seat_pass = seat_pass and abs(floated[i].signed_gap_mm-5.)<.1 and is_zero_approx(floated[i].coplanar_actual_contact_mm2)
			seat_pass = seat_pass and abs(penetrating[i].signed_gap_mm+5.)<.1 and is_zero_approx(penetrating[i].coplanar_actual_contact_mm2)
	check("actual_native_both_mounted_contact_faces",seat_pass,{"seated":seated,"floated_5mm":floated,"penetrating_5mm":penetrating,"restored":restored})
	var eye: Camera3D = room.get_node("Eye155")
	check("eye_height_m",is_equal_approx(eye.global_position.y,1.55),eye.global_position.y)
	var target = Vector3(0,.86,.39)
	var wrong_side = Vector3(0,2.64,-1.9)
	var distant = Vector3(0,.86,6)
	for lamp in lights:
		var fwd: Vector3 = -lamp.global_basis.z
		var v: Vector3 = target - lamp.global_position
		var target_angle = rad_to_deg(fwd.angle_to(v))
		var color: Color = lamp.light_color
		check(lamp.name+"_range",is_equal_approx(lamp.spot_range,4.0),lamp.spot_range)
		check(lamp.name+"_halfcone",is_equal_approx(lamp.spot_angle,46.0),lamp.spot_angle)
		check(lamp.name+"_color",color.is_equal_approx(Color(1,.928,.834,1)),[color.r,color.g,color.b])
		check(lamp.name+"_local_and_shadow",lamp.shadow_enabled and lamp.distance_fade_enabled and lamp.light_energy>0 and lamp.spot_attenuation>0 and lamp.distance_fade_shadow<lamp.distance_fade_begin)
		check(lamp.name+"_axis_receiver_deg",target_angle<10 and v.length()<lamp.spot_range,target_angle)
		check(lamp.name+"_above_and_wrongface_negative",rad_to_deg(fwd.angle_to(wrong_side-lamp.global_position)) > lamp.spot_angle,rad_to_deg(fwd.angle_to(wrong_side-lamp.global_position)))
		check(lamp.name+"_far_negative",lamp.global_position.distance_to(distant)>lamp.spot_range)
	await physics_frame
	await physics_frame
	var mask: StaticBody3D = room.get_node("OccluderControl")
	var space = room.get_world_3d().direct_space_state
	var q0 = PhysicsRayQueryParameters3D.create(lights[0].global_position,target)
	var q1 = PhysicsRayQueryParameters3D.create(lights[1].global_position,target)
	var open0 = space.intersect_ray(q0).is_empty() and space.intersect_ray(q1).is_empty()
	mask.global_position.x = 0
	await physics_frame
	await physics_frame
	var hit0 = space.intersect_ray(q0); var hit1 = space.intersect_ray(q1)
	var blocked = hit0.get("collider")==mask and hit1.get("collider")==mask
	mask.global_position.x = 3
	await physics_frame
	await physics_frame
	check("open_blocked_restored_two_ray_pairs",open0 and blocked and space.intersect_ray(q0).is_empty() and space.intersect_ray(q1).is_empty(),{"without_baffle":open0,"with_baffle_both_hit":blocked,"baffle_moved_again":space.intersect_ray(q0).is_empty() and space.intersect_ray(q1).is_empty()})
	room.get_node("CeilingMount/NearEmitter").visible=false
	room.get_node("CeilingMount/FarEmitter").visible=false
	check("on_off_control_does_not_change_environment",room.get_node("NeutralInspectionAmbient").environment==expect_env and not lights[0].is_visible_in_tree() and not lights[1].is_visible_in_tree())
	var result={"asset_id":"O-ILIGHT-001","engine":Engine.get_version_info()["string"],"display_driver":DisplayServer.get_name(),"scope":"Detached GL Compatibility configuration; actual native import, scene, coplanar top-face seat area, signed gaps, 5mm float/penetration controls, cone memberships and collision-line controls; no GPU radiometry, rendered pixels, game map or frame-time measurement.","observations":observations,"failures":failures,"passed":failures.is_empty()}
	var s=JSON.stringify(result,"  ")
	var dest=OS.get_environment("PENDANT_RESULT")
	if dest!="":
		var handle=FileAccess.open(dest,FileAccess.WRITE)
		if handle: handle.store_string(s+"\n"); handle.close()
	print(s)
	room.queue_free()
	quit(0 if failures.is_empty() else 1)
