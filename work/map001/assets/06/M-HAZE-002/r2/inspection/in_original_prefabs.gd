extends SceneTree
var n=0
var errs:Array=[]
var target=OS.get_environment("DRESSED_ROOT")
func ck(a:bool,s:String):n+=1;if not a:errs.append(s)
func fingerprint(scene):
	var data={}
	for m in scene.find_children("*","MeshInstance3D",true,false):
		var materials=[]
		if m.mesh:
			for i in m.mesh.get_surface_count():
				var mat=m.get_active_material(i);materials.append(mat.get_instance_id() if mat else 0)
		data[scene.get_path_to(m)]=[m.mesh.get_instance_id() if m.mesh else 0,m.global_transform,materials]
	return data
func idset(node,cls):
	var res=[]
	for e in node.find_children("*",cls,true,false):res.append(e.get_instance_id())
	return res
func _initialize():call_deferred("run")
func run():
	var anchor=Node3D.new();root.add_child(anchor)
	var courtyard=load("res://receiver-fixture.tscn").instantiate();anchor.add_child(courtyard)
	var env:Environment=load("res://profiles/r2/production/ENV_URB_OvercastCourtyard_001_R2.tres")
	var we=WorldEnvironment.new();we.environment=env;anchor.add_child(we)
	var cam=Camera3D.new();cam.attributes=load("res://profiles/r1/production/CAM_URB_OvercastBaseline_001.tres");anchor.add_child(cam);cam.position=Vector3(-.8,1.62,-.7);cam.look_at(Vector3(2.9,1.50,-9.8));cam.current=true
	await process_frame
	var before=fingerprint(courtyard);var collision=idset(courtyard,"CollisionObject3D");var attr=cam.attributes;var sky=env.sky
	ck(courtyard.get_child_count()==24 and before.size()==138 and collision.size()==60,"actual complete original prefabs: 24 roots, 138 mesh instances, 60 original collision bodies")
	ck(env.tonemap_exposure==3.0 and sky.sky_material is ShaderMaterial and attr!=null,"original Overcourt R2 sky, fixed camera and exposure left intact")
	var PF=load(target+"/r2/production/PF_URB_MarshbankCourtInversion_002.tscn");var field=PF.instantiate();anchor.add_child(field);field.position=Vector3(.45,0,-7.65)
	var surf=field.get_node("Envelope");ck(surf.global_position.distance_to(Vector3(.45,.52,-7.65))<.000001,"under first-person windows at correct physical center")
	ck(surf.visible and surf.material_override.get_shader_parameter("knot_11").y>.12,"actual R2 spatial light active in loaded court")
	for visible in [false,true,false,true]:
		field.effect_enabled=visible
		await process_frame
		ck(surf.visible==visible,"reversible effect toggle")
		ck(before==fingerprint(courtyard),"actual original mesh, bound materials and transforms unchanged")
		ck(collision==idset(courtyard,"CollisionObject3D"),"original collision objects unchanged")
		ck(we.environment==env and env.sky==sky and cam.attributes==attr,"existing local environment/camera unaffected")
	ck(field.find_children("*","AudioStreamPlayer3D",true,false).is_empty() and field.find_children("*","Light3D",true,false).is_empty(),"no sound or new direct light")
	var slots=0;var active=0
	for v in before.values():
		for m in v[2]:
			slots+=1
			if m:active+=1
	var f:=FileAccess.open(OS.get_environment("DRESSED_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"M-HAZE-002 R2","engine":Engine.get_version_info().string,"checks":n,"failures":errs,"original_prefab_instances":courtyard.get_child_count(),"original_mesh_instances":before.size(),"original_collision_objects":collision.size(),"original_surface_slots":slots,"original_slots_with_material":active,"r2_checked_toggle_states":4,"dressed_original_geometry_material_and_camera_world_identities_unchanged":true,"native_framebuffer_test":false},"  ")+"\n");print(n," ",errs);quit(0 if errs.is_empty() else 1)
