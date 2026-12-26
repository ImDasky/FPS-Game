extends SceneTree
var all := 0
var bad := []
func ck(q: bool, why: String):
	all += 1
	if not q: bad.append(why)
func snap(v: Object) -> Dictionary:
	var out = {}
	for prop in v.get_property_list():
		var n := String(prop.name)
		if int(prop.usage) & PROPERTY_USAGE_STORAGE and prop.type != TYPE_NIL and n != "script" and not n.begins_with("resource_") and not n.begins_with("metadata/"):
			out[n] = v.get(prop.name)
	return out
func _initialize(): call_deferred("inspect")
func inspect():
	var stem := OS.get_environment("EXPOSURE_002_ROOT")
	var pr = load(stem + "/EXP_URB_DimWorkshop_DaylightAnchor_002.tres")
	var slice = load("res://fixture/exact_relay_slice.tscn").instantiate()
	root.add_child(slice)
	var envs = slice.find_children("*","WorldEnvironment",true,false)
	if envs.size()!=1 or pr==null: push_error("Pinned real receiver / preset missing");quit(2);return
	var world = envs[0]
	var host: Environment = world.environment
	var cams = slice.find_children("*","Camera3D",true,false)
	if cams.size()!=1:push_error("Real pilot PreviewCamera missing");quit(2);return
	var original_camera = cams[0];var actual_state=snap(original_camera)
	var original_camera_attributes=original_camera.attributes;var world_attributes=world.camera_attributes
	# Add an independent camera witness if the original slice does not contain one.
	var witness = Camera3D.new();witness.attributes=CameraAttributesPractical.new()
	witness.attributes.exposure_multiplier=1.26;witness.fov=67;witness.near=.14;witness.far=88
	root.add_child(witness)
	var camera_attrs = witness.attributes
	var camera_snapshot=snap(camera_attrs);var camera_keys=snap(witness)
	var orig = snap(host)
	ck(host.tonemap_mode==Environment.TONE_MAPPER_FILMIC and is_equal_approx(host.tonemap_exposure,1.) and is_equal_approx(host.tonemap_white,1.),"exact archived game slice has Filmic / unity exposure / white")
	ck(host.background_color.is_equal_approx(Color(.49,.58,.62,1)) and is_equal_approx(host.ambient_light_energy,.71),"real native scene has intended day profile, not handmade proxy")
	ck(is_equal_approx(pr.lift_ev,0.5849625),"native profile exposes original fixed 0.585 EV")
	var v:Environment=pr.variant_of(host)
	var half:Environment=pr.variant_of(host,.5)
	var off:Environment=pr.variant_of(host,0.)
	if v==null or half==null or off==null:push_error("Working profile failed");quit(3);return
	ck(v!=host and half!=v and off!=v and world.environment==host,"detached copies, world not silently replaced")
	ck(is_equal_approx(v.tonemap_exposure,1.5) and is_equal_approx(v.tonemap_white,1.5),"paired 1.5 receiver exposure and Filmic white")
	ck(is_equal_approx(half.tonemap_exposure,sqrt(1.5)) and is_equal_approx(half.tonemap_white,sqrt(1.5)),"half strength interpolates in stops; paired ratio invariant")
	ck(is_equal_approx(off.tonemap_exposure,host.tonemap_exposure) and is_equal_approx(off.tonemap_white,host.tonemap_white),"zero is no exposure or white change")
	var tested=0;var altered=[]
	for k in orig:
		if k not in ["tonemap_exposure","tonemap_white"]:
			tested+=1
			if v.get(k)!=orig[k] or half.get(k)!=orig[k] or off.get(k)!=orig[k]: altered.append(k)
	ck(tested>=83 and altered.is_empty() and snap(host)==orig,"all stored non-pair properties and source stayed unchanged")
	ck(not host.has_meta(pr.PRIVATE_MARK) and v.has_meta(pr.PRIVATE_MARK) and pr.variant_of(v)==null,"second application rejected; original not marked")
	ck(pr.variant_of(null)==null and pr.variant_of(host,NAN)==null and pr.variant_of(host,INF)==null and pr.variant_of(host,-.1)==null and pr.variant_of(host,1.1)==null,"null/nonfinite/out-of-range rejected")
	var wrong=host.duplicate(false) as Environment;wrong.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	ck(pr.variant_of(wrong)==null,"would not silently switch a linear renderer to Filmic")
	wrong.tonemap_mode=Environment.TONE_MAPPER_ACES;ck(pr.variant_of(wrong)==null,"ACES not calibrated/accepted")
	wrong.tonemap_mode=Environment.TONE_MAPPER_AGX;ck(pr.variant_of(wrong)==null,"AgX not calibrated/accepted")
	var dup=pr.duplicate() as Resource;dup.lift_ev=0.;ck(dup.variant_of(host)==null and is_equal_approx(pr.lift_ev,.5849625),"invalid altered profile rejected, original unchanged")
	var hosts=[];var measured=[]
	for pair in [[.64,2.4],[1.3,3.2],[2.0,6.]]:
		var h2=host.duplicate(false) as Environment;h2.tonemap_exposure=pair[0];h2.tonemap_white=pair[1]
		h2.adjustment_enabled=true;h2.adjustment_brightness=.96;h2.adjustment_saturation=.82
		var live=h2.duplicate(false) as Environment
		var grade=GradientTexture1D.new();live.adjustment_color_correction=grade
		var i:Environment=pr.variant_of(live)
		ck(i!=null and i!=live,"alternate host yields detached variant")
		ck(is_equal_approx(i.tonemap_exposure/live.tonemap_exposure,1.5) and is_equal_approx(i.tonemap_white/live.tonemap_white,1.5),"paired relative not fixed global values "+str(pair))
		ck(is_equal_approx(i.tonemap_white/i.tonemap_exposure,live.tonemap_white/live.tonemap_exposure),"white input invariance "+str(pair))
		ck(i.adjustment_color_correction==grade and i.adjustment_enabled and is_equal_approx(i.adjustment_saturation,.82) and is_equal_approx(i.adjustment_brightness,.96),"preserves live host grade and BCS")
		hosts.append([live.tonemap_exposure,live.tonemap_white]);measured.append([i.tonemap_exposure,i.tonemap_white])
	world.environment=v
	ck(world.environment==v and witness.attributes==camera_attrs and snap(camera_attrs)==camera_snapshot and snap(witness)==camera_keys,"detached native binding leaves camera state and attributes intact")
	ck(snap(original_camera)==actual_state and original_camera.attributes==original_camera_attributes and world.camera_attributes==world_attributes,"actual 70-degree archived pilot preview camera and world attributes untouched even when variant bound")
	ck(is_equal_approx(original_camera.fov,70.) and original_camera.position.is_equal_approx(Vector3(-.6,1.55,9.)),"camera is the pinned participant, not a proxy")
	world.environment=host
	ck(world.environment==host and snap(host)==orig and not host.has_meta(pr.PRIVATE_MARK),"original restored after test; no source or camera edits")
	var out={"asset":"O-EXPOSURE-002","revision":"R1","engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),"method":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"scope":"native isolated copies and restoration on actual unchanged source slice; not GPU pixels, map integration or gameplay/performance","source_env_properties":orig.size(),"unaffected_properties":tested,"altered_unexpected":altered,"camera_witness_attributes_checked":camera_snapshot.size(),"cameras_in_existing_slice":cams.size(),"actual_camera_properties_unchanged":actual_state.size(),"previous_exposure_white":[host.tonemap_exposure,host.tonemap_white],"half_exposure_white":[half.tonemap_exposure,half.tonemap_white],"candidate_exposure_white":[v.tonemap_exposure,v.tonemap_white],"source_host_examples":hosts,"candidate_examples":measured,"checks":all,"failures":bad}
	var file=FileAccess.open(OS.get_environment("EXPOSURE_002_RESULT"),FileAccess.WRITE);file.store_string(JSON.stringify(out,"  ")+"\n");file.close()
	print("PAIR_002 ",all," ",bad," preserved ",tested)
	root.remove_child(slice);slice.free();witness.free();quit(0 if bad.is_empty() else 1)
