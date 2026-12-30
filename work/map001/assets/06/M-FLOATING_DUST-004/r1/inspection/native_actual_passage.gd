extends SceneTree
var failures=[]
var checks=0
func ck(v:bool,label:String):
	checks+=1
	if not v:failures.append(label)
func V(a):return Vector3(a[0],a[1],a[2])
func lit(space:PhysicsDirectSpaceState3D,p:Vector3,d:Vector3)->bool:
	var q=PhysicsRayQueryParameters3D.create(p+d*.006,p+d*12.)
	q.hit_from_inside=true
	return space.intersect_ray(q).is_empty()
func hit(a:Vector3,b:Vector3,space:PhysicsDirectSpaceState3D):
	var q=PhysicsRayQueryParameters3D.create(a,b);var h=space.intersect_ray(q);return null if h.is_empty() else h.position
func _initialize():run.call_deferred()
func run():
	var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	var light=room.get_node("StreetSun") as DirectionalLight3D
	var d=light.global_transform.basis.z.normalized()
	var reg=JSON.parse_string(FileAccess.get_file_as_string("res://ashfield-registration.json"))
	ck(d.is_equal_approx(V(reg.native_original_to_sun_xyz)),"actual native recorded sun direction")
	var orig_col=room.find_children("*","CollisionShape3D",true,false).size()
	var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size()
	var space=room.get_world_3d().direct_space_state
	var rays=[];var before=[]
	for x in range(13):
		for y in range(17):
			var a0=Vector3(1.24+.12*x,.25+.10*y,.65);var b0=Vector3(1.24+.12*x,.25+.10*y,-.71)
			rays.append([a0,b0]);before.append(hit(a0,b0,space))
	var sc=load("res://ashfield/PF_URB_AshfieldPassageDust_004.tscn") as PackedScene
	if not sc:quit(1);return
	var a=sc.instantiate();var b=sc.instantiate();room.add_child(a);room.add_child(b);b.position=Vector3(7,7,7)
	await physics_frame
	var batch=a.get_node("Motes");var nodes=batch.get_children();var prof=a.profile
	ck(nodes.size()==32 and prof.anchors.size()==32,"real native 32-instance mesh pool")
	ck(nodes[0].mesh==nodes[31].mesh and nodes[0].mesh is QuadMesh,"actual shared native low-cost quad geometry")
	ck(not batch.visible and not b.get_node("Motes").visible,"default disabled")
	ck(nodes[0]!=b.get_node("Motes").get_child(0) and nodes[0].material_override!=b.get_node("Motes").get_child(0).material_override,"independent native instance/material state")
	var positive=0
	for i in nodes.size():
		var m=reg.motes[i]
		ck(prof.anchors[i].distance_to(V(m.anchor))<.000002 and prof.amplitudes[i].distance_to(V(m.amplitude))<.000002,"exact actual registered profile")
		ck(abs(prof.diameters_m[i]-m.diameter_m)<.000001 and abs(prof.opacity_seed[i]-m.opacity_seed)<.000001,"actual unique diameter and opacity")
		var col=float(nodes[i].material_override.get_shader_parameter("individual_opacity"))
		ck(abs(col-m.opacity_seed)<.000002,"actual native per-instance opacity readback")
	a.play()
	ck(batch.visible and not b.get_node("Motes").visible,"local toggle")
	for j in range(16):
		a.fixed_phase=float(j)/16.0
		for i in nodes.size():
			var t=nodes[i].transform
			var actual=a.position_at(i,float(j)/16.)
			ck(t.origin.distance_to(actual)<.000002,"native registered transform matches analytic")
			ck(abs(t.basis.get_scale().x-prof.diameters_m[i])<.000001,"actual subcentimeter diameter")
			var good=lit(space,t.origin,d);ck(good,"actual native direct-light geometry path remains open")
			if good:positive+=1
	var negative=0
	for x in range(5):
		for y in range(5):
			for z in range(3):
				var q=Vector3(.32+x*.12,.7+y*.20,-.16-.12*z)
				if not lit(space,q,d):negative+=1
	ck(negative>40,"actual original side-pier shadow negative control")
	ck(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+64,"no original geometry changed")
	for i in rays.size():ck(hit(rays[i][0],rays[i][1],space)==before[i],"actual doorway visibility/collision unchanged")
	a.reduce_motion=true;ck(not batch.visible,"motion reduction")
	a.reduce_motion=false;ck(batch.visible,"restore")
	a.strength=0;ck(not batch.visible,"zero strength")
	a.strength=1;ck(batch.visible,"restore strength")
	for i in nodes.size():ck(a.position_at(i,0.).distance_to(a.position_at(i,1.))<.000002,"seamless analytical period endpoint")
	a.fixed_phase=-1.0;var old_pos=nodes[0].position
	await create_timer(.18).timeout
	ck(nodes[0].position.distance_to(old_pos)>.0001,"actual live native motion produced changed transform")
	a.lifetime_s=.06;a.play();await create_timer(.15).timeout;ck(not batch.visible,"deadline")
	var f=FileAccess.open(OS.get_environment("ASHFIELD_NATIVE_OUT"),FileAccess.WRITE)
	var result={"checks":checks,"failures":failures,"actual_positive_particle_path_rays":positive,"actual_original_shadow_negative_rays":negative,"actual_door_rays_unchanged":rays.size(),"original_collision_shapes":orig_col,"original_mesh_nodes":orig_mesh,"native_instance_count":nodes.size(),"scope":"Actual native mesh-node transform and shader-opacity controls and original static-collider direct light ray visibility. Not native GPU appearance."}
	f.store_string(JSON.stringify(result,"  "));f.close();print(result);quit(0 if failures.is_empty() else 1)
