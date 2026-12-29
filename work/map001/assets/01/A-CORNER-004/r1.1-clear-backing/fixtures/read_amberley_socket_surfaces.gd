extends SceneTree
func _initialize():go.call_deferred()
func store(p:String,x:PackedByteArray):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_buffer(x);f.close()
func go():
 var out=OS.get_cmdline_user_args()[0];DirAccess.make_dir_recursive_absolute(out)
 var paths={}
 for k in ["Near","Far"]:
  paths["prior"+k]="res://assets/map001/architecture/A-WALL-007/SM_URB_RidgemerePiercedRenderedShell"+("_LOD1" if k=="Far" else "")+"_007.obj"
  paths["Amberley"+k]="res://assets/map001/architecture/A-CORNER-004/AmberleyR11/SM_URB_AmberleyPlaster"+k+"_004.obj"
 for key in paths:
  var m=load(paths[key]);var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var uv=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var ix=a[Mesh.ARRAY_INDEX] as PackedInt32Array
  store(out+"/"+key+".xyz",v.to_byte_array());store(out+"/"+key+".uv",uv.to_byte_array());store(out+"/"+key+".idx",ix.to_byte_array())
 print("ACTUAL_AMBERLEY_SOCKET_READBACK ",paths);quit(0)
