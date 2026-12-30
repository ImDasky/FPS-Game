extends SceneTree
## Original Wicklow sun direction and doorway geometry, fictional decorative particle positions only.
func _initialize(): run.call_deferred()
func ar(v:Vector3):return [v.x,v.y,v.z]
func ray_clear(space:PhysicsDirectSpaceState3D,p:Vector3,to_sun:Vector3)->bool:
	var q=PhysicsRayQueryParameters3D.create(p+to_sun*.006,p+to_sun*12.0)
	q.hit_from_inside=true
	return space.intersect_ray(q).is_empty()
func run():
	var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	var light=room.get_node("StreetSun") as DirectionalLight3D
	var incoming=(-light.global_transform.basis.z).normalized()
	var to_sun=-incoming
	var space=room.get_world_3d().direct_space_state
	var rng=RandomNumberGenerator.new();rng.seed=729103
	var kept:Array=[];var candidates=0;var rejected=0;var checked=0
	while kept.size()<32 and candidates<7000:
		candidates+=1
		var p=Vector3(rng.randf_range(1.30,3.28),rng.randf_range(.38,2.10),rng.randf_range(-1.68,-.03))
		var too_close=false
		for prior in kept:
			var v=prior.anchor
			if p.distance_to(Vector3(v[0],v[1],v[2]))<.085:
				too_close=true;break
		if too_close:continue
		var amp=Vector3(rng.randf_range(.012,.045),rng.randf_range(.012,.041),rng.randf_range(.012,.048))
		var w=Vector3(rng.randf_range(0,TAU),rng.randf_range(0,TAU),rng.randf_range(0,TAU))
		var hz=Vector3(rng.randi_range(1,2),rng.randi_range(1,2),rng.randi_range(1,2))
		var hit_opaque=false
		# Validate all eight enclosing corner positions and 16 phase samples, plus center.
		for sx in [-1.,0.,1.]:
			for sy in [-1.,0.,1.]:
				for sz in [-1.,0.,1.]:
					var q0=p+amp*Vector3(sx,sy,sz);checked+=1
					if not ray_clear(space,q0,to_sun):hit_opaque=true
		if hit_opaque:rejected+=1;continue
		for j in range(16):
			var t=float(j)/16.0
			var q0=p+amp*Vector3(sin(TAU*hz.x*t+w.x),sin(TAU*hz.y*t+w.y),sin(TAU*hz.z*t+w.z));checked+=1
			if not ray_clear(space,q0,to_sun):hit_opaque=true
		if hit_opaque:rejected+=1;continue
		var diameter=rng.randf_range(.0033,.0078)
		kept.append({"anchor":ar(p),"amplitude":ar(amp),"phase_rad":ar(w),"cycles":ar(hz),"diameter_m":diameter,"opacity_seed":rng.randf_range(.38,.86)})
	var out={"asset":"M-FLOATING_DUST-004","title":"Ashfield passage sun-specks","registered_room":"PF_WicklowStreetRoom_008.tscn","native_original_sun_incoming_xyz":ar(incoming),"native_original_to_sun_xyz":ar(to_sun),"period_s":12.0,"source_pivot_xyz":[0,0,0],"registered_original_door_aperture":"A-WALL-008 Wicklow entrance","kernel":"Bounded nonfunctional visual-only tiny soft billboard motes selected by actual original static geometry direct-ray visibility. No chemical or hazardous material modeling.","candidate_count":candidates,"rejected_original_geometry":rejected,"ray_queries":checked,"accepted_motes":kept.size(),"motes":kept,"scope":"Actual original Godot physics collider query registration, sampled full analytic motion envelope. Not actual GPU lighting."}
	var f=FileAccess.open(OS.get_environment("ASHFIELD_SOURCE_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close()
	print("ASHFIELD_REGISTER ",kept.size()," actual positive geometry accepted; rejected ",rejected," queries ",checked)
	room.queue_free();await process_frame;quit(0 if kept.size()==32 else 1)
