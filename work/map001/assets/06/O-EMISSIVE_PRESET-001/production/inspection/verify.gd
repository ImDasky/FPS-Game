extends SceneTree
var failures:Array[String]=[]
var observations={}
func check(label:String,ok:bool,v=null)->void:
	if not ok:failures.append(label)
	if v!=null:observations[label]=v
func _initialize()->void:call_deferred("_run")
func _run()->void:
	var path="res://MAT_URB_InteriorSoftPanel_001.tres"
	var m:StandardMaterial3D=load(path)
	var packed:PackedScene=load("res://inspection/receiver.tscn")
	if m==null or packed==null:
		printerr("FAIL: original native material or fixture missing")
		quit(1)
		return
	var scene:Node3D=packed.instantiate()
	root.add_child(scene)
	var p:MeshInstance3D=scene.get_node("PanelCoupon")
	var frame:MeshInstance3D=scene.get_node("DiagnosticFrame")
	var active=p.get_active_material(0)
	check("actual_native_material_bound_to_coupon",active==m and m is StandardMaterial3D and m.resource_path==path)
	check("opaque_diffuse_no_metal_or_unlit",m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and m.shading_mode==BaseMaterial3D.SHADING_MODE_PER_PIXEL and abs(m.metallic)<.0001 and abs(m.roughness-.53)<.0001)
	check("actual_source_albedo",m.albedo_color.is_equal_approx(Color(.53,.525,.49,1)),[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b])
	check("emissive_colour_neutral_and_low_preset",m.emission_enabled and m.emission.is_equal_approx(Color(.81,.79,.74,1)) and abs(m.emission_energy_multiplier-.22)<.0001 and int(m.emission_operator)==0,{"colour":[m.emission.r,m.emission.g,m.emission.b],"multiplier":m.emission_energy_multiplier,"operator":m.emission_operator})
	check("no_external_map_or_emissive_texture_dependency",m.albedo_texture==null and m.emission_texture==null and m.normal_texture==null and m.roughness_texture==null and m.metallic_texture==null)
	check("no_native_lights_or_collision_or_game_scripts",scene.find_children("*","Light3D",true,false).is_empty() and scene.find_children("*","CollisionObject3D",true,false).is_empty() and scene.get_script()==null)
	var pv:Array=p.mesh.surface_get_arrays(0)
	var count=pv[Mesh.ARRAY_INDEX].size()/3
	check("actual_coupon_mesh_geometry_uv_normals",count==76 and pv[Mesh.ARRAY_VERTEX].size()==pv[Mesh.ARRAY_NORMAL].size() and pv[Mesh.ARRAY_VERTEX].size()==pv[Mesh.ARRAY_TEX_UV].size(),{"triangles":count,"bounds_m":str(p.mesh.get_aabb())})
	var srcbox=p.global_transform*p.mesh.get_aabb()
	var fb=frame.global_transform*frame.mesh.get_aabb()
	check("actual_coupon_frame_seat",abs(srcbox.position.z-fb.end.z)<.0001 and srcbox.position.x>fb.position.x and srcbox.end.x<fb.end.x and srcbox.position.y>fb.position.y and srcbox.end.y<fb.end.y)
	var env=scene.get_node("FixedAmbient").environment
	var snap=m.emission_energy_multiplier
	var off:StandardMaterial3D=m.duplicate()
	off.emission_enabled=false
	p.material_override=off
	check("explicit_material_off_control",p.get_active_material(0)==off and not off.emission_enabled and m.emission_enabled and abs(m.emission_energy_multiplier-snap)<.0001 and off.albedo_color==m.albedo_color and is_equal_approx(off.roughness,m.roughness) and scene.get_node("FixedAmbient").environment==env)
	var exaggerated:StandardMaterial3D=m.duplicate()
	exaggerated.emission_energy_multiplier=1.6
	p.material_override=exaggerated
	check("deliberate_high_emission_rejected_against_low_preset",exaggerated.emission_energy_multiplier>m.emission_energy_multiplier*7 and p.get_active_material(0)==exaggerated and m.emission_energy_multiplier<.24 and m.emission_enabled and scene.get_node("FixedAmbient").environment==env,{"wrong":exaggerated.emission_energy_multiplier,"source_original":m.emission_energy_multiplier})
	p.material_override=m
	check("restored_exact_source_and_environment",p.get_active_material(0)==m and scene.get_node("FixedAmbient").environment==env and m.emission_enabled and abs(m.emission_energy_multiplier-snap)<.0001)
	var eye:Camera3D=scene.get_node("Eye155")
	check("actual_eye_height_and_target_frustum",abs(eye.global_position.y-1.55)<.0001 and eye.is_position_in_frustum(p.global_position))
	var result={"asset_id":"O-EMISSIVE_PRESET-001","engine":Engine.get_version_info()["string"],"display":DisplayServer.get_name(),"pass":failures.is_empty(),"failures":failures,"observations":observations,"scope":"Actual standalone native opaque material binding, parameters, explicit material duplicates/off/overbright negative, diagnostic coupon fit and no Light3D or collision. No real native display, brightness measurement, emissive GI, signage or gameplay claim."}
	var out=OS.get_environment("EMISSIVE_RESULT")
	if out!="":
		var f=FileAccess.open(out,FileAccess.WRITE)
		if f:f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
	print(JSON.stringify(result,"  "))
	scene.queue_free();quit(0 if failures.is_empty() else 1)
