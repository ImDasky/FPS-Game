extends SceneTree
## Source-calibrated detached Godot test, not a render or a gameplay run. Uses original authored effects only.
## Source config exact; missing main scene intentional (invoke this SceneTree script directly).
var checks:int=0
var failures:Array=[]
var rows:Array=[]
const BASE="res://work/map001/assets/06/"
const CASES=[
 {"id":"M-FLOATING_DUST-005/R1 Quaymere","scene":"M-FLOATING_DUST-005/r1/production/PF_URB_QuaymereCrossingDrift_005.tscn","mesh":"DensityEnvelope","shader":"M-FLOATING_DUST-005/r1/production/quaymere_crossing_drift.gdshader","kind":"analytic local dust"},
 {"id":"M-HAZE-002/R2 Marshbank","scene":"M-HAZE-002/r2/production/PF_URB_MarshbankCourtInversion_002.tscn","mesh":"Envelope","shader":"M-HAZE-002/r2/production/marshbank_source_transport.gdshader","kind":"local atmospheric layer"},
 {"id":"M-WINDBLOWN_LITTER-003/R1 Bellmarsh","scene":"M-WINDBLOWN_LITTER-003/r1/production/PF_URB_BellmarshSnaggedCloth_003.tscn","mesh":"Cloth","shader":"M-WINDBLOWN_LITTER-003/r1/production/bellmarsh_cloth.gdshader","kind":"decorative cloth pose"}
]
func req(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label)
func same(a:float,b:float)->bool:return abs(a-b)<1e-5
func ar(v:Vector3):return [v.x,v.y,v.z]
func dep_tree(path:String,seen:Dictionary):
 if seen.has(path):return
 var ds=ResourceLoader.get_dependencies(path)
 seen[path]=Array(ds)
 for raw in ds:
  var middle=raw.split("::")
  var found=middle[-1]
  if found.begins_with("res://"):
   req(ResourceLoader.exists(found),"dependency resolves "+found)
   if ResourceLoader.exists(found):dep_tree(found,seen)
func inspect_mesh(m:MeshInstance3D)->Dictionary:
 var mesh=m.mesh;var tris=0;var vertices=0
 for i in mesh.get_surface_count():
  var arr=mesh.surface_get_arrays(i);var v=arr[Mesh.ARRAY_VERTEX] as PackedVector3Array
  vertices+=v.size()
  var idx=arr[Mesh.ARRAY_INDEX]
  var cnt=idx.size() if idx is PackedInt32Array and not idx.is_empty() else v.size()
  req(cnt>0 and cnt%3==0,"actual native surface triangle buffer")
  tris+=int(cnt/3)
 var d=m.get_aabb().size*m.scale
 return {"surface_count":mesh.get_surface_count(),"base_native_vertex_entries":vertices,"base_native_triangles":tris,"mesh_resource_class":mesh.get_class(),"native_local_scaled_bounds_size_m":ar(d),"native_render_range_end_m":m.visibility_range_end,"native_cast_shadow_mode":int(m.cast_shadow),"native_gi_mode":int(m.gi_mode),"native_blend_shape_count":mesh.get_blend_shape_count() if mesh is ArrayMesh else 0}
