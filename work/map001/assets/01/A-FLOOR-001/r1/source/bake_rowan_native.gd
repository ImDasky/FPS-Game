extends SceneTree
## Edit the source .gd and registered JSON, not this generated mesh. This uses Godot's normal public GPU-neutral
## ArrayMesh/ResourceSaver APIs and standard compressed .res format, not a custom bitstream.
func _initialize():bake.call_deferred()
func bake():
 var d=OS.get_environment("ROWAN_BAKE_DIR");var r={};var P="res://assets/map001/architecture/A-FLOOR-001/"
 for tier in ["Near","Far"]:
  var began=Time.get_ticks_usec();var src=ResourceLoader.load(P+"SM_URB_RowanRegisteredFingers_"+tier+"_001.tres","Mesh",ResourceLoader.CACHE_MODE_IGNORE) as Mesh;var a=src.surface_get_arrays(0);var passed=Time.get_ticks_usec()
  var prod=ArrayMesh.new();prod.resource_name="Rowan | authored 391 closed parquet staves | "+tier;prod.lightmap_size_hint=src.lightmap_size_hint;prod.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);prod.surface_set_name(0,"Registered 391 sawn timbers")
  var f=d+"/SM_URB_RowanBakedFingers_"+tier+"_001.res";var err=ResourceSaver.save(prod,f,ResourceSaver.FLAG_COMPRESS);if err!=OK:push_error("cannot save "+f);quit(4);return
  r[tier]={"generate_and_resolve_source_usec":passed-began,"triangles":(a[Mesh.ARRAY_INDEX] as PackedInt32Array).size()/3,"resource_bytes":FileAccess.get_file_as_bytes(f).size(),"capture_file":f.get_file(),"finish_usec":Time.get_ticks_usec()-began}
 var out=OS.get_environment("ROWAN_BAKE_LOG");var h=FileAccess.open(out,FileAccess.WRITE);h.store_string(JSON.stringify(r,"  ")+"\n");h.close();print("ROWAN BAKED ",r);quit()
