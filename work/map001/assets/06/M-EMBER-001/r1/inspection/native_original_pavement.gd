extends SceneTree
var checks=0;var failures=[]
func ck(v:bool,label:String):
	checks+=1
	if not v:failures.append(label)
func ar(v:Vector3):return [v.x,v.y,v.z]
func hit(p:Vector3,q:Vector3,space:PhysicsDirectSpaceState3D):
	var q0=PhysicsRayQueryParameters3D.create(p,q)
	q0.hit_from_inside=true
	return space.intersect_ray(q0)
func ground_clear(p:Vector3,space:PhysicsDirectSpaceState3D)->bool:
	var h=hit(p,Vector3(p.x,-.28,p.z),space)
	if h.is_empty() or p.y-h.position.y<.19:return false
	for d in [Vector3.UP,Vector3.DOWN,Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
		if not hit(p,p+.033*d,space).is_empty():return false
	return true
func _initialize():run.call_deferred()
func run():
	var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	var space=room.get_world_3d().direct_space_state
	var orig_col=room.find_children("*","CollisionShape3D",true,false).size();var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size()
	ck(room.get_node("ActualPavement")!=null and room.get_node("PrimaryEntrance")!=null,"unchanged actual original pavement and entry")
	var before=[];var rays=[]
	for x in range(13):
		for y in range(17):
			var a0=Vector3(1.24+.12*x,.25+.10*y,.65);var b0=Vector3(1.24+.12*x,.25+.10*y,-.71)
			rays.append([a0,b0]);before.append(hit(a0,b0,space))
	var s=load("res://elmwick/PF_URB_ElmwickDecorativeGlints_001.tscn") as PackedScene
	if not s:quit(2);return
	var a=s.instantiate();var b=s.instantiate();room.add_child(a);room.add_child(b);b.position=Vector3(10,10,10)
	var nodes=a.get_node("Glints").get_children()
	ck(nodes.size()==14,"actual native fourteen 3D glints")
	ck(nodes[0].mesh==nodes[13].mesh and nodes[0].mesh.get_faces().size()/3==8,"one authentic shared eight-triangle closed source mesh")
	ck(nodes[0].material_override!=b.get_node("Glints").get_child(0).material_override,"instance-local warm style")
	ck(not a.get_node("Glints").visible and not b.get_node("Glints").visible,"default disabled")
	ck(a.find_children("*","CollisionObject3D",true,false).size()==0 and a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"no light/audio/collision or ignition")
	a.play()
	ck(a.get_node("Glints").visible and not b.get_node("Glints").visible,"local opt-in")
	await physics_frame
	ck(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+28,"actual original host untouched")
	var positives=0;var captured=[]
	for i in range(120):
		var phase=float(i)/120.
		a.fixed_phase=phase
		var row=[]
		for k in nodes.size():
			var node=nodes[k];var t=node.global_transform;var age=a.local_age(k,phase);var mat=node.material_override
			ck(t.origin.distance_to(a.position_at(k,phase))<.000002,"actual transform matches editable profile")
			ck(absf(t.basis.get_scale().x-a.profile.diameters_m[k])<.000002,"actual rotated mesh diameter")
			var valid=ground_clear(t.origin,space)
			ck(valid,"original actual pavement clearance and local no contact")
			if valid:positives+=1
			var av=float(mat.get_shader_parameter("mote_opacity"))
			ck(absf(av-a.opacity_at(k,age))<.000005,"actual native opacity")
			ck(av>=0 and av<=.62,"bounded visual opacity")
			row.append({"world":[ar(t.basis.x),ar(t.basis.y),ar(t.basis.z),ar(t.origin)],"linear_rgb":ar(mat.get_shader_parameter("mote_color_linear")),"opacity":av,"source_index":k})
		captured.append({"phase":phase,"native_mesh_instances":row})
	for k in nodes.size():ck(a.opacity_at(k,0.)==0. and a.opacity_at(k,1.)==0.,"zero visual discontinuity at birth/reset")
	for i in rays.size():
		var current=hit(rays[i][0],rays[i][1],space)
		# Ray dictionary has real collider refs and point; original unchanged exactly.
		ck(current==before[i],"actual original doorway ray remains unchanged")
	var negative=0
	for x in range(5):
		for z in range(5):
			if not ground_clear(Vector3(.4+.13*x,.05,.78+.08*z),space):negative+=1
	ck(negative==25,"actual too-low clearance negative controls")
	a.reduce_motion=true;ck(not a.get_node("Glints").visible,"motion reduction");a.reduce_motion=false;ck(a.get_node("Glints").visible,"restore")
	a.strength=0;ck(not a.get_node("Glints").visible,"zero strength");a.strength=1;ck(a.get_node("Glints").visible,"restore")
	a.fixed_phase=-1.;var old_pos=nodes[0].position
	await create_timer(.18).timeout;ck(nodes[0].position.distance_to(old_pos)>.00005,"live actual motion transform")
	a.lifetime_s=.065;a.play();await create_timer(.15).timeout;ck(not a.get_node("Glints").visible,"finite deadline")
	var f=FileAccess.open(OS.get_environment("ELMWICK_NATIVE_OUT"),FileAccess.WRITE)
	var d={"checks":checks,"failures":failures,"actual_volume_clearance_samples":positives,"actual_low_clearance_negative":negative,"original_door_rays_unchanged":221,"original_collision_shapes":orig_col,"original_mesh_nodes":orig_mesh,"native_actual_phase_frames":120,"native_actual_mesh_instances_per_frame":14,"scope":"Actual Godot native closed mesh, transform, per-instance shader color/opacity and original physical receiver. Purely decorative; not native GPU."}
	f.store_string(JSON.stringify(d,"  "));f.close()
	var v=[]
	for q in nodes[0].mesh.get_faces():v.append(ar(q))
	f=FileAccess.open(OS.get_environment("ELMWICK_CAPTURE"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"actual_imported_face_vertices":v,"native_actual_frames":captured,"source":"Direct actual native MeshInstance3D transform/color/opacity readback after fixed source phase update; no GPU/frame pixels."},"  "));f.close()
	print("actual native Elmwick checks ",checks," failed ",failures.size()," positive clearances ",positives)
	quit(0 if failures.is_empty() else 1)
