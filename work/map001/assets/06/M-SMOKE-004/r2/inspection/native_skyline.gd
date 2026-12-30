extends SceneTree
var failures=[];var checks=0
func ck(v:bool,label:String):
	checks+=1
	if not v:failures.append(label)
func hit(a:Vector3,b:Vector3,space:PhysicsDirectSpaceState3D):
	var q=PhysicsRayQueryParameters3D.create(a,b)
	var h=space.intersect_ray(q)
	return null if h.is_empty() else h.position
func _initialize():run.call_deferred()
func run():
	var scene=load("res://skyline/skyline.tscn") as PackedScene
	ck(scene!=null,"actual original-module diagnostic fixture")
	if not scene:quit(2);return
	var room=scene.instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	var c=room.get_node("StreetEye")
	ck(c.global_position.is_equal_approx(Vector3(0,1.62,1.5)),"actual eye datum")
	var orig=0;var far_nodes=0;var near_nodes=0
	for n in room.get_children():
		if n.scene_file_path.ends_with("PF_URB_RidgemereTwinSashResidence_007.tscn") or n.scene_file_path.ends_with("PF_URB_MerrinRoundServiceCeiling_002.tscn"):
			orig+=1
			for m in n.find_children("*","MeshInstance3D",true,false):
				var d=c.global_position.distance_to(m.global_transform*m.mesh.get_aabb().get_center())
				if m.visibility_range_begin>0.0:
					ck(d>m.visibility_range_begin,"actual active authored far mesh")
					far_nodes+=1
				if m.visibility_range_end>0.0:
					ck(d>m.visibility_range_end,"actual near mesh out of range");near_nodes+=1
	ck(orig==46,"exact original module placement count")
	ck(far_nodes>100 and near_nodes==far_nodes,"real far/near source mesh witnesses")
	var num_colliders=room.find_children("*","CollisionShape3D",true,false).size()
	var num_meshes=room.find_children("*","MeshInstance3D",true,false).size()
	var space=room.get_world_3d().direct_space_state
	var rays=[];var before=[];var clear=0;var blocked=0
	for x in range(25):
		for y in range(17):
			var end=Vector3(-8.+.6*x,3.+.62*y,-57.)
			var p=c.global_position
			var h=hit(p,end,space)
			rays.append([p,end]);before.append(h)
			if h==null:clear+=1
			else:blocked+=1
	ck(clear>20 and blocked>50,"mixed actual original skyline and open sky rays")
	var s=load("res://woldmere_versions/r2/production/PF_URB_WoldmereSkylineWisp_004_DetachedPlacement_R2.tscn") as PackedScene
	ck(s!=null,"new actual native effect scene")
	if not s:quit(3);return
	var aw=s.instantiate();var bw=s.instantiate();room.add_child(aw);room.add_child(bw)
	aw.global_position=Vector3(-5.35,9.04,-44.75);bw.global_position=Vector3(-7,100,-60)
	var a=aw.get_node("RaisedVeil");var b=bw.get_node("RaisedVeil")
	ck(a.global_position.is_equal_approx(Vector3(-5.35,9.8,-44.75)),"native wrapper placement only")
	ck(a.global_position.y-.0821>9.7,"entire original physical support above lower diagnostic roof")
	var mesh=a.get_node("DensityEnvelope")
	var mat=mesh.material_override
	ck(not mesh.visible and not b.get_node("DensityEnvelope").visible,"default off")
	ck(mesh.mesh.size.is_equal_approx(Vector3(5.90,2.05,2.10)) and mesh.position.is_equal_approx(Vector3(1.95,.54,-.21)),"continuous native proxy")
	ck(mat!=b.get_node("DensityEnvelope").material_override,"instance isolation")
	a.play()
	await physics_frame
	ck(mesh.visible and not b.get_node("DensityEnvelope").visible,"independent enable")
	ck(room.find_children("*","CollisionShape3D",true,false).size()==num_colliders,"original bodies unchanged")
	ck(room.find_children("*","MeshInstance3D",true,false).size()==num_meshes+2,"only detached visual proxies")
	for i in rays.size():ck(hit(rays[i][0],rays[i][1],space)==before[i],"real original distant skyline ray unchanged "+str(i))
	ck(a.find_children("*","CollisionObject3D",true,false).size()==0 and a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"no physics/light/audio effect")
	ck(absf(mat.get_shader_parameter("density")-.67)<.00002 and absf(mat.get_shader_parameter("opacity_cap")-.24)<.00002 and absf(mat.get_shader_parameter("period")-12.)<.00001,"actual shader intensity/loop")
	ck(mat.get_shader_parameter("source_linear").is_equal_approx(Vector3(.055,.059,.064)),"registered author colour")
	ck(mat.get_shader_parameter("fade_m").is_equal_approx(Vector2(44,85)),"actual distance visibility bounds")
	a.reduce_motion=true;ck(not mesh.visible,"motion reduction");a.reduce_motion=false;ck(mesh.visible,"restore")
	a.visual_density=0.;ck(not mesh.visible,"zero density");a.visual_density=.67;ck(mesh.visible,"restore density")
	a.lifetime_s=.055;a.play();await create_timer(.15).timeout;ck(not mesh.visible,"finite lifetime")
	var f=FileAccess.open(OS.get_environment("WOLD_OUT"),FileAccess.WRITE)
	var result={"checks":checks,"failures":failures,"original_donor_instances":orig,"real_far_meshes":far_nodes,"unchanged_near_meshes_out_of_range":near_nodes,"actual_skyline_rays_unchanged":rays.size(),"actual_clear_sky_rays_unchanged":clear,"actual_blocked_rays_unchanged":blocked,"original_collision_shapes":num_colliders,"original_mesh_nodes":num_meshes,"scope":"Actual native original Ridgemere/Merrin module diagnostic scene, not recovered J-DISTANT_BUILDING-001. No GPU or gameplay mission claim."}
	f.store_string(JSON.stringify(result,"  "));f.close();print(result);quit(0 if failures.is_empty() else 1)
