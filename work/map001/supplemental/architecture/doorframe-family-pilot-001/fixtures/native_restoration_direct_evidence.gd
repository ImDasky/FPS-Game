extends SceneTree
func _initialize():go.call_deferred()
func va(a:Vector3):return [a.x,a.y,a.z]
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var e=JSON.parse_string(FileAccess.get_file_as_string("res://doorframe-family-expected.json"));var s=load("res://PF_DoorFrameActualFamilyReceiver.tscn").instantiate();root.add_child(s);var data={}
 for i in range(1,4):
  var id="A-DOOR_FRAME-00"+str(i+2);var g=e[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var d=group.get_node("DraftFrame");group.get_node("OriginalReceiver/OriginalOpenDoorCasing").free()
  for k in ["Near","Far","Backing"]:
   if d.has_node(k):proxy(d,d.get_node(k),8192 if k=="Near"else(16384 if k=="Far"else 32768))
  await physics_frame;await physics_frame
  var org=d.position;var records={}
  for p in ["before","wrong","restored"]:
   if p=="wrong":d.position.x+=.020
   elif p=="restored":d.position=org
   await physics_frame;await physics_frame
   var x=16.*(i-1)+float(a.door_x);var z=float(a.door_z);var start=Vector3(x-.06,1.1,z+.10);var end=Vector3(x+.08,1.1,z+.10)
   var rec={"start":va(start),"end":va(end),"original_x":x,"draft_transform_position":va(d.global_position),"layers":{}}
   for t in ["Near","Far"]:
    var l=(8192 if t=="Near"else 16384)|(32768 if a.kind=="stone"else 0)
    var ri=ray(start,end,l);var faces=[];var indexed=[]
    for k in [t,"Backing"]:
     if d.has_node(k):
      var m=d.get_node(k)as MeshInstance3D
      # Actual mesh-local vertices; Python uses float64 exact native vertices and actual global origin.
      for v in m.mesh.get_faces():faces.append(va(v))
      var a0=m.mesh.surface_get_arrays(0);var vv=a0[Mesh.ARRAY_VERTEX];var ix=a0[Mesh.ARRAY_INDEX]
      for j in ix:indexed.append(va(vv[j]))
    rec.layers[t]={"physics_hit":null if ri.is_empty()else va(ri.position),"actual_native_mesh_local_triangle_vertices":faces,"actual_indexed_native_visual_triangle_vertices":indexed}
   records[p]=rec
  data[id]=records
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data)+"\n");f.close();quit()
