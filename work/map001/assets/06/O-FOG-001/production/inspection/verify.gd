extends SceneTree
const HELP = preload("../ApplyFogToCopy.gd")
var failures:Array[String]=[]
var obs={}
func check(n:String,b:bool,v=null)->void:
	if not b:failures.append(n)
	if v!=null:obs[n]=v
func _initialize()->void:
	call_deferred("_run")
func _run()->void:
	var preset:Environment=load("res://ENV_URB_HazeExterior_001.tres")
	var scene_pack:PackedScene=load("res://inspection/depth_fixture.tscn")
	if preset==null or scene_pack==null:
		quit(2);return
	var scene=scene_pack.instantiate()
	root.add_child(scene)
	var world:WorldEnvironment=scene.get_node("BaseEnvironment")
	var base:Environment=world.environment
	# Every non-resource built-in Environment property is compared except exact fog
	# whitelist keys; camera and base environment remain unchanged.
	var before={}
	for rec in base.get_property_list():
		var k=str(rec.name)
		if k.begins_with("resource_") or k=="script" or k.is_empty() or rec.type==TYPE_NIL:continue
		if rec.usage & PROPERTY_USAGE_STORAGE==0:continue
		before[k]=base.get(k)
	var on=HELP.variant_of(base,preset,true)
	var off=HELP.variant_of(base,preset,false)
	check("native_profile_null_safely_rejected",HELP.variant_of(null,preset)==null and HELP.variant_of(base,null)==null)
	check("distinct_native_environment_variants_no_mutation",on!=base and off!=base and off!=on and world.environment==base and not base.fog_enabled)
	check("real_native_fog_profile",on.fog_enabled and not off.fog_enabled and on.fog_mode==Environment.FOG_MODE_DEPTH and abs(on.fog_density-.24)<.0001 and abs(on.fog_depth_begin-14.)<.0001 and abs(on.fog_depth_end-110.)<.0001 and abs(on.fog_depth_curve-1.4)<.0001 and abs(on.fog_sky_affect-.35)<.0001 and on.fog_light_color.is_equal_approx(Color(.58,.63,.67,1)),{"mode":on.fog_mode,"density":on.fog_density,"begin":on.fog_depth_begin,"end":on.fog_depth_end,"curve":on.fog_depth_curve,"sky_affect":on.fog_sky_affect,"light_color":[on.fog_light_color.r,on.fog_light_color.g,on.fog_light_color.b]})
	var base_unchanged=true
	var preserved_nonfog=true
	var non_fog_count=0
	var altered_nonfog=[]
	for k in before.keys():
		base_unchanged=base_unchanged and base.get(k)==before[k]
		if k=="fog_enabled" or k in HELP.FOG_KEYS:continue
		non_fog_count+=1
		if on.get(k)!=before[k] or off.get(k)!=before[k]:
			preserved_nonfog=false;altered_nonfog.append(k)
	check("all_native_stored_nonfog_properties_preserved",base_unchanged and preserved_nonfog,{"tested_nonfog_properties":non_fog_count,"changed_nonfog_properties":altered_nonfog,"original_unchanged":base_unchanged})
	check("no_volumetric_or_unreviewed_height_fog_enabled",not on.volumetric_fog_enabled and not off.volumetric_fog_enabled and on.fog_height_density==0.0 and on.fog_aerial_perspective==0.0 and on.fog_sun_scatter==0.0)
	var eye:Camera3D=scene.get_node("Eye155")
	var expected=[8.,28.,65.,110.]
	var frusta=[]
	for i in range(expected.size()):
		var n=scene.get_node("D"+str(int(expected[i])))
		var depth=(-(eye.global_basis.z)).dot(n.global_position-eye.global_position)
		var visible=eye.is_position_in_frustum(n.global_position)
		var entire_sample=true
		for child in n.find_children("*","MeshInstance3D",true,false):
			var box: AABB=child.global_transform*child.mesh.get_aabb()
			for j in range(8):
				entire_sample=entire_sample and eye.is_position_in_frustum(box.get_endpoint(j))
		frusta.append({"expected_camera_depth_m":expected[i],"actual_native_depth_m":depth,"position_in_actual_frustum":visible,"all_actual_sample_bounds_visible":entire_sample})
		check("real_distance_plate_%d"%i,abs(depth-expected[i])<.001 and visible and entire_sample)
	check("all_distance_plate_actual_receiver_positions",true,frusta)
	var bad:Environment=preset.duplicate()
	bad.fog_density=.85
	var high=HELP.variant_of(base,bad,true)
	check("deliberate_exaggerated_clone_distinct_and_rejected",high.fog_density>.8 and on.fog_density<.25 and abs(preset.fog_density-.24)<.0001 and high!=on)
	# Controlled data-only WorldEnvironment pointer swap and restore (detached fixture).
	world.environment=on
	var live=world.environment==on
	world.environment=off
	var inactive=world.environment==off and not world.environment.fog_enabled
	world.environment=base
	check("detached_worldenvironment_off_on_restore_pointer",live and inactive and world.environment==base and base_unchanged)
	var data={"asset_id":"O-FOG-001","native_engine":Engine.get_version_info()["string"],"display_driver":DisplayServer.get_name(),"project_renderer":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"pass":failures.is_empty(),"failures":failures,"observations":obs,"scope":"Actual native Environment data, duplicate/whitelist/restoration and diagnostic distance plate positions only. No native rendered fog, brightness, visibility, GI, volumetric beams, actual map or target GPU claim."}
	var out=OS.get_environment("FOG_RESULT")
	if out!="":
		var f=FileAccess.open(out,FileAccess.WRITE)
		if f:f.store_string(JSON.stringify(data,"  ")+"\n");f.close()
	print(JSON.stringify(data,"  "))
	scene.queue_free()
	quit(0 if failures.is_empty() else 1)
