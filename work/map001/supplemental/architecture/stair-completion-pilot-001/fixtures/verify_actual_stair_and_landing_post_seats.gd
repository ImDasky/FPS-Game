extends SceneTree
var checks={};var failed=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failed.append(k)
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var s=load("res://PF_StairCompletionActualFixture.tscn").instantiate();root.add_child(s);var a=s.get_node("Test1/Draft");var b=s.get_node("Test2/Draft")
 proxy(a,a.get_node("Treads"),1024);proxy(a,a.get_node("Strings"),2048);proxy(a,a.get_node("Landings"),4096);proxy(a,a.get_node("Rail"),8192)
 proxy(b,b.get_node("Near"),16384);proxy(b,b.get_node("Far"),32768);proxy(b,b.get_node("Rail"),65536)
 await physics_frame;await physics_frame
 for i in range(6):
  var z=-(i+.5)*.29;var y=(i+1)/6.
  for x in [.05,1.45]:
   var tr=ray(Vector3(x,y-.07,z),Vector3(x,y+.02,z),1024);var support=ray(Vector3(x,y+.02,z),Vector3(x,y-.1,z),2048);var ok=not tr.is_empty()and not support.is_empty();var e=(support.position.y-tr.position.y)*1000. if ok else -10.
   ck("A005 actual tread underside to physical cleat top seat "+str([i,x]),ok and absf(e)<.10,e)
 for x in [.045,1.455]:
  for z in [-2.17,-2.60]:
   var q=ray(Vector3(x,1.03,z),Vector3(x,.9,z),4096);var f=ray(Vector3(x,.965,z),Vector3(x,1.05,z),8192);var ok=not q.is_empty()and not f.is_empty();var d=(q.position.y-f.position.y)*1000. if ok else -10.
   ck("A005 physical metal upper landing post seat "+str([x,z]),ok and d>.05 and d<2.5,d)
 var coords=[]
 for x in [.045,1.955]:
  for z in [.045,1.,1.955]:coords.append([x,z])
 coords.append_array([[.25,1.955],[1.75,1.955]])
 for t in ["Near","Far"]:
  var l=16384 if t=="Near"else 32768
  for p in coords:
   var x=9.75+float(p[0]);var z=-8.+float(p[1]);var q=ray(Vector3(x,3.04,z),Vector3(x,2.95,z),l);var f=ray(Vector3(x,2.965,z),Vector3(x,3.04,z),65536);var ok=not q.is_empty()and not f.is_empty();var e=(q.position.y-f.position.y)*1000. if ok else -10.
   ck("A006 "+t+" actual decorative landing rail foot true seated "+str(p),ok and e>.05 and e<2.5,e)
 for dir in [-1.,1.]:
  var group=s.get_node("Test2");var p=load("res://player/relay_player.tscn").instantiate();p.local_input_enabled=false;group.add_child(p);p.position=Vector3(.75,3.03,-7.);await physics_frame;await physics_frame;var ground=0
  for j in range(100):
   p.step_motion(1./60.,Vector2(dir,0));await physics_frame
   if p.is_on_floor():ground+=1
  ck("A006 actual side guard decorative source stops unchanged local original controller "+str(dir),(p.position.x>-.10 if dir<0 else p.position.x<1.60) and absf(p.position.y-3.)<.075 and ground>=95,[p.position.x,p.position.y,p.position.z,ground]);p.queue_free();await process_frame
 var f0=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f0.store_string(JSON.stringify({"scope":"Actual native physical decorative seating and original local controller side negative. No real structural/guard compliance.","checks":checks,"failed":failed},"  ")+"\n");f0.close();print("ACTUAL SEAT_AND_SIDE ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
