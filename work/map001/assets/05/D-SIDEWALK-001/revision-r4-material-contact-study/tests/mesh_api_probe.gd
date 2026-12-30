extends SceneTree
func _initialize():
 var scene=load("res://D-SIDEWALK-001-Near.glb").instantiate()
 var m=scene.find_children("*","MeshInstance3D",true,false)[0]
 for x in RenderingServer.get_method_list():
  if "mesh_surface" in str(x.name) or "mesh_get_surface" in str(x.name) or "mesh_add_surface" in str(x.name):print(x.name,":",x.args)
 print("ArrayMesh methods:")
 for x in m.mesh.get_method_list():
  if "surface" in str(x.name):print(x.name,":",x.args)
 scene.free();quit()
