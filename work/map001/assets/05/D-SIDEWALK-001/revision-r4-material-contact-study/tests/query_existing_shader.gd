extends SceneTree
func _initialize():
 call_deferred("query")
func query():
 var m=load("res://MAT_URB_Sidewalk_ConcreteShared.tres")
 var mesh=MeshInstance3D.new();mesh.mesh=BoxMesh.new();mesh.material_override=m;root.add_child(mesh)
 await process_frame
 var rid=m._get_shader_rid()
 print("RID ",rid)
 print("CODE ",RenderingServer.shader_get_code(rid))
 quit()
