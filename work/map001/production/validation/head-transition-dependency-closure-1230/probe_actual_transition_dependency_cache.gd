extends SceneTree
# Exact existing native GL Compatibility headless resource load. No rendering or source writes.
const ROOTS=["res://civic-head-transition-drafts/PF_URB_MerrifieldPartitionHeadClosure.tscn","res://civic-head-transition-drafts/PF_URB_WickmereFacadeSoffitCove.tscn"]
func cached(paths:Array)->Dictionary:
 var o={}
 for p in paths:o[p]=ResourceLoader.has_cached(p)
 return o
func _initialize()->void:call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("CLOSURE_LOCK")))
 var paths:Array=[];var deps={}
 for r in cfg.records:
  var p="res://"+r.runtime;paths.append(p);deps[p]=Array(ResourceLoader.get_dependencies(p))
 var before=cached(paths)
 var t=Time.get_ticks_usec()
 var scenes:Array=[]
 for p in ROOTS:
  var s=ResourceLoader.load(p,"PackedScene")
  assert(s is PackedScene)
  scenes.append(s)
 var load_time=Time.get_ticks_usec()-t
 var after_load=cached(paths)
 var instances=[];var own=[]
 for s in scenes:
  var o=s.instantiate();root.add_child(o);instances.append(o)
  var mats=[]
  for tier in ["Near","Far"]:
   var m=o.get_node(tier+"/Plaster")
   assert(m is MeshInstance3D and m.mesh.get_surface_count()==1)
   var mat=m.mesh.surface_get_material(0)
   assert(mat is StandardMaterial3D)
   mats.append({"tier":tier,"material_path":mat.resource_path,"surface_count":m.mesh.get_surface_count()})
  own.append({"root":str(o.name),"actual_materials":mats})
 var after_ready=cached(paths)
 var out={"engine":Engine.get_version_info().string,"rendering_method":ProjectSettings.get_setting("rendering/renderer/rendering_method"),"before":before,"after_packed_scene_load":after_load,"after_ready":after_ready,"ResourceLoader_get_dependencies":deps,"actual_mesh_roles":own,"cold_process_existing_cache_scene_load_microseconds":load_time,"scope":"One fresh headless process in original already-imported host; resource path cache evidence only. No GPU, VRAM or FPS claim."}
 var f=FileAccess.open(OS.get_environment("CLOSURE_OUT"),FileAccess.WRITE)
 f.store_string(JSON.stringify(out,"\t")+"\n")
 f.close()
 for o in instances:o.queue_free()
 quit(0)
