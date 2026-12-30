extends SceneTree
## Original/active detached decorative architecture native source identity only. No source edits, no structural/real functionality or GPU.
const INPUTS=[
 ["005","R1","res://assets/map001/architecture/A-COLUMN_BEAM-005/AshmereTimberLintelSpan/PF_URB_AshmereTimberLintelSpan_005.tscn"],
 ["005","R11","res://assets/map001/architecture/A-COLUMN_BEAM-005/AshmereTimberLintelSpanR11/PF_URB_AshmereTimberLintelSpan_005.tscn"],
 ["006","R1","res://assets/map001/architecture/A-COLUMN_BEAM-006/KestrelfordOpenFlangeSpan/PF_URB_KestrelfordOpenFlangeSpan_006.tscn"],
 ["006","R11","res://assets/map001/architecture/A-COLUMN_BEAM-006/KestrelfordOpenFlangeSpanR11/PF_URB_KestrelfordOpenFlangeSpan_006.tscn"]]
func _initialize()->void:call_deferred("_run")
func sha_bytes(x:PackedByteArray)->String:
 var c=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(x);return c.finish().hex_encode()
func _run()->void:
 var records=[]
 for a in INPUTS:
  var res=load(a[2])as PackedScene;assert(res!=null)
  var p=res.instantiate() as Node3D;root.add_child(p)
  var meshes=[];var shapes=[]
  for node:MeshInstance3D in p.find_children("*","MeshInstance3D",true,false):
   var mesh=node.mesh;assert(mesh!=null)
   var rows=[]
   for i in range(mesh.get_surface_count()):
    var arr=mesh.surface_get_arrays(i)
    var enc=RenderingServer.mesh_get_surface(mesh.get_rid(),i);var enc_hashes={}
    for k in enc:
     if k!="material":enc_hashes[k]=sha_bytes(var_to_bytes(enc[k]))
    rows.append({"decoded_full_sha256":sha_bytes(var_to_bytes(arr)),"encoded_field_sha256":enc_hashes,"vertex_count":arr[Mesh.ARRAY_VERTEX].size(),"index_count":0 if arr[Mesh.ARRAY_INDEX]==null else arr[Mesh.ARRAY_INDEX].size()})
   meshes.append({"role":str(node.name),"native_resource_path":mesh.resource_path,"native_material_path":node.material_override.resource_path,"range_begin":node.visibility_range_begin,"range_end":node.visibility_range_end,"native_faces_count":int(mesh.get_faces().size()/3),"aabb":str(mesh.get_aabb()),"surface_roles":rows})
  for node:CollisionShape3D in p.find_children("*","CollisionShape3D",true,false):
   var shape=node.shape
   shapes.append({"role":str(node.name),"native_shape_resource_path":shape.resource_path,"native_shape_type":shape.get_class(),"native_faces_sha256":sha_bytes(var_to_bytes(shape.get_faces()))if shape is ConcavePolygonShape3D else null})
  records.append({"asset":a[0],"revision":a[1],"native_scene":a[2],"actual_meshes":meshes,"actual_collision_resources":shapes})
 var result={"scope":"Actual prior R1 and active R11 exact native geometry/resource role read-only diagnostic. No native rerun of physical fit or GPU. Prior failures remain held.","engine":Engine.get_version_info().string,"records":records}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close()
 print("ACTUAL_BEAM_ACTIVE_REVISION_SCENES ",records.size());quit()
