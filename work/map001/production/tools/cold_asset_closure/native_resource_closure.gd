extends SceneTree
## Cold source resource closure only. No gameplay, rendering, geometry/collision quality, or acceptance claim.
var shared_loaded:Dictionary={}
func _initialize():go.call_deferred()
func resource_probe(p:String,expected:Dictionary,resources:Dictionary,errors:Array):
 if resources.has(p):return
 if not expected.has(p):
  errors.append("unexpected source dependency "+p)
 if not ResourceLoader.exists(p):
  errors.append("resource missing "+p);return
 var res:Resource=ResourceLoader.load(p)
 if res==null:
  errors.append("native resource load failed "+p);return
 if shared_loaded.has(p):
  if shared_loaded[p]!=res:errors.append("same source path did not reuse native resource "+p)
 else:shared_loaded[p]=res
 var ds:Array=Array(ResourceLoader.get_dependencies(p))
 var children:Array=[]
 for raw in ds:
  var split=String(raw).split("::")
  var found=String(split[-1])
  if found.begins_with("res://"):children.append(found)
  else:errors.append("cannot resolve native dependency literal "+String(raw)+" from "+p)
 children.sort()
 resources[p]={"class":res.get_class(),"dependencies":children}
 for child in children:
  resource_probe(child,expected,resources,errors)
func go():
 var args=OS.get_cmdline_user_args()
 var inp=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
 var results:Array=[]
 var total_fail=0
 var config=ProjectSettings.get_setting("rendering/renderer/rendering_method")
 for asset in inp.assets:
  var errors:Array=[]
  var expected:Dictionary={}
  var resources:Dictionary={}
  for p in asset.expected_native_resources:expected[p]=true
  var root_path=String(asset.root_scene)
  resource_probe(root_path,expected,resources,errors)
  var actual_graph_paths=resources.keys()
  actual_graph_paths.sort()
  # Explicit non-root prerequisites (e.g. a declared auxiliary runtime resource).
  for p in asset.expected_native_resources:
   resource_probe(p,expected,resources,errors)
  var node_class=""
  var scene=ResourceLoader.load(root_path) as PackedScene
  if scene:
   var n=scene.instantiate()
   if n:
    node_class=n.get_class()
    n.free() # Off-tree: no _ready, no gameplay or graph rendering.
   else:errors.append("packed scene could not instantiate "+root_path)
  else:errors.append("root resource is not a PackedScene "+root_path)
  for p in expected:
   if not resources.has(p):errors.append("unloaded expected resource "+p)
  if not config=="gl_compatibility" or DisplayServer.get_name()!="headless":errors.append("unexpected source renderer configuration")
  total_fail+=errors.size()
  results.append({"asset_id":asset.asset_id,"revision":asset.revision,"root_scene":root_path,"off_tree_root_class":node_class,"actual_primary_root_dependency_graph_paths":actual_graph_paths,"actual_native_resources":resources,"actual_expected_resource_count":expected.size(),"source_resource_check_status":"PASS" if errors.is_empty() else "FAIL","errors":errors})
 var out={"scope":"Standard Godot headless cold source import/resource closure and off-tree PackedScene instantiate only. Not native rendered pixels, collision/mesh quality, visual acceptance, gameplay, GPU or FPS.","engine":Engine.get_version_info().string,"display_server":DisplayServer.get_name(),"configured_renderer":config,"actual_rendering_device_available":RenderingServer.get_rendering_device()!=null,"assets":results,"unique_native_resources_loaded":shared_loaded.size(),"failure_count":total_fail}
 var f=FileAccess.open(args[1],FileAccess.WRITE)
 f.store_string(JSON.stringify(out,"  ")+"\n");f.close()
 print("COLD_NATIVE_RESOURCE_CLOSURE assets=",results.size()," unique_native_resources=",shared_loaded.size()," failures=",total_fail)
 quit(2 if total_fail else 0)
