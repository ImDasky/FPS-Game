extends SceneTree
func _initialize():check.call_deferred()
func check():
 var mode=OS.get_environment("ROWAN_MODE");var P="res://assets/map001/architecture/A-FLOOR-001/";var out={}
 for tier in ["Near","Far"]:
  var stem="SM_URB_RowanRegisteredFingers_"+tier+"_001.tres" if mode=="source" else "SM_URB_RowanBakedFingers_"+tier+"_001.res"
  var t0=Time.get_ticks_usec();var mesh=ResourceLoader.load(P+stem,"Mesh",ResourceLoader.CACHE_MODE_IGNORE) as Mesh;var after=Time.get_ticks_usec();var a=mesh.surface_get_arrays(0);var end=Time.get_ticks_usec()
  out[tier]={"file":stem,"loaded_mesh_type":mesh.get_class(),"load_and_index_count_usec":end-t0,"native_resource_load_usec":after-t0,"surface_read_usec":end-after,"triangle_count":(a[Mesh.ARRAY_INDEX] as PackedInt32Array).size()/3}
 var p=OS.get_environment("ROWAN_BENCH");var f=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(out,"  ")+"\n");f.close();print("ROWAN timing ",mode," ",out);quit()
