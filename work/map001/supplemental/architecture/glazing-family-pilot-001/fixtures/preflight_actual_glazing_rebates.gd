extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var names=["WellingfordDeepPictureCasing","BramblegateFourLightFixedGrid","CresswellArchedHeadCasing"];var data={};var fails=[]
 for i in range(3):
  var id="A-WINDOW_FRAME-00"+str(i+5);var n=names[i];var p="res://assets/map001/architecture/"+id+"/"+n+"/PF_URB_"+n+"_00"+str(i+5)+".tscn";var frame=load(p).instantiate();root.add_child(frame);frame.position.x=i*3.
  for t in ["Near","Far"]:proxy(frame,frame.get_node(t),1024 if t=="Near"else 2048)
 await physics_frame;await physics_frame
 for i in range(3):
  var id="A-WINDOW_FRAME-00"+str(i+5);var x=i*3.;var d={}
  for t in ["Near","Far"]:
   var l=1024 if t=="Near"else 2048;var rows=[];var heads=[];var mid=[];var arch=[]
   for z in [-.102,-.100,-.0895,-.086,-.084,-.081,-.078]:
    for y in [.20,.40,.58]:
     var a=ray(Vector3(x+.22,y,z),Vector3(x-.1,y,z),l);var b=ray(Vector3(x+.95,y,z),Vector3(x+1.3,y,z),l)
     if a.is_empty()or b.is_empty():fails.append([id,t,"outer",y,z])
     else:rows.append([y,z,a.position.x-x,b.position.x-x])
    for px in [.22,.38,.85]:
     var a=ray(Vector3(x+px,.22,z),Vector3(x+px,-.1,z),l)
     if a.is_empty():fails.append([id,t,"bottom",px,z])
     else:heads.append([px,z,a.position.y])
    if i==1:
     for y in [.2,.4,.9,1.1]:
      var a=ray(Vector3(x+.3,y,z),Vector3(x+.75,y,z),l);var b=ray(Vector3(x+.9,y,z),Vector3(x+.45,y,z),l)
      if a.is_empty()or b.is_empty():fails.append([id,t,"cross",y,z])
      else:mid.append([y,z,a.position.x-x,b.position.x-x])
     for px in [.2,.4,.8,1.0]:
      var a=ray(Vector3(x+px,.30,z),Vector3(x+px,1.1,z),l);var b=ray(Vector3(x+px,1.1,z),Vector3(x+px,.30,z),l)
      if a.is_empty()or b.is_empty():fails.append([id,t,"crosshorizontal",px,z])
      else:mid.append(["horizontal",px,z,a.position.y,b.position.y])
    if i==2:
     for px in [.16,.24,.36,.48,.6,.72,.84,.96,1.04]:
      var hi=ray(Vector3(x+px,.60,z),Vector3(x+px,1.5,z),l)
      if hi.is_empty():fails.append([id,t,"arch",px,z])
      else:arch.append([px,z,hi.position.y])
   d[t]={"outer":rows,"head":heads,"cross":mid,"arch":arch}
  data[id]=d
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual":data,"failed":fails},"  ")+"\n");f.close();print("Actual native frame rebate preflight failed ",fails);quit(0 if fails.is_empty()else 6)
