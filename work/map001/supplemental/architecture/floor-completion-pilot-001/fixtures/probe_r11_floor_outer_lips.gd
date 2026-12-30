extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,l))
func go():
 var s=load("res://PF_FloorCompletionActualReceiverR11.tscn").instantiate();root.add_child(s);var records={};var failed=[]
 for i in range(1,3):
  var id="A-FLOOR-00"+str(i+4);var g=s.get_node("Test"+str(i));var d=g.get_node("Draft");var old=g.get_node("OldLeft")
  proxy(old,old.get_node("Near"),1024);proxy(old,old.get_node("Far"),2048);proxy(old,old.get_node("ActualSlab"),4096);proxy(old,old.get_node("JointFill"),4096)
  var k="Collar"if i==1 else "Plates";var m=d.get_node(k)as MeshInstance3D;proxy(d,m,8192)
  await physics_frame;await physics_frame
  var x=(i-1)*8.;var rows=[]
  for z in [.125,.25,.375,.625,.75,.875,1.125,1.25,1.375,1.625,1.75,1.875]:
   for t in ["Near","Far"]:
    var l=(1024 if t=="Near"else 2048)|4096
    var a=ray(Vector3(x-.001,.03,z),Vector3(x-.001,-.10,z),l);var b=ray(Vector3(x+.001,.03,z),Vector3(x+.001,-.10,z),8192)
    var ok=not a.is_empty()and not b.is_empty();var delta=(b.position.y-a.position.y)*1000. if ok else INF
    rows.append({"z":z,"tier":t,"old_y":null if a.is_empty()else a.position.y,"new_y":null if b.is_empty()else b.position.y,"delta_mm":delta,"pass":ok and absf(delta)<.15})
    if not ok or absf(delta)>=.15:failed.append([id,z,t,delta])
  records[id]={"actual_rim_source":rows,"actual_native_triangles":m.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Original native physical depressed floor rim strict +/-0.15mm; source visual geometry actual separate from nominal collision.","checks":records,"failed":failed},"  ")+"\n");f.close();print("INITIAL OUTER LIP FAILURES ",failed.size());quit()
