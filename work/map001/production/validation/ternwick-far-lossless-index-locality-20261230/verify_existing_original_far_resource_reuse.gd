extends SceneTree
# Actual resource identity of unchanged shared source when installed repeatedly.
# Native headless resource/preflight evidence only, not GPU draw calls or FPS.
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("TERNWICK_PATH")
 var p=load(loc+"/F-FABRIC_SCRAP-004.tscn") as PackedScene
 var fids={}
 var nids={}
 var mids={}
 var nodes={}
 var texids={}
 var records=[]
 var exact=true
 var base_begin:=0.0
 var base_end:=0.0
 var start=Time.get_ticks_usec()
 for i in range(32):
  var q=p.instantiate()
  root.add_child(q)
  var f=q.get_node("Far") as MeshInstance3D
  var n=q.get_node("Near") as MeshInstance3D
  var m=f.material_override as ShaderMaterial
  fids[f.mesh.get_instance_id()]=true
  nids[n.mesh.get_instance_id()]=true
  mids[m.get_instance_id()]=true
  nodes[f.get_instance_id()]=true
  for k in ["weave_color","weave_rough","weave_normal","floor_dust"]:
   var tx=m.get_shader_parameter(k) as Texture2D
   texids[str(k)]=tx.get_instance_id() if not texids.has(str(k)) else texids[str(k)]
   exact=exact and tx.get_instance_id()==texids[str(k)]
  var a=f.mesh.surface_get_arrays(0)
  if i==0:
   base_begin=f.visibility_range_begin
   base_end=f.visibility_range_end
  # Original specialized gate already uses is_equal_approx for nominal 1.9m float32.
  # Additionally require exact equality to the actual first native value for all instances.
  exact=exact and a[Mesh.ARRAY_INDEX].size()==11616*3 and is_equal_approx(base_begin,1.9) and is_equal_approx(base_end,12.0) and f.visibility_range_begin==base_begin and f.visibility_range_end==base_end and f.material_override==n.material_override
  records.append({"instance":i,"far_mesh_resource_id":f.mesh.get_instance_id(),"near_mesh_resource_id":n.mesh.get_instance_id(),"independent_far_node_id":f.get_instance_id()})
 var elapsed=Time.get_ticks_usec()-start
 var passed=exact and fids.size()==1 and nids.size()==1 and mids.size()==1 and texids.size()==4 and nodes.size()==32
 var report={"scope":"Existing exact original Ternwick PackedScene resource identity across 32 actual native instances; no scene/mesh change, GPU draw call, FPS, memory byte, or visual approval claim.","engine":Engine.get_version_info().string,"instances":records,"unique_far_mesh_resources":fids.size(),"unique_near_mesh_resources":nids.size(),"unique_material_resources":mids.size(),"unique_stock_texture_roles":texids.size(),"unique_far_nodes":nodes.size(),"all_source_mesh_lod_material_roles_unchanged":exact,"actual_exact_first_native_visibility":[base_begin,base_end],"single_actual_instantiation_elapsed_us_unadjusted":elapsed,"pass":passed}
 var out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 out.store_string(JSON.stringify(report,"  ")+"\n")
 out.close()
 print("TERNWICK_EXISTING_NATIVE_RESOURCE_REUSE ",passed," Far=",fids.size()," Near=",nids.size()," nodes=",nodes.size())
 quit(0 if passed else 1)
