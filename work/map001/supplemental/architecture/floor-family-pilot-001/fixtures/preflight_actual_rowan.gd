extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,layer:int):
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0;var c=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,layer:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var rowan=load("res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn").instantiate();root.add_child(rowan)
 proxy(rowan,rowan.get_node("NearParquet"),1024);proxy(rowan,rowan.get_node("FarParquet"),2048)
 proxy(rowan,rowan.get_node("ReceivingBond"),4096);proxy(rowan,rowan.get_node("ExistingConcreteSubfloor"),8192)
 await physics_frame;await physics_frame
 var report={}
 for tier in ["Near","Far"]:
  var layer=1024 if tier=="Near"else 2048;var h=[];var edge=[];var miss=0
  var m=rowan.get_node(tier+"Parquet")as MeshInstance3D
  for i in range(21):
   for j in range(21):
    var x=lerpf(.002,1.998,i/20.);var z=lerpf(.002,1.998,j/20.)
    var v=ray(Vector3(x,.05,z),Vector3(x,-.20,z),layer|4096)
    if not v.is_empty():h.append(v.position.y)
    else:miss+=1
    if i in [0,20]or j in [0,20]:edge.append([x,z,v.position.y if not v.is_empty()else null])
  var c=rowan.get_node("FloorContact/NominalWalkingSurface")as CollisionShape3D
  report[tier]={"top_range_m":[h.min(),h.max()],"miss":miss,"edge":edge,"aabb":[str(m.mesh.get_aabb().position),str(m.mesh.get_aabb().size)],"collider":[str(c.position),str(c.shape.size)]}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close()
 print("Actual Rowan ",report.Near.top_range_m," ",report.Far.top_range_m," misses ",report.Near.miss," ",report.Far.miss);quit()
