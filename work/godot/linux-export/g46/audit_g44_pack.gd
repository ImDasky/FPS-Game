extends SceneTree
## Read the resource inventory and config keys of freshly exported, unencrypted
## first-party packs using Godot's native mount and path remaps. Never load scripts.
const MAIN := "res://receiving/relay_game.tscn"
const DRIVER := "res://verify/relay_native_driver.gd"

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
	var driver:=ResourceLoader.exists(DRIVER, "Script")
	var override:=FileAccess.file_exists("res://override.cfg")
	var main_scene:=ResourceLoader.exists(MAIN,"PackedScene")
	var source:=ResourceLoader.exists("res://scenes/relay_slice.tscn","PackedScene")
	var server_motion:=ResourceLoader.exists("res://movement_probe/relay_epoch_motion_link.gd","Script")
	var ledger:=ResourceLoader.exists("res://lobby/admission_ledger.gd","Script")
	var handoff:=ResourceLoader.exists("res://authority_prep/relay_seat_handoff.gd","Script")
	var wanted:=args[1]=="diagnostic"
	var data:Dictionary={"expected":args[1],"driver_present":driver,"autoload_keys":autoloads,"override_present":override,
		"main_scene_present":main_scene,"world_scene_present":source,"authority_motion_present":server_motion,
		"config_keys":keys.size(),"default_main_setting_present":keys.has("application/run/main_scene"),
		"admission_ledger_present":ledger,"slot_handoff_present":handoff}
	var ok:=not override and main_scene and source and server_motion and ledger and handoff and keys.has("application/run/main_scene") and 		(driver and autoloads==["autoload/RelayNativeDriver"] if wanted else not driver and autoloads.is_empty() and not DirAccess.dir_exists_absolute("res://verify"))
	_emit_result(0 if ok else 1,data)
