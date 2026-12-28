extends SceneTree
# Explicit detached future graphics evidence only; no opening a display automatically.
# Run after staging actual receiver fixture in the supported Godot project:
#   ... -- <res://.../production/> <absolute-assembly-register.json> <new-output-directory>
func _init():call_deferred("capture")
func capture():
 var a=OS.get_cmdline_user_args()
 if a.size()!=3 or DisplayServer.get_name()=="headless":
  push_error("A genuine Godot graphics session and prepared exact original receiver are required; no synthetic image was produced.");quit(2);return
 var f=load("res://receiver-fixture.tscn") as PackedScene
 var env=load(a[0].path_join("ENV_URB_OvercastCourtyard_001.tres")) as Environment
 var attr=load(a[0].path_join("CAM_URB_OvercastBaseline_001.tres")) as CameraAttributesPractical
 if not f or not env or not attr:quit(2);return
 if DirAccess.make_dir_recursive_absolute(a[2])!=OK:quit(2);return
 var source=JSON.parse_string(FileAccess.get_file_as_string(a[1]))
 if source==null:quit(2);return
 root.add_child(f.instantiate())
 var cam=Camera3D.new();root.add_child(cam);cam.current=true;cam.environment=env;cam.attributes=attr;cam.near=0.015;cam.far=45.
 root.size=Vector2i(656,410);var report=[]
 for q in source.cameras:
  cam.position=Vector3(q.eye[0],q.eye[1],q.eye[2]);cam.look_at(Vector3(q.target[0],q.target[1],q.target[2]),Vector3.UP)
  cam.fov=rad_to_deg(2.*atan((36.*410./656.)/(2.*q.lens_mm)))
  for settle in range(12):await process_frame
  await RenderingServer.frame_post_draw
  var im=root.get_texture().get_image()
  if im==null or im.is_empty() or im.get_size()!=Vector2i(656,410):push_error("No actual target-sized native framebuffer");quit(3);return
  var name=q.key+"-Godot-actual.png"
  if im.save_png(a[2].path_join(name))!=OK:quit(3);return
  report.append({"name":name,"camera":q,"camera_environment_only":true,"real_display":DisplayServer.get_name()})
 var ff=FileAccess.open(a[2].path_join("native-actual-evidence.json"),FileAccess.WRITE)
 ff.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"renderer_device":RenderingServer.get_video_adapter_name(),"rendering_method":RenderingServer.get_current_rendering_method(),"shots":report},"  ")+"\n");ff.close();quit()
