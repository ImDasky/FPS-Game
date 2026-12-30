extends SceneTree
## Read-only actual existing noninteractive decorative/static game art source.
## No changed scene source, renderer, new gameplay, collision mutation or reuse adoption.
const PATHS=[
 "res://civic-fence-family-drafts/PF_URB_WillowcourtDiamondOpenwork.tscn",
 "res://civic-fence-family-drafts/PF_URB_FerryfoldPiercedMedallions.tscn",
 "res://civic-fence-family-drafts/PF_URB_MarlinrowHorizontalVanes.tscn",
 "res://civic-fence-family-drafts/PF_URB_CivicFamilyTerminalPost.tscn",
 "res://civic-decorative-conduit-drafts/PF_URB_BramleyTripleSculpture.tscn",
 "res://civic-decorative-conduit-drafts/PF_URB_MerewardRibbedSwag.tscn",
 "res://civic-decorative-conduit-drafts/PF_URB_LindenreachFlattenedOffset.tscn",
 "res://civic-cast-furnishing-drafts/PF_URB_DalesendLayeredLedge.tscn",
 "res://civic-cast-furnishing-drafts/PF_URB_StockwellPiercedCellScreen.tscn"]
func _initialize()->void:call_deferred("_run")
func digest(x:Variant)->String:
 var c=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(var_to_bytes(x));return c.finish().hex_encode()
func row(p:Node3D)->Dictionary:
 var mesh={}
 for role in ["Near","Far"]:
  var node=p.get_node(role) as MeshInstance3D
  var arr=node.mesh.surface_get_arrays(0)
  var fields=RenderingServer.mesh_get_surface(node.mesh.get_rid(),0);var enc={}
  for k in fields:
   if k!="material":enc[k]=digest(fields[k])
  mesh[role]={"actual_mesh_instance_id":node.mesh.get_instance_id(),"actual_shared_material_instance_id":node.mesh.surface_get_material(0).get_instance_id(),"decoded_full_arrays_sha256":digest(arr),"encoded_field_hashes":enc,"decoded_array_serialized_bytes":var_to_bytes(arr).size(),"range_begin":node.visibility_range_begin,"range_end":node.visibility_range_end,"custom_aabb":str(node.custom_aabb)}
 var shapes=[]
 for node:CollisionShape3D in p.find_children("*","CollisionShape3D",true,false):
  var shape=node.shape
  shapes.append({"node_path":str(p.get_path_to(node)),"native_shape_resource_identity":shape.get_instance_id(),"actual_local_transform":str(node.transform),"shape_type":shape.get_class(),"actual_size":str(shape.size)if shape is BoxShape3D else null})
 var markers=[]
 for node:Marker3D in p.find_children("*","Marker3D",true,false):
  markers.append({"path":str(p.get_path_to(node)),"actual_local_transform":str(node.transform)})
 return {"mesh_roles":mesh,"original_part_records_sha256":digest(p.part_records),"collision_shapes":shapes,"marker_local_transforms":markers}
func _run()->void:
 var forms=[]
 for path in PATHS:
  var packet=load(path) as PackedScene;assert(packet!=null)
  var entry={"scene":path,"instances":[]}
  for i in range(2):
   var parent=Node3D.new();root.add_child(parent)
   var start=Time.get_ticks_usec();var n=packet.instantiate() as Node3D;n.position=Vector3(i*4.25,0,0);parent.add_child(n);var elapsed=Time.get_ticks_usec()-start
   var snapshot=row(n);snapshot["observed_ready_setup_usec"]=elapsed;entry.instances.append(snapshot)
  forms.append(entry)
 var out={"scope":"Actual existing source repeated detached native game environment fixtures only. Read-only data; no gameplay, physics or source change, no visual/GPU/memory measurement.","engine":Engine.get_version_info().string,"forms":forms}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(out));f.close()
 print("ACTUAL_STATIC_FORM_RESOURCE_REUSE_PROBE ",forms.size()*2," instances")
 quit()
