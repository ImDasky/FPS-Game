extends SceneTree
func _initialize():
 var p="res://assets/map001/architecture/A-WINDOW_FRAME-002/"
 var sc=load(p+"PF_URB_Splayed_Hopper_Window_002.tscn") as PackedScene;var f=sc.instantiate()
 var out=OS.get_environment("SOUTER_TRANS")
 for level in ["Near","Far"]:
  for n in f.get_node(level).get_children():
   var a=n.mesh.surface_get_arrays(0);var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX];var b=FileAccess.open(out+"/"+level+"-"+str(n.name)+".bin",FileAccess.WRITE)
   b.store_32(vv.size());b.store_32(ii.size());b.store_buffer(vv.to_byte_array());b.store_buffer(ii.to_byte_array());b.close()
 f.free();quit()
