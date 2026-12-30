extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,layer:int):
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0;var c=CollisionShape3D.new()
 var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,layer:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var frame=load("res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn").instantiate()
 root.add_child(frame);proxy(frame,frame.get_node("Near/Frame"),1024);proxy(frame,frame.get_node("Far/Frame"),2048);proxy(frame,frame.get_node("Near/Buffers"),4096);proxy(frame,frame.get_node("Far/Buffers"),8192)
 await physics_frame;await physics_frame
 var data={};var fail=[]
 for tier in ["Near","Far"]:
  var layer=1024 if tier=="Near" else 2048;var bl=4096 if tier=="Near" else 8192
  var stop=[];var inside=[];var pads=[]
  for y in [.15,.315,.7,1.1,1.5,1.895,2.1]:
   for x in [.012,.016,.020,1.228,1.232,1.236]:
    var h=ray(Vector3(x,y,-.05),Vector3(x,y,.16),layer)
    if h.is_empty():fail.append([tier,"stop",x,y])
    else:stop.append([x,y,h.position.z])
  for z in [.008,.015,.030,.048,.051]:
   for y in [.10,.4,.9,1.4,1.9,2.15]:
    var l=ray(Vector3(.624,y,z),Vector3(-.06,y,z),layer);var r=ray(Vector3(.624,y,z),Vector3(1.30,y,z),layer)
    if l.is_empty() or r.is_empty():fail.append([tier,"jamb",y,z])
    else:inside.append([y,z,l.position.x,r.position.x])
   var t=ray(Vector3(.624,1.5,z),Vector3(.624,2.30,z),layer)
   if t.is_empty():fail.append([tier,"head",z])
   else:inside.append(["head",z,t.position.y])
  for y in [.315,1.10,1.895]:
   var h=ray(Vector3(1.2333,y+.0004,-.1),Vector3(1.2333,y+.0004,.16),bl)
   if h.is_empty():fail.append([tier,"buffer",y])
   else:pads.append([y,h.position.z])
  data[tier]={"stop":stop,"inside":inside,"pads":pads}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual_native_frame":data,"failed":fail},"  "));f.close();print("PREFLIGHT original actual native frame failures ",fail);quit(0 if fail.is_empty()else 6)
