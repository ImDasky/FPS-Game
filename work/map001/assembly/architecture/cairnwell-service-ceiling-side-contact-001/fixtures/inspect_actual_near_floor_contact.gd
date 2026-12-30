extends SceneTree
# Exact inspected original floor near-tier recessed locations. Only the local sampled strip is classified, not whole-floor visual quality.
func _initialize():run.call_deferred()
func proxy(r:Node3D,m:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0;var q=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;q.shape=s;b.add_child(q);r.add_child(b);b.global_transform=m.global_transform
func rr(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func run():
 var r=load("res://PF_CairnwellServiceCeilingSideContact001.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 for i in range(4):
  var w=r.get_node("East%d"%i)
  proxy(r,w.get_node("Visual/WoodNear"),2);proxy(r,w.get_node("Visual/Core"),4)
  var f=r.get_node("Floor1_%d"%i)
  proxy(r,f.get_node("NearParquet"),8);proxy(r,f.get_node("FarParquet"),16);proxy(r,f.get_node("ReceivingBond"),32)
 await physics_frame;await physics_frame
 var count=0;var deep=0;var under=0;var outside=0;var primary=[];var face=[];var deep_range=[]
 var records=[]
 for i in range(4):
  for zi in range(41):
   var z=2*i+1.82+zi*.003
   var sk=rr(Vector3(3.60,-2.988,z),Vector3(4.02,-2.988,z),2|4)
   if not sk.is_empty():face.append(sk.position.x)
   for xi in range(101):
    var x=3.76+xi*.002
    var n=rr(Vector3(x,-2.90,z),Vector3(x,-3.10,z),8)
    var f=rr(Vector3(x,-2.90,z),Vector3(x,-3.10,z),16)
    var b=rr(Vector3(x,-2.90,z),Vector3(x,-3.10,z),32)
    if n.is_empty()or f.is_empty()or b.is_empty()or sk.is_empty():continue
    count+=1
    var d=(-3.0-n.position.y)*1000.
    if d>3.:
     deep+=1
     if x>=sk.position.x:under+=1
     else:outside+=1
     records.append([i,x,z,d,(-3.-f.position.y)*1000.,(n.position.y-b.position.y)*1000.,sk.position.x,x-sk.position.x])
     deep_range.append(d)
   if zi==20:
    var x=3.895
    var n=rr(Vector3(x,-2.90,z),Vector3(x,-3.10,z),8);var f=rr(Vector3(x,-2.90,z),Vector3(x,-3.10,z),16);var b=rr(Vector3(x,-2.90,z),Vector3(x,-3.10,z),32)
    if not n.is_empty()and not f.is_empty()and not b.is_empty()and not sk.is_empty():primary.append({"wall":i+4,"x":x,"z":z,"native_source_near_depth_mm":(-3.-n.position.y)*1000.,"source_far_depth_mm":(-3.-f.position.y)*1000.,"source_near_vs_actual_bond_surface_mm":(n.position.y-b.position.y)*1000.,"actual_room_side_base_surface_x":sk.position.x,"inside_covered_footprint_mm":(x-sk.position.x)*1000.})
 var q={"scope":"Separate actual source diagnostic around four reported near-floor contact fails. 3mm depth classifier; count under/exposed relative to actual original skirting/core front at 12mm above nominal floor. No direct visibility from player position, no whole-floor closure, no geometry alterations.","actual_probes":count,"near_recess_gt_3mm":deep,"recess_at_or_behind_original_base_front":under,"recess_in_front_of_base":outside,"actual_room_side_base_x_range": [face.min(),face.max()],"near_recess_depth_range_mm":[deep_range.min(),deep_range.max()],"four_original_failed_sample_locations":primary,"deep_ray_results":records}
 var o=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);o.store_string(JSON.stringify(q,"  ")+"\n");o.close();print("CAIRNWELL_FLOOR_DIAGNOSTIC ",count," ",deep," ",under," ",outside," ",primary);quit(0)
