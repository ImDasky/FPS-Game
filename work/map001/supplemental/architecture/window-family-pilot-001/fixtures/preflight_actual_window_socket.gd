extends SceneTree
func _initialize():go.call_deferred()
func ray(a:Vector3,b:Vector3,lay:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,lay);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var m=load("res://assets/map001/architecture/A-WINDOW_FRAME-003/Holbeck/SM_URB_HolbeckFixtureReceiverMasonry_003.obj")as Mesh
 var b=StaticBody3D.new();b.collision_layer=1024;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);root.add_child(b)
 await physics_frame;await physics_frame
 var sides=[];var levels=[];var failed=[];var clear=0
 for z in [-.16,-.13,-.100,-.08,-.045]:
  for y in [.10,.30,.60,.9,1.2]:
   var l=ray(Vector3(.6,y,z),Vector3(-.3,y,z),1024);var r=ray(Vector3(.6,y,z),Vector3(1.5,y,z),1024)
   if l.is_empty()or r.is_empty():failed.append(["side",y,z])
   else:sides.append([y,z,l.position.x,r.position.x])
  for x in [.10,.3,.6,.9,1.1]:
   var lo=ray(Vector3(x,.6,z),Vector3(x,-.3,z),1024);var hi=ray(Vector3(x,.6,z),Vector3(x,1.6,z),1024)
   if lo.is_empty()or hi.is_empty():failed.append(["level",x,z])
   else:levels.append([x,z,lo.position.y,hi.position.y])
 for x in [.10,.3,.6,.9,1.1]:
  for y in [.1,.4,.7,1.0,1.25]:
   if ray(Vector3(x,y,.15),Vector3(x,y,-.35),1024).is_empty():clear+=1
   else:failed.append(["original aperture",x,y])
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"sides":sides,"levels":levels,"clear_aperture_count":clear,"failed":failed},"  ")+"\n");f.close();print("Original exact socket preflight ",clear,"/25 clear, failed ",failed);quit(0 if failed.is_empty()else 6)
