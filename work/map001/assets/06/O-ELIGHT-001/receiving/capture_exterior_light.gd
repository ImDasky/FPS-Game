extends Node3D
var outdir:String=""
var captures:Array[Dictionary]=[]
# Run on a permitted actual graphical Godot GL device with user arg --capture.
# Headless test never writes pretend graphics.
func _ready():
 $EyeCamera.look_at(Vector3(8.65,.23,-3.2),Vector3.UP)
 if "--capture" in OS.get_cmdline_user_args():
  if DisplayServer.get_name()=="headless":
   print("HELD: no native graphical display; no images generated.")
   return
  call_deferred("capture_series")
func grab(name:String):
 for i in range(3):
  await get_tree().process_frame
 await RenderingServer.frame_post_draw
 var image=get_viewport().get_texture().get_image()
 if image==null or image.is_empty():
  push_error("No native image for "+name)
  return false
 var path=outdir+"/"+name+".png"
 var err=image.save_png(path)
 if err!=OK:
  push_error("PNG write failed "+str(err))
  return false
 var hash=FileAccess.get_sha256(path)
 if hash.is_empty():return false
 captures.append({"file":name+".png","sha256":hash,"width":image.get_width(),"height":image.get_height()})
 return true
func capture_series():
 if RenderingServer.get_current_rendering_method()!="gl_compatibility":
  push_error("Compatibility renderer required; no capture claimed")
  return
 outdir="user://Map001-O-ELIGHT/"+str(Time.get_unix_time_from_system()).replace(".","_")
 if DirAccess.dir_exists_absolute(outdir):
  push_error("Fresh capture directory required")
  return
 if DirAccess.make_dir_recursive_absolute(outdir)!=OK:
  push_error("Cannot create new capture directory")
  return
 var l=$LightPlacement/Lamp
 var start=Time.get_ticks_msec()
 for i in range(60):await get_tree().process_frame
 var mean_ms=float(Time.get_ticks_msec()-start)/60.0
 l.visible=true;l.rotation.x=-PI/2;l.shadow_enabled=true
 var checks=[await grab("01-actual-native-on-shadow")]
 l.visible=false
 checks.append(await grab("02-actual-native-off"))
 l.visible=true;l.rotation.x=0
 checks.append(await grab("03-actual-native-aim-away"))
 l.rotation.x=-PI/2;l.shadow_enabled=false
 checks.append(await grab("04-actual-native-shadow-disabled"))
 l.shadow_enabled=true
 var environment=$WorldEnvironment.environment
 var log={"complete":not checks.has(false) and captures.size()==4,"actual_capture_save_checks":checks,"new_captures":captures,"ambient_source":environment.ambient_light_source,"ambient_energy":environment.ambient_light_energy,"ambient_color":str(environment.ambient_light_color),"fixed_tonemap_exposure":environment.tonemap_exposure,"camera":str($EyeCamera.global_transform),"display":DisplayServer.get_name(),"renderer":RenderingServer.get_current_rendering_method(),"video_adapter":RenderingServer.get_video_adapter_name(),"mean_process_frame_ms_60":mean_ms,"scope":"one detached native GL fixture, not assembled target hardware benchmark"}
 var f=FileAccess.open(outdir+"/capture.json",FileAccess.WRITE)
 if f:f.store_string(JSON.stringify(log))
 print(JSON.stringify(log))
