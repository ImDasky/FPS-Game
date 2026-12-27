extends SceneTree
func _initialize():call_deferred("run")
func run():
 var pref=OS.get_environment("VARRIS_HOME")
 var node=(load(pref+"/PF_URB_VarrisIndex04_002.tscn")as PackedScene).instantiate();root.add_child(node);await process_frame
 var dir=OS.get_environment("VARRIS_NATIVE_OUT")
 for v in node.get_children():
  if not(v.mesh is ArrayMesh):quit(1);return
  var dst=dir+"/"+str(v.name)+".tres"
  if FileAccess.file_exists(dst):printerr("Refusing to override unverified existing saved geometry");quit(1);return
  var error=ResourceSaver.save(v.mesh,dst)
  if error!=OK:printerr(error_string(error));quit(1);return
 quit(0)
