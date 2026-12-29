extends SceneTree
var n=0
var errors:Array=[]
var sampled:Dictionary={}
var path=OS.get_environment("RADIANCE_ROOT")
func ok(b:bool,s:String):n+=1;if not b:errors.append(s)
func _initialize():call_deferred("run")
func vect(a)->Vector3:return Vector3(a[0],a[1],a[2])
func run():
	var bed=Node3D.new();root.add_child(bed)
	var controls=JSON.parse_string(FileAccess.get_file_as_string("res://measurement.json"))
	var rp=load(path+"/r1/production/PF_URB_MarshbankCourtInversion_002.tscn");var pp=load(path+"/r2/production/PF_URB_MarshbankCourtInversion_002.tscn")
	ok(rp is PackedScene and pp is PackedScene,"both native revisions load")
	var old=rp.instantiate();var now=pp.instantiate();var other=pp.instantiate();for obj in [old,now,other]:bed.add_child(obj)
	var shell:MeshInstance3D=now.get_node("Envelope");var prior:MeshInstance3D=old.get_node("Envelope");var nm:ShaderMaterial=shell.material_override;var om:ShaderMaterial=prior.material_override
	ok(now.get_script()==old.get_script(),"actual R1 lifetime and geometry logic inherited");ok(shell.mesh==prior.mesh,"actual same original proxy resource on both revisions");ok(shell.transform.is_equal_approx(prior.transform),"physical height/footprint unchanged")
	ok(shell.visibility_range_end==prior.visibility_range_end and shell.visibility_range_end==33.0,"same physical cull")
	ok(shell.gi_mode==prior.gi_mode and shell.cast_shadow==prior.cast_shadow,"no new lights or dark blockers")
	for p in ["half_extent_m","base_offset_m","distance_fade_m","extinction_per_m","maximum_opacity","lifetime_s","effect_enabled"]:
		ok(old.get(p)==now.get(p),"identical receiver property "+p)
	ok(om.shader!=nm.shader and nm.shader.code.contains("court_light(q.xz)"),"R2 genuinely uses new nine-knot spatial transport")
	ok(nm.shader.code.contains("hint_depth_texture") and nm.shader.code.contains("linear_to_compat_srgb") and nm.shader.code.contains("RENDERER_COMPATIBILITY"),"opaque-depth and working-space contracts present")
	ok(not nm.shader.code.contains("uniform vec4 air_radiance"),"no old flat source")
	var minv=Vector3.ONE;var maxv=Vector3.ZERO
	for p in controls.nodes_z_major_x_minor:
		var expected=vect(p.linear_incident_rgb);var actual=nm.get_shader_parameter(p.id)
		ok(typeof(actual)==TYPE_VECTOR3,p.id+" exists as native vector3")
		if typeof(actual)!=TYPE_VECTOR3:continue
		ok(actual.distance_to(expected)<.000001,p.id+" precise native measured value")
		ok(actual.x>0 and actual.y>0 and actual.z>0 and actual.x<.4 and actual.y<.41 and actual.z<.46,p.id+" finite physically bracketed")
		ok(p.max_second_sampling_delta<.001,p.id+" angular convergence")
		sampled[p.id]=[actual.x,actual.y,actual.z]
		minv=minv.min(actual);maxv=maxv.max(actual)
	ok(sampled.size()==9,"all nine stored incident values");ok((maxv-minv).length()>.06,"calibrated site-to-site variation, not a flat recolor")
	var m2=other.get_node("Envelope").material_override
	ok(m2!=nm,"instances independent")
	m2.set_shader_parameter("knot_11",Vector3(.24,.16,.06))
	ok(nm.get_shader_parameter("knot_11").distance_to(vect(sampled.knot_11))<.000001,"edit local optics only")
	other.extinction_per_m=0.;ok(not other.get_node("Envelope").visible and shell.visible,"independent opt-out still works")
	now.effect_enabled=false;ok(not shell.visible,"native global disable not required")
	now.effect_enabled=true;now.lifetime_s=.015;await create_timer(.08).timeout;ok(not now.effect_enabled and not shell.visible,"inherited finite deadline")
	ok(prior.visible,"R1 remains open after R2 expires")
	ok(now.find_children("*","CollisionObject3D",true,false).is_empty() and now.find_children("*","WorldEnvironment",true,false).is_empty(),"no world/collision edits")
	var f=FileAccess.open(OS.get_environment("RADIANCE_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"M-HAZE-002 R2","engine":Engine.get_version_info().string,"host":path,"checks":n,"failures":errors,"engine_readback_scene_linear":sampled,"r1_r2_geometry_and_controls_unchanged":true,"actual_native_gpu_pixels":false},"  ")+"\n");print(n," ",errors);quit(0 if errors.is_empty() else 1)
