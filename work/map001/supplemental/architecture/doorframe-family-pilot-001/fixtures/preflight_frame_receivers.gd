extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();c.shape=m.mesh.create_trimesh_shape();c.shape.backface_collision=true;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,l))
func go():
 var results={}
 var defs=[["BramleyCenteredPictureShop","001",1.376,.10],["CresswellRecessedArchShop","003",1.376,.10],["HarrowgateSideEntryGridDisplay","002",.12,.10]]
 for i in range(3):
  var a=defs[i];var n=load("res://assets/map001/architecture/A-STOREFRONT-"+a[1]+"/"+a[0]+"/PF_URB_"+a[0]+"_"+a[1]+".tscn").instantiate();root.add_child(n);n.position.x=16.*i
  for k in ["Near","Far","Rear"]:
   proxy(n,n.get_node(k),1024*(["Near","Far","Rear"].find(k)+1))
  if n.has_node("Reveal"):proxy(n,n.get_node("Reveal"),8192)
  if i!=1:n.get_node("OriginalOpenDoorCasing").free()
  await physics_frame;await physics_frame
  var x=16.*i+float(a[2]);var rz=float(a[3]);var rows=[]
  for z in [.002,.025,.065,.10,.145]:
   for y in [.15,.5,1.0,1.5,2.0]:
    for l in [1024,2048]:
     var L=ray(Vector3(x+.624,y,rz+z),Vector3(x-.1,y,rz+z),l);var R=ray(Vector3(x+.624,y,rz+z),Vector3(x+1.348,y,rz+z),l);var T=ray(Vector3(x+.624,2.1,rz+z),Vector3(x+.624,2.32,rz+z),l)
     rows.append({"z":z,"y":y,"layer":l,"left":null if L.is_empty()else L.position.x-x,"right":null if R.is_empty()else R.position.x-x,"head":null if T.is_empty()else T.position.y})
  var near_max=0.
  var failures=0
  for r in rows:
   if r.left==null or r.right==null or r.head==null:failures+=1;continue
   var delta=maxf(absf(r.left),maxf(absf(r.right-1.248),absf(r.head-2.224)));near_max=maxf(near_max,delta)
   if delta>.0001:failures+=1
  results[a[1]]={"source":n.scene_file_path,"sha":FileAccess.get_sha256(n.scene_file_path),"samples":rows,"max_abs_m":near_max,"failures":failures}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(results,"  ")+"\n");f.close();print("PREFLIGHT ",results["001"].failures," ",results["003"].failures," ",results["002"].failures);quit(0)
