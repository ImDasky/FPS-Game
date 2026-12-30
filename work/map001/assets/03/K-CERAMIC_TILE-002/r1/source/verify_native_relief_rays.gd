extends SceneTree
# TEST ONLY: the shipped finish is visual geometry; duplicate actual imported meshes into step-local diagnostic concave colliders. Never install these colliders in navigation/gameplay.
func _initialize():
	call_deferred("run")
func point(space, p, mask):
	var q = PhysicsRayQueryParameters3D.create(p+Vector3.UP*.04,p+Vector3.DOWN*.04,mask)
	var h=space.intersect_ray(q)
	return null if h.is_empty() else float(h.position.y)*1000.
func run():
	var folder=OS.get_cmdline_user_args()[0]
	var spec=JSON.parse_string(FileAccess.get_file_as_string("res://probes.json"))
	var scene=load(folder+"/PF_Bramridge_PhysicalQuarryFloorPeriod.tscn")
	var asset=scene.instantiate()
	for n in asset.get_children():
		var body=StaticBody3D.new()
		body.collision_layer=1 if String(n.name).ends_with("Near") else 2
		body.collision_mask=0
		var s=CollisionShape3D.new()
		s.shape=n.mesh.create_trimesh_shape()
		body.add_child(s)
		root.add_child(body)
	asset.free()
	var negative=StaticBody3D.new();negative.collision_layer=4;negative.collision_mask=0
	var c=CollisionShape3D.new();var shape=BoxShape3D.new();shape.size=Vector3(2.26,.1,2.26);c.shape=shape;negative.add_child(c);root.add_child(negative);negative.position=Vector3(1.13,-.05,1.13)
	await physics_frame
	await physics_frame
	var space=root.world_3d.direct_space_state
	var rows=[];var errors=0;var max_flat=0.;var count=0
	for label in ["rows","rejected_actual_source"]:
		for p in spec[label]:
			var out={"source_group":label,"axis":p.axis,"index":p.joint_index,"along_mm":p.actual_along_mm,"source_recess_mm":p.actual_source_true_grout_recess_mm}
			for tier in ["Near","Far","Flat"]:
				var heights=[];var mask=1 if tier=="Near" else (2 if tier=="Far" else 4)
				for xy in p.coordinates_mm:
					var y=point(space,Vector3(xy[0]*.001,0,xy[1]*.001),mask)
					count+=1
					if y==null:errors+=1
					heights.append(y)
				if heights.has(null):out[tier]=null
				else:
					var relative=(heights[1]+heights[2])*.5-heights[0]
					out[tier]={"recess_mm":relative,"both_shoulder_min_mm":min(heights[1]-heights[0],heights[2]-heights[0])}
					if tier=="Flat":max_flat=max(max_flat,abs(relative))
			rows.append(out)
	var report={"engine":Engine.get_version_info().string,"method":"Godot PhysicsServer3D actual imported mesh triangle concave-shape queries in disposable test world only. Three independent physics layers: Near, Far, and true flat negative box. Diagnostic colliders not installed in production.","attempted_rays":count,"missing":errors,"flat_max_mm":max_flat,"rows":rows}
	var f=FileAccess.open("res://native_actual_relief.json",FileAccess.WRITE);f.store_string(JSON.stringify(report))
	print("Native point queries ",count," missing=",errors," plane negative max ",max_flat," mm")
	quit(0 if errors==0 and max_flat<.01 else 1)
