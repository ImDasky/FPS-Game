extends SceneTree
## Read the resource inventory and config keys of freshly exported, unencrypted
## first-party packs using Godot's native mount and path remaps. Never load scripts.
const MAIN := "res://receiving/relay_game.tscn"
const DRIVER := "res://verify/relay_native_driver.gd"
const READBACK := "res://verify/relay_compatibility_readback.gd"
const PROFILE := "res://authority_prep/relay_compatibility.gd"
const MAP := "res://scenes/relay_slice.tscn"
const DIFFERENT_MAP := "res://scenes/relay_compatibility_other_slice.tscn"

func _initialize() -> void:
	_run.call_deferred()

func _emit_result(code:int, data:Dictionary) -> void:
	data["code"]=code
	print("G33_AUDIT "+JSON.stringify(data))
	quit(code)

func _config_keys() -> Array[String]:
	var keys:Array[String]=[]
	var f:=FileAccess.open("res://project.binary",FileAccess.READ)
	if not f or f.get_buffer(4).get_string_from_ascii()!="ECFG":return keys
	var count:=f.get_32()
	if count>16000:return []
	for _i in range(count):
		if f.get_position()+8>f.get_length():return []
		var n:=f.get_32()
		if n>16384 or f.get_position()+n+4>f.get_length():return []
		var key:=f.get_buffer(n).get_string_from_utf8()
		var value_len:=f.get_32()
		if value_len>f.get_length()-f.get_position():return []
		f.seek(f.get_position()+value_len)
		keys.append(key)
	return keys

func _run() -> void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=2 or not args[1] in ["production","diagnostic"]:
		_emit_result(2,{"reason":"invalid audit arguments"});return
	if not ProjectSettings.load_resource_pack(args[0],false):
		_emit_result(2,{"reason":"Godot could not mount pack"});return
	var keys:=_config_keys()
	var autoloads:Array[String]=[]
	for k in keys:
		if k.begins_with("autoload/"):autoloads.append(k)
	var mode:=args[1]
	var driver:=ResourceLoader.exists(DRIVER,"Script")
	var readback:=ResourceLoader.exists(READBACK,"Script")
	var profile:=ResourceLoader.exists(PROFILE,"Script")
	var override:=FileAccess.file_exists("res://override.cfg")
	var main_scene:=ResourceLoader.exists(MAIN,"PackedScene")
	var original_map:=ResourceLoader.exists(MAP,"PackedScene")
	var other_map:=ResourceLoader.exists(DIFFERENT_MAP,"PackedScene")
	var server_motion:=ResourceLoader.exists("res://movement_probe/relay_epoch_motion_link.gd","Script")
	var ledger:=ResourceLoader.exists("res://lobby/admission_ledger.gd","Script")
	var handoff:=ResourceLoader.exists("res://authority_prep/relay_seat_handoff.gd","Script")
	var test_inputs:=mode=="diagnostic"
	var expected_autoloads:Array[String]=[]
	if test_inputs:expected_autoloads.append("autoload/RelayNativeDriver")
	var data:Dictionary={"expected":mode,"driver_present":driver,"compatibility_readback_present":readback,"autoload_keys":autoloads,
		"override_present":override,"main_scene_present":main_scene,"original_map_present":original_map,"variant_map_present":other_map,
		"authority_motion_present":server_motion,"config_keys":keys.size(),"default_main_setting_present":keys.has("application/run/main_scene"),
		"admission_ledger_present":ledger,"slot_handoff_present":handoff,"compatibility_profile_present":profile}
	var ok:=not override and main_scene and profile and server_motion and ledger and handoff and keys.has("application/run/main_scene")
	ok=ok and original_map and not other_map and autoloads==expected_autoloads
	ok=ok and driver==test_inputs and not readback
	if mode=="production":ok=ok and not DirAccess.dir_exists_absolute("res://verify")
	_emit_result(0 if ok else 1,data)
