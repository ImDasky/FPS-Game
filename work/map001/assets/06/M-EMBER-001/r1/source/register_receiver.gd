extends SceneTree
## Purely fictional decorative glints. Actual untouched original Wicklow sidewalk controls.
func _initialize():run.call_deferred()
func ar(v:Vector3):return [v.x,v.y,v.z]
func position_at(p:Vector3,d:Vector3,w:float,t:float)->Vector3:
	return p+d*t+Vector3(.07*sin(TAU*t+w)*sin(PI*t),.024*sin(TAU*t+w+.3)*sin(PI*t),.035*cos(TAU*t+w)*sin(PI*t))
func probe(space:PhysicsDirectSpaceState3D,p:Vector3):
	var ray=PhysicsRayQueryParameters3D.create(p,Vector3(p.x,-.28,p.z));ray.hit_from_inside=true
	var h=space.intersect_ray(ray)
	var clear=not h.is_empty() and p.y-h.position.y>.19 and p.y-h.position.y<1.8
	if not clear:return null
	for dir in [Vector3.UP,Vector3.DOWN,Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
		var q=PhysicsRayQueryParameters3D.create(p,p+dir*.033);q.hit_from_inside=true
		if not space.intersect_ray(q).is_empty():return null
	return p.y-h.position.y
func run():
	var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	var space=room.get_world_3d().direct_space_state;var rng=RandomNumberGenerator.new();rng.seed=338811
	var out=[]
	var candidate_count=0;var rejected=0;var checked=0
	while out.size()<14 and candidate_count<1000:
		candidate_count+=1
		var p=Vector3(rng.randf_range(.30,1.33),rng.randf_range(.30,.57),rng.randf_range(.67,1.07))
		var d=Vector3(rng.randf_range(-.12,.24),rng.randf_range(.46,.78),rng.randf_range(-.07,.11));var w=rng.randf()*TAU
		var valid=true;var mingap=10.0
		for j in range(25):
			var v=position_at(p,d,w,j/24.);var h=probe(space,v);checked+=1
			if h==null:valid=false
			else:mingap=minf(mingap,h)
		if not valid:rejected+=1;continue
		var prior_close=false
		for q in out:
			var a=q.anchor
			if p.distance_to(Vector3(a[0],a[1],a[2]))<.075:prior_close=true;break
		if prior_close:continue
		var i=out.size()
		out.append({"anchor":ar(p),"drift":ar(d),"wave":w,"birth":fposmod(float(i)/14.0+rng.randf_range(-.018,.018),1.0),"diameter_m":rng.randf_range(.012,.025),"spin_initial_xyz":ar(Vector3(rng.randf()*TAU,rng.randf()*TAU,rng.randf()*TAU)),"spin_cycles_xyz":ar(Vector3(rng.randi_range(1,2),1,rng.randi_range(1,2))),"tone_seed":rng.randf_range(.2,.95),"min_actual_ground_separation_m":mingap})
	var d={"asset":"M-EMBER-001","name":"Elmwick exterior ember glints","scope":"Nonfunctional fictional slow drifting stylized warm tiny glints; not an actual ignition source or fire system, no real object/gas/combustion behavior. Actual original Wicklow exterior doorstep/sidewalk geometry as receiving fixture only.","original_receiver":"PF_WicklowStreetRoom_008.tscn / ActualPavement / PrimaryEntrance","count":out.size(),"period_s":12.0,"candidate_count":candidate_count,"rejected_actual_receiver":rejected,"actual_tested_positions":checked,"motes":out}
	var f=FileAccess.open(OS.get_environment("ELMWICK_REG"),FileAccess.WRITE);f.store_string(JSON.stringify(d,"  "));f.close();print("actual receiver choices",out.size(),candidate_count,checked,rejected)
	quit(0 if out.size()==14 else 1)
