extends SceneTree
const P="res://map001/materials/leda/"
func _init():call_deferred("test")
func test():
 for file in ["SM_URB_LedaLime_near.obj","SM_URB_LedaLime_far.obj","SM_URB_LedaLime_bonded_control.obj"]:
  var m:ArrayMesh=load(P+file);if not m:quit(1);return
  print(file," surfaces ",m.get_surface_count())
  for i in m.get_surface_count():print("  ",m.surface_get_name(i)," | ",m.surface_get_material(i).resource_name if m.surface_get_material(i) else "no material"," | ",m.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size())
 quit()
