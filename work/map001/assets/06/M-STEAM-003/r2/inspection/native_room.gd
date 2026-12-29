extends SceneTree
var checks=0
var failures=[]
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
	var receiver=room.get_node("MerrinCeiling")
	ck(receiver.scene_file_path.ends_with("PF_URB_MerrinRoundServiceCeiling_002.tscn"),"original receiving ceiling")
	var marker=receiver.get_node("ActualRoundMountDatum")
	var origin=marker.global_position
	ck(origin.is_equal_approx(Vector3(2,3,-2)) and abs(marker.get_meta("clear_diameter_m")-.116)<.0001,"actual registered passive round seat")
	var space=room.get_world_3d().direct_space_state
	var rays=[];var before=[]
	var hole_clear=0;var ring_solid=0
	for ix in range(9):
		for iz in range(9):
			var dx=(ix-4)*.021;var dz=(iz-4)*.021
			var p=origin+Vector3(dx,-.23,dz);var q=origin+Vector3(dx,.18,dz)
			var fact=hit(p,q,space)
			rays.append([p,q]);before.append(fact)
			var rr=sqrt(dx*dx+dz*dz)
			if rr<.045:
				ck(fact==null,"real original aperture interior")
				if fact==null:hole_clear+=1
			if rr>.067:
				ck(fact!=null,"actual original ring geometry")
				if fact!=null:ring_solid+=1
	var portal_count=0
	for x in range(13):
		for y in range(17):
			var p=Vector3(1.24+.12*x,.25+.10*y,.65);var q=Vector3(1.24+.12*x,.25+.10*y,-.71)
			rays.append([p,q]);before.append(hit(p,q,space));portal_count+=1
	var original_colliders=room.find_children("*","CollisionShape3D",true,false).size()
	var original_meshes=room.find_children("*","MeshInstance3D",true,false).size()
	var s=load("res://larkmere_r2/PF_URB_LarkmereSeatVeil_003_R2.tscn") as PackedScene
	if not s:quit(2);return
	var a=s.instantiate();var b=s.instantiate();room.add_child(a);room.add_child(b)
	a.global_position=origin+Vector3(0,-.015,0);b.global_position=Vector3(0,10,0)
	var mesh=a.get_node("DensityEnvelope")
	var mat=mesh.material_override
	ck(not mesh.visible and not b.get_node("DensityEnvelope").visible,"default disabled and isolated")
	ck(mesh.mesh.size.is_equal_approx(Vector3(.72,.30,.35)) and mesh.position.is_equal_approx(Vector3(.205,-.078,.035)),"actual native support proxy")
	ck(mat!=b.get_node("DensityEnvelope").material_override,"local shader state")
	ck(a.find_children("*","CollisionObject3D",true,false).size()==0 and a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"no game collision/light/audio")
	a.play()
	await physics_frame
	ck(mesh.visible and not b.get_node("DensityEnvelope").visible,"active only target instance")
	ck(room.find_children("*","CollisionShape3D",true,false).size()==original_colliders,"all original colliders unchanged")
	ck(room.find_children("*","MeshInstance3D",true,false).size()==original_meshes+2,"two display-only test proxies")
	for i in rays.size():ck(hit(rays[i][0],rays[i][1],space)==before[i],"actual original feature/door ray unchanged "+str(i))
	ck(mat.get_shader_parameter("veil_source_linear").is_equal_approx(Vector3(.26,.24,.205)),"actual author tone")
	ck(absf(mat.get_shader_parameter("density")-2.2)<.00002 and absf(mat.get_shader_parameter("opacity_cap")-.18)<.00002 and absf(mat.get_shader_parameter("period")-8.)<.00001,"actual native uniforms")
	a.reduce_motion=true;ck(not mesh.visible,"motion reduction");a.reduce_motion=false;ck(mesh.visible,"restore")
	a.visual_density=0.;ck(not mesh.visible,"zero effect");a.visual_density=2.2;ck(mesh.visible,"restore density")
	a.fade_distances_m=Vector2(0,0)
	ck(mesh.visibility_range_end==4.0,"valid bounded range");a.fade_distances_m=Vector2(7,16)
	a.lifetime_s=.06;a.play();await create_timer(.15).timeout;ck(not mesh.visible,"finite opt-in deadline")
	ck(hole_clear>5 and ring_solid>30,"real functional aperture and negative controls")
	var f=FileAccess.open(OS.get_environment("LARK_OUT"),FileAccess.WRITE)
	var out={"checks":checks,"failures":failures,"original_socket_open_core_rays":hole_clear,"original_solid_ring_rays":ring_solid,"original_total_rays_unchanged":rays.size(),"actual_door_rays_unchanged":portal_count,"actual_ceiling_rays_unchanged":81,"original_collision_shapes":original_colliders,"original_mesh_nodes":original_meshes,"actual_engine":Engine.get_version_info().string,"scope":"Exact original passive room socket and doorway collision, real native effect scene + parameters. Not actual GPU or physical gas."}
	f.store_string(JSON.stringify(out,"  "));f.close();print(out);quit(0 if failures.is_empty() else 1)
