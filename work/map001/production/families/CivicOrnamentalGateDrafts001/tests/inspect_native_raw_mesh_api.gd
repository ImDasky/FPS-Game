extends SceneTree
func _initialize()->void:
 for m in RenderingServer.get_method_list():
  if m.name.begins_with("mesh_surface_get_format") or m.name=="mesh_get_surface" or m.name=="mesh_add_surface":
   print(m.name," ",m.args)
 quit()
