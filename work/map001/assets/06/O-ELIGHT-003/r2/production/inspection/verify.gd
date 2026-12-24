extends SceneTree
var fail: Array[String] = []
var observations := {}
func check(label: String, ok: bool, v = null) -> void:
	if not ok:
		fail.append(label)
	if v != null:
		observations[label]=v
func _initialize() -> void:
	call_deferred("_run")
func seat(p: Node3D, wall: MeshInstance3D, gasket: MeshInstance3D) -> Dictionary:
	var wallbox: AABB = wall.global_transform * wall.mesh.get_aabb()
	var mountbox: AABB = gasket.global_transform * gasket.mesh.get_aabb()
	var gap = mountbox.position.z-wallbox.end.z
	var area := 0.0
	var projected := 0.0
	for s in gasket.mesh.get_surface_count():
		var a: Array = gasket.mesh.surface_get_arrays(s)
		var pos: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var ns: PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var ix: PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var n: int = ix.size() if ix.size()>0 else pos.size()
		for k in range(0,n,3):
			var i=ix[k] if ix.size()>0 else k
			var j=ix[k+1] if ix.size()>0 else k+1
			var l=ix[k+2] if ix.size()>0 else k+2
			var points=[gasket.global_transform * pos[i], gasket.global_transform * pos[j],gasket.global_transform * pos[l]]
			if maxf(maxf(abs(points[0].z-mountbox.position.z),abs(points[1].z-mountbox.position.z)),abs(points[2].z-mountbox.position.z))>.0001:
				continue
			if maxf(maxf(ns[i].z,ns[j].z),ns[l].z)>-.999:
				continue
			var ar=(points[1]-points[0]).cross(points[2]-points[0]).length()*.5
			projected+=ar
			if abs(gap)<.0001 and points.all(func(v):return v.x>wallbox.position.x and v.x<wallbox.end.x and v.y>wallbox.position.y and v.y<wallbox.end.y):
				area+=ar
	return {"wall_seat_gap_mm":gap*1000,"coplanar_contact_mm2":area*1000000,"rear_faces_area_mm2":projected*1000000}
