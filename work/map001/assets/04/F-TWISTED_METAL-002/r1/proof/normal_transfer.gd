extends SceneTree
func _initialize():
 var ps=load("res://work/map001/assets/04/F-TWISTED_METAL-002/r1/production/F-TWISTED_METAL-002.tscn")
 var n=ps.instantiate()
 for child in n.get_children():
  var a=child.mesh.surface_get_arrays(0)
  var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX]; var no:PackedVector3Array=a[Mesh.ARRAY_NORMAL]; var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  var f=FileAccess.open("user://SM_Halden_"+child.name+".validation",FileAccess.WRITE)
  for i in ix:
   var p=pp[i];var q=no[i]
   for x in [p.x,p.y,p.z,q.x,q.y,q.z]:f.store_float(x)
  f.close()
 print("CORNER_WITNESS ",OS.get_user_data_dir())
 n.free()
 quit()