func _initialize():go.call_deferred()
func go():
 var root_fixture=Node3D.new();root_fixture.name="DetachedPassiveFixture";root.add_child(root_fixture)
 var config=ProjectSettings.get_setting("rendering/renderer/rendering_method")
 var mobile=ProjectSettings.get_setting("rendering/renderer/rendering_method.mobile")
 req(config=="gl_compatibility" and mobile=="gl_compatibility","exact pilot compatibility config")
 req(ProjectSettings.get_setting("display/window/size/viewport_width")==1280 and ProjectSettings.get_setting("display/window/size/viewport_height")==720,"exact pilot dimensions")
 req(ProjectSettings.get_setting("physics/common/physics_ticks_per_second")==60,"exact configured tick rate")
 var display=DisplayServer.get_name()
 var current_renderer="unreported";var current_driver="unreported"
 if RenderingServer.has_method("get_current_rendering_method"):current_renderer=RenderingServer.call("get_current_rendering_method")
 if RenderingServer.has_method("get_current_rendering_driver_name"):current_driver=RenderingServer.call("get_current_rendering_driver_name")
 var rd=false
 if RenderingServer.has_method("get_rendering_device"):rd=RenderingServer.call("get_rendering_device")!=null
 req(display=="headless","standard headless source only; not hardware rendering")
 for x in CASES:
  var scene_path=BASE+x.scene;var shader_path=BASE+x.shader;var deps={}
  dep_tree(scene_path,deps)
  req(ResourceLoader.exists(scene_path),"source scene "+scene_path)
  req(ResourceLoader.exists(shader_path),"source shader "+shader_path)
  var ps=ResourceLoader.load(scene_path) as PackedScene
  if not ps:
   failures.append("cannot load exact scene "+scene_path);continue
  var a=ps.instantiate();var b=ps.instantiate();root_fixture.add_child(a);root_fixture.add_child(b)
  await physics_frame
  var ma=a.get_node(x.mesh) as MeshInstance3D;var mb=b.get_node(x.mesh) as MeshInstance3D
  req(ma.mesh!=null and mb.mesh!=null,"actual mesh loaded "+x.id)
  var am=ma.material_override as ShaderMaterial;var bm=mb.material_override as ShaderMaterial
  req(am!=null and bm!=null,"actual shader binding "+x.id)
  req(am!=bm,"per-instance material override isolation "+x.id)
  req(am.shader==bm.shader and am.shader.resource_path==shader_path,"exact shared original shader "+x.id)
  var src=am.shader.code
  var row={"asset":x.id,"kind":x.kind,"actual_resource_dependencies":deps,"actual_shader_resource_path":am.shader.resource_path,"actual_shader_source_sha256":src.sha256_text(),"shader_resource_shared":am.shader==bm.shader,"mesh_resource_shared":ma.mesh==mb.mesh,"shader_material_instances_distinct":am!=bm,"initial_visible":ma.visible,"initial_processing":a.is_processing()}
  row["source_declares_opaque_depth_texture"]="hint_depth_texture" in src
  row["source_declares_manual_depth_test_disable"]="depth_test_disabled" in src
  row["source_has_GL_depth_NDC_branch"]="CURRENT_RENDERER == RENDERER_COMPATIBILITY" in src
  row["source_has_GL_srgb_transfer"]="linear_to_compat_srgb" in src
  row["source_draws_alpha"]="ALPHA=" in src or "ALPHA =" in src
  row["actual_native_geometry"]=inspect_mesh(ma)
  req(row.actual_native_geometry.get("base_native_triangles",0)>0,"native geometry measured for "+x.id)
  if x.mesh=="DensityEnvelope":
   req(not ma.visible and not mb.visible,"original opt-in dust default")
   req(row.source_declares_opaque_depth_texture and row.source_has_GL_depth_NDC_branch,"dust explicit GL depth branch source")
   req(same(ma.visibility_range_end,14.),"dust range bound")
   a.effect_enabled=true;req(ma.visible and not mb.visible,"local dust enables one instance")
   a.reduce_motion=true;req(not ma.visible,"local reduce motion dust")
   a.reduce_motion=false;req(ma.visible,"restore dust")
   a.visual_density=0.;req(not ma.visible,"zero density hides dust")
   a.visual_density=1.2;req(ma.visible and same(am.get_shader_parameter("density"),1.2),"native density restored")
   req(same(bm.get_shader_parameter("density"),1.4),"other dust density untouched")
   a.fade_distances_m=Vector2(5.,9.);req(same(ma.visibility_range_end,10.) and same(mb.visibility_range_end,14.),"native dust range setter isolated")
   req(not a.is_processing(),"dust shader only no node _process")
   a.stop();req(not ma.visible,"dust stops")
  elif x.mesh=="Envelope":
   req(ma.visible and mb.visible,"original haze default enabled; not changed")
   req(row.source_declares_opaque_depth_texture and row.source_has_GL_depth_NDC_branch and row.source_has_GL_srgb_transfer,"haze explicit GL NDC and color branch source")
   req(same(ma.visibility_range_end,33.),"original haze range bound")
   a.effect_enabled=false;req(not ma.visible and mb.visible,"local haze off isolates")
   a.effect_enabled=true;a.extinction_per_m=0.;req(not ma.visible,"zero extinction hides haze")
   a.extinction_per_m=.041;req(ma.visible and same(am.get_shader_parameter("extinction_per_m"),.041),"actual local haze restore")
   req(same(bm.get_shader_parameter("extinction_per_m"),.052),"other haze density unchanged")
   a.distance_fade_m=Vector2(12.,25.);req(same(ma.visibility_range_end,26.) and same(mb.visibility_range_end,33.),"native haze range setter isolated")
   req(not a.is_processing(),"haze shader only no node _process")
   a.effect_enabled=false;b.effect_enabled=false
  else:
   req(not ma.visible and not mb.visible,"original opt-in cloth default")
   req(ma.mesh==mb.mesh,"actual shared immutable cloth mesh")
   req(ma.mesh.get_blend_shape_count()==2,"actual two authored cloth poses")
   var image_refs=[]
   for key in ["cloth_albedo","cloth_roughness"]:
    var t=am.get_shader_parameter(key) as Texture2D
    req(t!=null and t.get_width()==256 and t.get_height()==256,"actual original imported texture "+key)
    if t:image_refs.append({"binding":key,"resource":t.resource_path,"width":t.get_width(),"height":t.get_height(),"texture_resource_class":t.get_class(),"shared_with_second_instance":t==bm.get_shader_parameter(key)})
   row["actual_bound_textures"]=image_refs
   a.fixed_review_pose=.45;a.effect_enabled=true
   req(ma.visible and not mb.visible and not a.is_processing(),"fixed pose on one instance without processing")
   req(am.get_shader_parameter("piece_opacity")>.01 and same(bm.get_shader_parameter("piece_opacity"),0.),"actual local pose opacity")
   a.reduce_motion=true;req(not ma.visible and not a.is_processing(),"reduce motion cloth")
   a.reduce_motion=false;a.fixed_review_pose=-1.;req(ma.visible and a.is_processing(),"authored local dynamic pose runs")
   a.stop();req(not ma.visible and not a.is_processing(),"cloth stopped no process")
   req(same(ma.visibility_range_end,12.),"cloth native range property")
  for n in [a,b]:
   req(n.find_children("*","CollisionObject3D",true,false).is_empty(),"no new physics collision in decorative asset")
   req(n.find_children("*","Light3D",true,false).is_empty(),"no real illumination from decoration")
  row["after_test_both_disabled"]=not ma.visible and not mb.visible
  req(row.after_test_both_disabled,"both ended disabled")
  rows.append(row);a.queue_free();b.queue_free();await process_frame
 var out={"scope":"Exact original published passive FX resources in standalone copy of actual Godot 4.8 GL Compatibility project configuration, standard native headless node/resource/mesh API. No actual graphical render, shader compile/execution, screen-depth readback, fragment throughput, game map or GPU timing. The live pilot scene was not opened.","godot_version":Engine.get_version_info().string,"configured_renderer":config,"configured_mobile_renderer":mobile,"display_server":display,"rendering_method_reported_by_native_API":current_renderer,"driver_reported_by_native_API":current_driver,"rendering_device_available":rd,"actual_node_resource_checks":checks,"failure_count":failures.size(),"failures":failures,"rows":rows}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(out,"  ")+"\n");f.close();print("PASSIVE_SOURCE_NATIVE CHECKS ",checks," FAILURES ",failures.size()," DISPLAY ",display," METHOD ",current_renderer," DRIVER ",current_driver);quit(2 if not failures.is_empty() else 0)