func _run() -> void:
	var packed: PackedScene=load("res://inspection/receiver.tscn")
	if packed==null:
		printerr("Inspection scene could not load")
		quit(1)
		return
	var room: Node3D=packed.instantiate()
	root.add_child(room)
	var p:Node3D=room.get_node("MountedFixture")
	var wall:MeshInstance3D=room.get_node("BackingWall")
	var shapes:Node3D=p.get_node("MoldedBodyAndOptic")
	var gasket:MeshInstance3D=shapes.get_node("Part_01_Wall_Seat_Seal")
	var spot:SpotLight3D=p.get_node("SidewalkWash")
	var spare:Node3D=load("res://O-ELIGHT-003.tscn").instantiate()
	spare.get_node("SidewalkWash").light_energy=.0
	check("independent_native_lights",is_equal_approx(spot.light_energy,1.85) and p.find_children("*","Light3D",true,false).size()==1)
	spare.free()
	check("no_worldenvironment_collision_or_scripts",p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","WorldEnvironment",true,false).is_empty() and p.get_script()==null)
	var mesh_parts=p.find_children("*","MeshInstance3D",true,false)
	var tri=0
	var mat_names={}
	var merged: AABB
	var first=true
	for o in mesh_parts:
		var rel=p.global_transform.affine_inverse()*o.global_transform
		if first:
			merged=rel*o.mesh.get_aabb()
			first=false
		else:
			merged=merged.merge(rel*o.mesh.get_aabb())
		for s in o.mesh.get_surface_count():
			var a=o.mesh.surface_get_arrays(s)
			var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
			tri+=int((indices.size() if indices.size()>0 else positions.size())/3.)
			var m=o.get_active_material(s)
			check("material_and_uvnormal_"+str(o.name),m!=null and normal.size()==positions.size() and (a[Mesh.ARRAY_TEX_UV] as PackedVector2Array).size()==positions.size())
			if m: mat_names[m.resource_name]=true
	check("8_original_components_5_material_assignments",mesh_parts.size()==8 and mat_names.size()==5,{"mesh_parts":mesh_parts.size(),"materials":mat_names.keys()})
	check("triangle_count",tri==5012,tri)
	check("mount_bounds_mm",abs(merged.position.z)<.0001 and abs(merged.size.x-.308)<.0001 and abs(merged.size.y-.25549160)<.0001 and abs(merged.size.z-.575)<.0001,[merged.position.x*1000,merged.position.y*1000,merged.position.z*1000,merged.size.x*1000,merged.size.y*1000,merged.size.z*1000])
	var hood: MeshInstance3D=shapes.get_node("Part_05_Spun_Rolled_Rim_Outer_Hood")
	var hood_bounds = hood.global_transform * hood.mesh.get_aabb()
	check("source_below_actual_rolled_shade_rim",spot.global_position.y<hood_bounds.position.y-.004,{"clearance_mm":(hood_bounds.position.y-spot.global_position.y)*1000})
	var a=seat(p,wall,gasket)
	p.position.z+=.005
	var b=seat(p,wall,gasket)
	p.position.z-=.010
	var c=seat(p,wall,gasket)
	p.position.z+=.005
	var d=seat(p,wall,gasket)
	check("assembled_wall_seat_5mm_negatives_restore",abs(a.wall_seat_gap_mm)<.1 and abs(d.wall_seat_gap_mm)<.1 and a.coplanar_contact_mm2>12300 and d.coplanar_contact_mm2>12300 and abs(b.wall_seat_gap_mm-5)<.1 and abs(c.wall_seat_gap_mm+5)<.1 and b.coplanar_contact_mm2==0 and c.coplanar_contact_mm2==0,{"seated":a,"floated":b,"penetrating":c,"restored":d})
	await physics_frame
	await physics_frame
	var target=Vector3(0,.05,.97)
	var v=target-spot.global_position
	var f=-spot.global_basis.z
	var angle=rad_to_deg(f.angle_to(v))
	check("landing_axis_range",angle<3 and v.length()<spot.spot_range,{"angle_deg":angle,"distance_m":v.length()})
	check("rear_upper_and_far_negatives",rad_to_deg(f.angle_to(Vector3(0,3.6,-.5)-spot.global_position))>spot.spot_angle and spot.global_position.distance_to(Vector3(0,.05,7))>spot.spot_range)
	check("light_local_shadowed_distance_fades",spot.shadow_enabled and spot.distance_fade_enabled and spot.distance_fade_shadow<spot.distance_fade_begin and is_equal_approx(spot.spot_range,5.2) and is_equal_approx(spot.spot_angle,42) and spot.light_color.is_equal_approx(Color(1,.939,.824,1.0)))
	var block:StaticBody3D=room.get_node("BaffleControl")
	var space=room.get_world_3d().direct_space_state
	var q=PhysicsRayQueryParameters3D.create(spot.global_position,target)
	var clear_before=space.intersect_ray(q).is_empty()
	block.global_position=Vector3(0,1.35,.73)
	await physics_frame
	await physics_frame
	var hit=space.intersect_ray(q).get("collider")==block
	block.global_position.x=3
	await physics_frame
	await physics_frame
	var clear_after=space.intersect_ray(q).is_empty()
	check("landing_occluder_wrong_control",clear_before and hit and clear_after,{"unobstructed":clear_before,"hit_blocker":hit,"restored":clear_after})
	var env=room.get_node("AmbientOnly").environment
	spot.visible=false
	check("off_preserves_global_environment",not spot.is_visible_in_tree() and room.get_node("AmbientOnly").environment==env)
	var eye=room.get_node("InspectionEye155")
	check("camera_metric_height",abs(eye.global_position.y-1.55)<.0001)
	check("actual_camera_contains_source_and_landing_receiving_point",eye.is_position_in_frustum(target) and eye.is_position_in_frustum(spot.global_position),{"target":eye.is_position_in_frustum(target),"spot":eye.is_position_in_frustum(spot.global_position)})
	var data={"asset_id":"O-ELIGHT-003","engine":Engine.get_version_info()["string"],"display":DisplayServer.get_name(),"passed":fail.is_empty(),"failures":fail,"observations":observations,"scope":"Actual native scene/mesh, mounting-contact area, geometric emitter aim/ranges, occlusion-ray controls. Not native rendered irradiance, game-map installation or measured GPU performance."}
	var s=JSON.stringify(data,"  ")
	var dest=OS.get_environment("STOREFRONT_RESULT")
	if dest!="":
		var file=FileAccess.open(dest,FileAccess.WRITE)
		if file: file.store_string(s+"\n");file.close()
	print(s)
	room.queue_free()
	quit(0 if fail.is_empty() else 1)
