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
 var s=load("res://PF_DoorCompletionActualReceiverR11.tscn").instantiate();root.add_child(s)
 for i in [1,3]:
  var g=s.get_node("Test"+str(i));g.get_node("OriginalStorefront/OriginalOpenDoorCasing").free();var d=g.get_node("NewFrame")
  proxy(d,d.get_node("Glass"),1024);proxy(d,d.get_node("Gaskets"),2048);proxy(d,d.get_node("Frame"),4096);proxy(d,d.get_node("Transom"),8192)
 for i in [2,3]:
  var d=s.get_node("Test"+str(i)+"/Leaf")
  for k in ["Core","Boards"]if i==2 else ["Body"]:proxy(d,d.get_node(k),16384)
  for t in ["Near","Far"]:proxy(d,d.get_node(t+"Pull"),32768 if t=="Near"else 65536)
  if i==3:
   proxy(d,d.get_node("Glass"),131072);proxy(d,d.get_node("Gaskets"),262144)
 await physics_frame;await physics_frame
 var z=.10
 for i in [1,3]:
  var x=(i-1)*12.+1.376
  for pr in [[.023,2.13],[1.225,2.13],[.624,2.057],[.624,2.201]]:
   var xx=x+float(pr[0]);var yy=float(pr[1]);var a=ray(Vector3(xx,yy,z+.09),Vector3(xx,yy,z+.11),1024);var b=ray(Vector3(xx,yy,z+.10),Vector3(xx,yy,z+.09),2048)
   var c=ray(Vector3(xx,yy,z+.11),Vector3(xx,yy,z+.09),1024);var d=ray(Vector3(xx,yy,z+.10),Vector3(xx,yy,z+.11),2048)
   var ok=not a.is_empty()and not b.is_empty()and not c.is_empty()and not d.is_empty();var f=(a.position.z-b.position.z)*1000. if ok else -10.;var r=(d.position.z-c.position.z)*1000. if ok else -10.
   ck("A006 "+str(i)+" actual transom glazing front/rear physical gasket contacts "+str(pr),ok and absf(f)<.10 and absf(r)<.10,[f,r])
 for i in [2,3]:
  var x=(i-1)*12.+1.376;var id="A-DOOR-00"+str(i+5);var d=s.get_node("Test"+str(i)+"/Leaf");var original_x=(1.110 if i==2 else 1.158)+d.get_node("NearPull").position.x
  for t in ["Near","Far"]:
   var lp=32768 if t=="Near"else 65536
   for yy in ([.973,1.077]if i==2 else[.835,1.065]):
    for dx in [-.008,0.,.008]:
     var xx=x+original_x+dx
     var a=ray(Vector3(xx,yy,z-.04),Vector3(xx,yy,z+.02),16384);var b=ray(Vector3(xx,yy,z+.02),Vector3(xx,yy,z-.04),lp)
     var c=ray(Vector3(xx,yy,z+.095),Vector3(xx,yy,z+.04),16384);var e=ray(Vector3(xx,yy,z+.04),Vector3(xx,yy,z+.095),lp)
     var ok=not a.is_empty()and not b.is_empty()and not c.is_empty()and not e.is_empty();var f=(b.position.z-a.position.z)*1000. if ok else -10.;var r=(c.position.z-e.position.z)*1000. if ok else -10.
     ck(id+" "+t+" actual original pull stem physical leaf contact "+str([yy,dx]),ok and f>.05 and f<.80 and r>.05 and r<.80,[f,r])
  if i==3:
   for pr in [[.160,1.0],[1.088,1.0],[.624,.280],[.624,1.830]]:
    var xx=x+float(pr[0]);var yy=float(pr[1]);var a=ray(Vector3(xx,yy,z+.018),Vector3(xx,yy,z+.04),131072);var b=ray(Vector3(xx,yy,z+.03),Vector3(xx,yy,z+.018),262144)
    var c=ray(Vector3(xx,yy,z+.04),Vector3(xx,yy,z+.018),131072);var d0=ray(Vector3(xx,yy,z+.03),Vector3(xx,yy,z+.04),262144)
    var ok=not a.is_empty()and not b.is_empty()and not c.is_empty()and not d0.is_empty();var f=(a.position.z-b.position.z)*1000. if ok else -10.;var r=(d0.position.z-c.position.z)*1000. if ok else -10.
    ck(id+" actual glazing physical front/rear edge seal contact "+str(pr),ok and absf(f)<.10 and absf(r)<.10,[f,r])
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual native source geometric glass/gasket plane and original decorative pull mount contact, not optics/operating hardware.","checks":checks,"failed":failed},"  ")+"\n");f.close();print("ACTUAL EDGE AND PULL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
