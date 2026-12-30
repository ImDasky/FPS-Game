extends SceneTree
# Read-only original native scene/cache; no source edits, renderer or live map. Static scenery only.
const PATHS=[
 "res://civic-skyline-landmark-drafts/PF_URB_BelfordClockTower.tscn",
 "res://civic-skyline-landmark-drafts/PF_URB_AlderlineSteppedTower.tscn",
 "res://civic-distant-building-drafts/PF_URB_WeldmereGabledTerrace.tscn",
 "res://civic-distant-building-drafts/PF_URB_CairnwickSawtoothHall.tscn"]
func _initialize()->void:call_deferred("_run")
func digest(x:Variant)->String:
 var c=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(var_to_bytes(x));return c.finish().hex_encode()
func snapshot(o:Node3D)->Dictionary:
 var out={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in o.get_node(tier).get_children():
   assert(m.mesh!=null and m.mesh.get_surface_count()==1)
   var a=m.mesh.surface_get_arrays(0)
   assert(a[Mesh.ARRAY_VERTEX].size()>0)
   var key=tier+"/"+str(m.name)
   out[key]={"mesh_id":m.mesh.get_instance_id(),"material_id":m.mesh.surface_get_material(0).get_instance_id(),"array_sha256":digest(a),"vertex_count":a[Mesh.ARRAY_VERTEX].size(),"index_count":0 if a[Mesh.ARRAY_INDEX]==null else a[Mesh.ARRAY_INDEX].size(),"array_serialized_bytes":var_to_bytes(a).size(),"visible_begin_m":m.visibility_range_begin,"visible_end_m":m.visibility_range_end,"custom_aabb":str(m.custom_aabb),"world_transform":str(m.global_transform)}
 return out
func _run()->void:
 var result={"scope":"Same original detached native scenery instances, actual CPU native array identity and resource IDs. No cold import, visual, GPU, draw call, actual memory or live performance measurement.","engine":Engine.get_version_info(),"forms":[]}
 var allnodes=[]
 for path in PATHS:
  var p=load(path) as PackedScene;assert(p!=null)
  var entry={"scene":path,"instances":[]}
  for i in range(3):
   var t=Time.get_ticks_usec();var n=p.instantiate() as Node3D
   n.position=Vector3(i*3.0,0,0);root.add_child(n)
   var elapsed=Time.get_ticks_usec()-t
   allnodes.append(n)
   var rows=snapshot(n)
   entry.instances.append({"instance_ready_usec":elapsed,"roles":rows})
  result.forms.append(entry)
 print("RESULT_JSON:",JSON.stringify(result))
 quit()
