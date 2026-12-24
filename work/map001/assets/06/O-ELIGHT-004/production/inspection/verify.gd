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
	var gap = mountbox.position.y-wallbox.end.y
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
			if maxf(maxf(abs(points[0].y-mountbox.position.y),abs(points[1].y-mountbox.position.y)),abs(points[2].y-mountbox.position.y))>.0001:
				continue
			if maxf(maxf(ns[i].y,ns[j].y),ns[l].y)>-.999:
				continue
			var ar=(points[1]-points[0]).cross(points[2]-points[0]).length()*.5
			projected+=ar
			if abs(gap)<.0001 and points.all(func(v):return v.x>wallbox.position.x and v.x<wallbox.end.x and v.z>wallbox.position.z and v.z<wallbox.end.z):
				area+=ar
	return {"floor_seat_gap_mm":gap*1000,"coplanar_contact_mm2":area*1000000,"rear_faces_area_mm2":projected*1000000}
func _run() -> void:
	var packed: PackedScene=load("res://inspection/receiver.tscn")
	if packed==null:
		printerr("Inspection scene could not load")
		quit(1)
		return
	var room: Node3D=packed.instantiate()
	root.add_child(room)
	var p:Node3D=room.get_node("MountedFixture")
	var wall:MeshInstance3D=room.get_node("Landing")
	var shapes:Node3D=p.get_node("MoldedBodyAndOptic")
	var gasket:MeshInstance3D=shapes.get_node("Part_01_Floor_Seat_Seal")
	var spot:SpotLight3D=p.get_node("PavementPool")
	var spare:Node3D=load("res://O-ELIGHT-004.tscn").instantiate()
	spare.get_node("PavementPool").light_energy=.0
	check("independent_native_lights",is_equal_approx(spot.light_energy,0.62) and p.find_children("*","Light3D",true,false).size()==1)
	spare.free()
	check("only_local_bounded_native_static_envelope",p.find_children("*","CollisionObject3D",true,false).size()==1 and p.find_children("*","WorldEnvironment",true,false).is_empty() and p.get_script()==null)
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
	check("9_original_components_5_material_assignments",mesh_parts.size()==9 and mat_names.size()==5,{"mesh_parts":mesh_parts.size(),"materials":mat_names.keys()})
	check("triangle_count",tri==4986,tri)
	check("mount_bounds_mm",abs(merged.position.y)<.0001 and abs(merged.size.x-.210)<.0001 and abs(merged.size.y-.706)<.0001 and abs(merged.size.z-.210)<.0001,[merged.position.x*1000,merged.position.y*1000,merged.position.z*1000,merged.size.x*1000,merged.size.y*1000,merged.size.z*1000])
	check("actual_source_clears_farthest_shield_by_4mm",spot.global_position.z>(p.global_transform * merged).end.z+.003,{"clearance_mm":(spot.global_position.z-(p.global_transform * merged).end.z)*1000})
	var a=seat(p,wall,gasket)
	p.position.y+=.005
	var b=seat(p,wall,gasket)
	p.position.y-=.010
	var c=seat(p,wall,gasket)
	p.position.y+=.005
	var d=seat(p,wall,gasket)
	check("assembled_floor_seat_5mm_negatives_restore",abs(a.floor_seat_gap_mm)<.1 and abs(d.floor_seat_gap_mm)<.1 and a.coplanar_contact_mm2>19000 and d.coplanar_contact_mm2>19000 and abs(b.floor_seat_gap_mm-5)<.1 and abs(c.floor_seat_gap_mm+5)<.1 and b.coplanar_contact_mm2==0 and c.coplanar_contact_mm2==0,{"seated":a,"floated":b,"penetrating":c,"restored":d})
	await physics_frame
	await physics_frame
	var target=Vector3(0,0,.82)
	var receiving:MeshInstance3D=room.get_node("Landing")
	var rb=receiving.global_transform * receiving.mesh.get_aabb()
	check("actual_floor_receiving_point_contacts_mesh",abs(target.y-rb.end.y)<.0001 and target.x>rb.position.x and target.x<rb.end.x and target.z>rb.position.z and target.z<rb.end.z,{"actual_mesh_top_m":rb.end.y})
	var v=target-spot.global_position
	var f=-spot.global_basis.z
	var angle=rad_to_deg(f.angle_to(v))
	check("landing_axis_range",angle<3 and v.length()<spot.spot_range,{"angle_deg":angle,"distance_m":v.length()})
	var saved_rotation=spot.rotation
	spot.rotation.x=0
	var wrong=rad_to_deg((-spot.global_basis.z).angle_to(v))
	spot.rotation=saved_rotation
	check("aimed_away_negative_and_restored",wrong>spot.spot_angle and rad_to_deg((-spot.global_basis.z).angle_to(v))<3,{"wrong_angle":wrong,"restored_angle":rad_to_deg((-spot.global_basis.z).angle_to(v))})
	check("rear_upper_and_far_negatives",rad_to_deg(f.angle_to(Vector3(0,.90,-.3)-spot.global_position))>spot.spot_angle and spot.global_position.distance_to(Vector3(0,0,2.5))>spot.spot_range)
	check("light_local_shadowed_distance_fades",spot.shadow_enabled and spot.distance_fade_enabled and spot.distance_fade_shadow<spot.distance_fade_begin and is_equal_approx(spot.spot_range,1.8) and is_equal_approx(spot.spot_angle,37) and spot.light_color.is_equal_approx(Color(1,.909,.77,1)))
	var envelope:StaticBody3D=p.get_node("DecorativeBodyEnvelope")
	var actual_shape:CollisionShape3D=envelope.get_node("BodyVolume")
	var cyl:CylinderShape3D=actual_shape.shape
	check("bounded_body_collision_shape",cyl is CylinderShape3D and abs(cyl.radius-.075)<.0001 and abs(cyl.height-.70)<.0001 and abs(actual_shape.position.y-.35)<.0001)
	var ds=room.get_world_3d().direct_space_state
	var through=PhysicsRayQueryParameters3D.create(Vector3(0,.25,.24),Vector3(0,.25,-.24),1)
	var outside=PhysicsRayQueryParameters3D.create(Vector3(.126,.25,.24),Vector3(.126,.25,-.24),1)
	check("actual_bounded_collider_hit_and_outside_control",ds.intersect_ray(through).get("collider")==envelope and ds.intersect_ray(outside).is_empty())
	var block:StaticBody3D=room.get_node("BaffleControl")
	var space=room.get_world_3d().direct_space_state
	var q=PhysicsRayQueryParameters3D.create(spot.global_position,target)
	var clear_before=space.intersect_ray(q).is_empty()
	block.global_position=Vector3(0,.31,.46)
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
	var data={"asset_id":"O-ELIGHT-004","engine":Engine.get_version_info()["string"],"display":DisplayServer.get_name(),"passed":fail.is_empty(),"failures":fail,"observations":observations,"scope":"Actual native scene/mesh, mounting-contact area, geometric emitter aim/ranges, occlusion-ray controls. Not native rendered irradiance, game-map installation or measured GPU performance."}
	var s=JSON.stringify(data,"  ")
	var dest=OS.get_environment("COURT_RESULT")
	if dest!="":
		var file=FileAccess.open(dest,FileAccess.WRITE)
		if file: file.store_string(s+"\n");file.close()
	print(s)
	room.queue_free()
	quit(0 if fail.is_empty() else 1)
