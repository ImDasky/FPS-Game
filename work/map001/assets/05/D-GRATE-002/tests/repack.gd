extends SceneTree
func _initialize()->void:call_deferred("check_pack")
func check_pack()->void:
    var s=load("res://source/SM_URB_SquareInsetGrate_002.tscn")
    var inst=s.instantiate();root.add_child(inst)
    var packed=PackedScene.new()
    var e=packed.pack(inst)
    var result=ResourceSaver.save(packed,"res://runtime/repack-test.tscn")
    var read=FileAccess.get_file_as_string("res://runtime/repack-test.tscn")
    var reloaded=ResourceLoader.load("res://runtime/repack-test.tscn","PackedScene",ResourceLoader.CACHE_MODE_IGNORE)
    var roundtrip=reloaded.instantiate();root.add_child(roundtrip)
    var nc=roundtrip.get_node("Near") as MeshInstance3D;var fc=roundtrip.get_node("Far") as MeshInstance3D
    var same_meshes:bool=nc.mesh==inst.get_node("Near").mesh and fc.mesh==inst.get_node("Far").mesh
    var result_d={"pack_error":e,"save_error":result,"bytes":read.length(),"visual_mesh_child_count":int(nc!=null)+int(fc!=null),"same_cached_meshes_on_reopen":same_meshes,"serializes_native_cache":read.contains("ArrayMesh") and read.contains("PackedByteArray"),"previous_diagnostic_bytes":417136}
    var out=FileAccess.open("res://evidence/repack-validation.json",FileAccess.WRITE);out.store_string(JSON.stringify(result_d,"  ")+"\n");out.close()
    print(JSON.stringify(result_d))
    quit(0 if e==OK and result==OK and read.length()<2048 and not result_d.serializes_native_cache and same_meshes else 1)
