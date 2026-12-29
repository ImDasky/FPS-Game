extends SceneTree
var checks=0;var failures=[]
func ck(v:bool,label:String):
	checks+=1
	if not v:failures.append(label)
func hit(o:Vector3,t:Vector3,space:PhysicsDirectSpaceState3D):
	var q=PhysicsRayQueryParameters3D.create(o,t)
	var h=space.intersect_ray(q)
	return null if h.is_empty() else h.position
func _initialize():run.call_deferred()
func run():
	var room=load("res://PF_WicklowStreetRoom_008.tscn").instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	ck(room.get_node("InnerRearA").scene_file_path.ends_with("PF_URB_ServiceRoom_Logbook_Alcove_003.tscn"),"actual service wall")
	var world=room.get_world_3d().direct_space_state
	var pts=[]
	# Doorway sampling preserves actual original room, including clear and blocked controls.
	for x in range(13):
		for y in range(17):
			pts.append([Vector3(1.24+.12*x,.25+.10*y,.65),Vector3(1.24+.12*x,.25+.10*y,-.71)])
	var before=[]
	for p in pts:before.append(hit(p[0],p[1],world))
	var receiver_shapes=room.find_children("*","CollisionShape3D",true,false).size()
	var receiver_meshes=room.find_children("*","MeshInstance3D",true,false).size()
	var s=load("res://calver/PF_URB_CalverAlcoveDrift_003.tscn");ck(s!=null,"actual packed effect")
	var a=s.instantiate();room.add_child(a);a.position=Vector3(.60,1.23,-3.76)
	await physics_frame
	var m=a.get_node("DensityEnvelope")
	ck(m.mesh.size.is_equal_approx(Vector3(1.72,1,.90)),"exact box")
	ck(m.position.is_equal_approx(Vector3(.69,.28,.21)),"registered local center")
	ck(not m.visible,"default off")
	ck(a.find_children("*","CollisionObject3D",true,false).size()==0,"no effect collision body")
	ck(a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"no light or sound")
	a.play()
	await physics_frame
	ck(m.visible,"play")
	ck(room.find_children("*","CollisionShape3D",true,false).size()==receiver_shapes,"same original colliders")
	ck(room.find_children("*","MeshInstance3D",true,false).size()==receiver_meshes+1,"only optical proxy added")
	for i in pts.size():ck(hit(pts[i][0],pts[i][1],world)==before[i],"unchanged original doorway ray "+str(i))
	var center=m.global_position
	ck(center.z+m.mesh.size.z/2< -3.05,"entire envelope far from actual entry")
	a.reduce_motion=true;ck(not m.visible,"reduced motion")
	a.reduce_motion=false;ck(m.visible,"restore")
	a.visual_density=0.;ck(not m.visible,"zero density disables proxy")
	a.visual_density=1.05;a.opacity_cap=.24
	var mat=m.material_override
	ck(abs(mat.get_shader_parameter("density")-1.05)<.00002,"runtime density")
	ck(abs(mat.get_shader_parameter("opacity_cap")-.24)<.00002,"runtime cap")
	ck(abs(mat.get_shader_parameter("period")-10.)<.00002,"runtime period")
	ck(mat.get_shader_parameter("fade_m").is_equal_approx(Vector2(7,16)),"runtime culling")
	ck(mat.get_shader_parameter("cool_shadow_linear").is_equal_approx(Vector3(.106,.111,.116)),"initial color source")
	ck(mat.get_shader_parameter("weak_side_light_linear").is_equal_approx(Vector3(.18,.181,.177)),"initial color source")
	a.lifetime_s=.06;a.play();await create_timer(.15).timeout
	ck(not m.visible,"finite deadline")
	var open=0
	for q in before:
		if q==null:open+=1
	ck(open>0 and open<before.size(),"mixed correct actual doorway clear and solid controls")
	var info={"checks":checks,"failures":failures,"actual_door_rays":pts.size(),"actual_clear_before_after":open,"actual_blocked_before_after":before.size()-open,"original_collision_shapes":receiver_shapes,"original_mesh_nodes":receiver_meshes,"proxy_center_world_xyz":[center.x,center.y,center.z],"native_renderer":DisplayServer.get_name(),"scope":"Exact opened Wicklow original room collision and detached effect state. No rendered GPU proof."}
	var f=FileAccess.open(OS.get_environment("CALVER_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(info,"  "));f.close()
	print(info);quit(0 if failures.is_empty() else 1)
