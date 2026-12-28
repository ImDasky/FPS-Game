extends SceneTree
var n=0
var bad=[]
func gate(x:bool,k:String):
	n+=1
	if not x:bad.append(k)
func snap(o):
	var d={}
	for v in o.get_property_list():
		var name=String(v.name)
		if int(v.usage)&PROPERTY_USAGE_STORAGE and v.type!=TYPE_NIL and name!="script" and not name.begins_with("resource_"):
			d[name]=o.get(name)
	return d
func _initialize():call_deferred("go")
func go():
	var dir=OS.get_environment("KH_PATH")
	var lut=load(dir+"/LUT_URB_KestrelHouse_PlasterDusk_002.tres")
	var adapter=load("res://old/ApplySdrGradeToCopy.gd")
	var pair=load("res://daylight/EXP_URB_DimWorkshop_DaylightAnchor_002.tres")
	var pilot=load("res://fixture/relay_slice.tscn").instantiate()
	root.add_child(pilot)
	var world=pilot.find_children("*","WorldEnvironment",true,false)[0]
	var camera=pilot.find_children("*","Camera3D",true,false)[0]
	var origin=world.environment;var before=snap(origin);var cam=snap(camera)
	var examined=0
	for strength in [0.,.25,.5,.75,1.]:
		var only_e=pair.variant_of(origin,strength)
		var only_g=adapter.variant_of(origin,lut)
		var then_g=adapter.variant_of(only_e,lut)
		var then_e=pair.variant_of(only_g,strength)
		if only_e==null or only_g==null or then_g==null or then_e==null:
			push_error("Original source, native managed grade or explicit pairing missing");quit(2);return
		gate(then_e!=origin and then_g!=origin and then_e!=then_g,"two separate copies")
		gate(then_g.has_meta(pair.PRIVATE_MARK) and then_e.has_meta(pair.PRIVATE_MARK),"exposure ownership preserved through both clone paths")
		gate(then_g.adjustment_enabled and then_g.adjustment_color_correction==lut and then_e.adjustment_color_correction==lut,"same actual native LUT in both orders")
		gate(is_equal_approx(then_g.tonemap_exposure,pow(1.5,strength)) and is_equal_approx(then_e.tonemap_white,pow(1.5,strength)),"paired physical exposure+white behavior at actual strength")
		var a=snap(then_e);var b=snap(then_g);var diff=[]
		for k in before:
			if a[k]!=b[k]:diff.append(k)
		examined+=before.size()
		gate(diff.is_empty(),"every stored property agrees at this strength")
		gate(then_g.tonemap_mode==origin.tonemap_mode and then_e.tonemap_mode==origin.tonemap_mode and not origin.has_meta(pair.PRIVATE_MARK),"no receiver or tone-mapper edits")
		gate(pair.variant_of(then_e)==null and pair.variant_of(then_g)==null and adapter.variant_of(then_e,lut)==null and adapter.variant_of(then_g,lut)==null,"double-application controls rejected for both functions")
		world.environment=then_g
		gate(world.environment.adjustment_color_correction==lut and snap(camera)==cam,"actual receiver binding preserves all camera fields")
		world.environment=origin
		gate(world.environment==origin and snap(origin)==before and not only_e.adjustment_enabled and not only_g.has_meta(pair.PRIVATE_MARK),"restore exact source and leave single-stage inputs untouched")
	var q={"asset":"O-COLOR_GRADE-002 recovery R2 × archived O-EXPOSURE-002","source_scene":"verified original Relay slice; no saved pilot edit","checks":n,"failures":bad,"strengths":[0,.25,.5,.75,1],"compared_original_storage_fields_across_strengths":examined,"same_native_LUT_resource":true,"double_grade_and_exposure_refused":true,"native_game_frame_captured":false}
	var f=FileAccess.open(OS.get_environment("KH_CROSS"),FileAccess.WRITE);f.store_string(JSON.stringify(q,"  ")+"\n");f.close();print(JSON.stringify(q))
	pilot.queue_free();quit(0 if bad.is_empty() else 2)
