extends SceneTree
# Original or separate non-live fictional art only. Native shader render/GPU not tested.
func cached(paths:Array)->Dictionary:
 var o={}
 for p in paths:o[p]=ResourceLoader.has_cached(p)
 return o
func _initialize()->void:call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("CLOSURE_LOCK")))
 var paths:Array=[]
 for r in cfg.records:paths.append("res://"+r.runtime)
 var before=cached(paths);var t=Time.get_ticks_usec();var scenes=[]
 for r in cfg.roots:
  var s=ResourceLoader.load("res://"+r,"PackedScene");assert(s is PackedScene);scenes.append(s)
 var load_time=Time.get_ticks_usec()-t;var after_load=cached(paths)
 t=Time.get_ticks_usec();var instances=[];var actual_roles=[]
 for s in scenes:
  var o=s.instantiate();root.add_child(o);instances.append(o);var roles=[]
  for tier in ["Near","Far"]:
   for m:MeshInstance3D in o.get_node(tier).get_children():
    assert(m.mesh.get_surface_count()==1)
    var mat=m.mesh.surface_get_material(0);assert(mat is StandardMaterial3D)
    roles.append({"tier":tier,"role":str(m.name),"actual_material_resource_path":mat.resource_path})
  actual_roles.append({"scene":str(o.name),"actual_mesh_material_roles":roles})
 var instantiate_time=Time.get_ticks_usec()-t;var after_ready=cached(paths)
 var f=FileAccess.open(OS.get_environment("CLOSURE_OUT"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"before":before,"after_packed_scene_load":after_load,"after_ready":after_ready,"actual_roles":actual_roles,"actual_scene_load_us":load_time,"actual_instantiate_and_ready_us":instantiate_time,"scope":"Fresh Godot headless process, existing imported native cache, actual cache path counts. Not GPU/VRAM/frame performance."},"\t")+"\n");f.close()
 for o in instances:o.queue_free()
 quit(0)
