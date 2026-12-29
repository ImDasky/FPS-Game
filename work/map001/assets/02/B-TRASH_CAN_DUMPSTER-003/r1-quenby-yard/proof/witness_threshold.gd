extends SceneTree
var checks: Array = []
var failures: Array = []
func ck(n: String, p: bool, evidence=null):
	checks.append({"id":n,"pass":p,"value":evidence})
	if not p:failures.append(n)
func _init():call_deferred("run")
func run():
	var packed=load("res://source/D-SIDEWALK-003.tscn")
	var ground=packed.instantiate();root.add_child(ground)
	var bin=load("res://Map001/Props/B-TRASH_CAN_DUMPSTER-003/PF_QuenbyYardRefuseBin.tscn").instantiate();root.add_child(bin);bin.position=Vector3(.90,.100,-2.00);bin.rotation.y=.29
	bin.get_node("FurnitureCollision").collision_layer=2
	var mesh: MeshInstance3D = ground.get_node("Near")
	ck("original_ground_three_materials",mesh.mesh.get_surface_count()==3,mesh.mesh.get_surface_count());ck("actual_ground_visual_mesh",mesh.mesh.get_faces().size()>30)
	await physics_frame;await physics_frame
	var ss=root.world_3d.direct_space_state
	var orig=bin.position
	for trial in [0,.045,-.020]:
		bin.position=orig+Vector3(0,trial,0)
		await physics_frame;await physics_frame
		for cp in [Vector3(-.241,0,-.213),Vector3(.241,0,-.213),Vector3(-.151,0,.196),Vector3(.151,0,.196)]:
			var pos=bin.to_global(cp);var up=ss.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(pos.x,-.13,pos.z),Vector3(pos.x,.19,pos.z),2));var down=ss.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(pos.x,.50,pos.z),Vector3(pos.x,-.12,pos.z),1))
			var delta=up.position.y-down.position.y if not up.is_empty() and not down.is_empty() else 999.
			ck(str(trial)+"_true_contact_"+str(cp),abs(delta-trial)<.0015,delta)
			if trial!=0:ck("reject_false_grounding_"+str(trial)+"_"+str(cp),abs(delta)>.017,delta)
	# Clear a parallel pedestrian lane on the original threshold with the bin *properly grounded*.
	bin.position=orig;await physics_frame;await physics_frame
	var cap=CapsuleShape3D.new();cap.height=1.72;cap.radius=.21;var free=0;var grounded=0
	for k in range(31):
		var z=-.30-3.36*k/30.;var q=PhysicsShapeQueryParameters3D.new();q.shape=cap;q.transform.origin=Vector3(1.67,.961,z);q.collision_mask=2
		if ss.intersect_shape(q,2).is_empty():free+=1
		var ray=ss.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1.67,.48,z),Vector3(1.67,-.08,z),1));if not ray.is_empty() and abs(ray.position.y-.1)<.0001:grounded+=1
	ck("31_sidewalk_capsule_stations_not_occluded",free==31,free);ck("31_actual_walking_grade_contacts",grounded==31,grounded)
	var report={"asset":"B-TRASH_CAN_DUMPSTER-003","receiver":"existing D-SIDEWALK-003 verified original scene/script/materials/photos. This validates a rotated placement and ground/clearance only, not an integrated multiplayer match.","pass":checks.size()-failures.size(),"checks":checks,"failures":failures,"side_capsule_stations":free,"ground_grade_stations":grounded}
	var f=FileAccess.open("res://threshold-fit-result.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close();print("QUENBY_THRESHOLD ",checks.size()-failures.size(),"/",checks.size()," ",failures);quit(0 if failures.is_empty()else 1)
