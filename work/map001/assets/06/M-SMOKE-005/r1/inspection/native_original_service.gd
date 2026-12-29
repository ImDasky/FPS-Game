extends SceneTree
var checks=0;var failures=[]
func ck(v:bool,label:String):
	checks+=1
	if not v:failures.append(label)
func ray(a:Vector3,b:Vector3,space:PhysicsDirectSpaceState3D):
	var q=PhysicsRayQueryParameters3D.create(a,b);q.hit_from_inside=true
	var h=space.intersect_ray(q);return null if h.is_empty() else h.position
func _initialize():run.call_deferred()
func run():
	var room=load("res://PF_CressetPointedAssembly_009.tscn").instantiate();root.add_child(room)
	await physics_frame;await physics_frame
	var c=room.get_node("Cresset")
	ck(c.scene_file_path.ends_with("PointedR2/PF_URB_CressetYardSourcePointed_009.tscn"),"exact original actual pointed receiver")
	var space=room.get_world_3d().direct_space_state
	var orig_col=room.find_children("*","CollisionShape3D",true,false).size()
	var orig_mesh=room.find_children("*","MeshInstance3D",true,false).size()
	var before=[];var rays=[];var face=0;var deep=0
	for x in range(17):
		for y in range(13):
			var p=Vector3(.12+.235*x,.28+.205*y,1.2);var q=Vector3(p.x,p.y,-1.4);var h=ray(p,q,space)
			rays.append([p,q]);before.append(h)
			if h!=null:
				if h.z>.0:face+=1
				if h.z<-.45:deep+=1
	ck(face>15 and deep>60,"actual original cast side returns and deep blind back")
	var pivot=Vector3(1.30,2.53,-.64)
	ck(ray(pivot,Vector3(pivot.x,pivot.y,1.2),space)==null,"actual source pivot clear toward service exterior")
	var back=ray(pivot,Vector3(pivot.x,pivot.y,-1.3),space)
	ck(back!=null and back.z<-.64,"actual original brick back physically exists behind decorative source")
	var s=load("res://marnell/PF_URB_MarnellRecessWisp_005.tscn") as PackedScene
	if not s:quit(2);return
	var a=s.instantiate();var b=s.instantiate();room.add_child(a);room.add_child(b);a.global_position=pivot;b.global_position=pivot+Vector3(8,8,8)
	var mesh=a.get_node("DensityEnvelope");var mat=mesh.material_override
	ck(mesh.mesh.size.is_equal_approx(Vector3(1.65,.72,1.55)) and mesh.position.is_equal_approx(Vector3(.50,.16,.43)),"exact authored native bounds")
	ck(mat!=b.get_node("DensityEnvelope").material_override,"independent material")
	ck(not mesh.visible and not b.get_node("DensityEnvelope").visible,"default off")
	ck(a.find_children("*","CollisionObject3D",true,false).size()==0 and a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"no physical or emitted effect")
	a.play()
	await physics_frame
	ck(mesh.visible and not b.get_node("DensityEnvelope").visible,"isolated production opt-in")
	ck(room.find_children("*","CollisionShape3D",true,false).size()==orig_col and room.find_children("*","MeshInstance3D",true,false).size()==orig_mesh+2,"actual original mesh/collision nodes unchanged")
	for i in rays.size():ck(ray(rays[i][0],rays[i][1],space)==before[i],"actual exterior source cast/brick ray unchanged")
	ck(mat.get_shader_parameter("art_tone_linear").is_equal_approx(Vector3(.24,.215,.18)),"authored native linear tone")
	ck(absf(mat.get_shader_parameter("density")-.95)<.00002 and absf(mat.get_shader_parameter("opacity_cap")-.23)<.00002 and absf(mat.get_shader_parameter("period")-10.)<.00002,"actual native optical controls")
	ck(mat.get_shader_parameter("fade_m").is_equal_approx(Vector2(16,34)),"actual medium/far fade")
	a.reduce_motion=true;ck(not mesh.visible,"reduced motion");a.reduce_motion=false;ck(mesh.visible,"restore")
	a.visual_density=0.;ck(not mesh.visible,"zero density");a.visual_density=.95;ck(mesh.visible,"restore density")
	a.lifetime_s=.06;a.play();await create_timer(.15).timeout;ck(not mesh.visible,"finite deadline")
	var out={"checks":checks,"failures":failures,"actual_recess_and_cheek_rays_unchanged":rays.size(),"actual_deep_hits":deep,"actual_cast_side_front_hits":face,"original_collision_shapes":orig_col,"original_mesh_nodes":orig_mesh,"actual_original_brick_back_hit_xyz":[back.x,back.y,back.z] if back!=null else [],"scope":"Actual original Cresset pointed masonry and loading recess receiver, exact native effect resource and geometry state. No actual GPU/combustion."}
	var f=FileAccess.open(OS.get_environment("MARNELL_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close();print(out);quit(0 if failures.is_empty() else 1)
