extends SceneTree
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,node:MeshInstance3D):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=2048
 var c=CollisionShape3D.new();var sh=node.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s);s.global_transform=node.global_transform
func run():
 var r=load("res://PF_BriarwellActualApartmentReceiver_008.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 proxy(r,r.get_node("OriginalRowanA/NearParquet"));proxy(r,r.get_node("OriginalRowanB/NearParquet"))
 await physics_frame;await physics_frame
 var result={};var passes=0
 for nam in ["OriginalElsenDesk","OriginalIdraChair"]:
  var inst=r.get_node(nam);var mins={};var data={}
  for n in inst.find_children("*","MeshInstance3D",true,false):
   if not n.name.to_lower().begins_with("near"):continue
   for i in range(n.mesh.get_surface_count()):
    var v=n.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
    for pt in v:
     var w=n.to_global(pt)
     if absf(w.y)>.001:continue
     var q=inst.to_local(w)
     var key=str(int(q.x>0))+str(int(q.z>0))
     if not data.has(key):data[key]={}
     data[key][str(Vector3i(roundi(w.x*100000),roundi(w.y*100000),roundi(w.z*100000)))]=w
  var rows=[];var support=0;var wrong=0
  for k in data:
   var count=0;var contacts=0;var errors=[];var lifted=0
   for w in data[k].values():
    var h=ray(w+Vector3.UP*.04,w-Vector3.UP*.03,2048)
    count+=1
    if not h.is_empty():
     var e=w.y-h.position.y;errors.append(e*1000)
     if absf(e)<.0018:contacts+=1
     if absf(e+.010)>.0018:lifted+=1
   if contacts>0:support+=1
   if lifted>0:wrong+=1
   rows.append({"quadrant":k,"actual_bottom_vertices":count,"actual_parquet_contacts_within_1_8mm":contacts,"all_hit_signed_gap_mm":errors,"deliberately_lifted_10mm_rejected":lifted})
  result[nam]={"groups":rows,"actual_foot_groups_supported":support,"lifted_groups_rejected":wrong}
  if data.size()==4 and support==4 and wrong==4:passes+=1
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Actual original imported furniture bottom vertices and original Rowan visible face mesh casts; 10mm raised negative control, no furniture changes. Exact sampled contact only.","passes":passes,"target":2,"results":result},"  ")+"\n");f.close();print("BRIARWELL_FURNITURE ",passes,"/2 ",result);quit(0 if passes==2 else 6)
