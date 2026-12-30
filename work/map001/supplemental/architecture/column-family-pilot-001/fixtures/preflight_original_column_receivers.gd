extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,lay:int):
 var b=StaticBody3D.new();b.collision_layer=lay;b.collision_mask=0;var c=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,mask:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,mask);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var c=load("res://assets/map001/architecture/A-CEILING-004/Cairnwell/PF_URB_CairnwellExposedBeamSoffit_004.tscn").instantiate();root.add_child(c);c.position.y=3.
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048
  for n in ["Beam","Slab"]:proxy(c,c.get_node(t+"/"+n),l)
 var f=load("res://assets/map001/architecture/A-FLOOR-002/Harecroft/PF_URB_HarecroftScoredScreed_002.tscn").instantiate();root.add_child(f);f.position.x=1.5
 for t in ["Near","Far"]:proxy(f,f.get_node(t),4096 if t=="Near"else 8192)
 await physics_frame;await physics_frame
 var res={};var fail=[]
 for id in ["001","002","003"]:
  var x=2. if id=="001" else (.5 if id=="002" else 3.0)
  # same exact original floor shifted only in detached fixture on .5m grid. Column at center of unbroken actual local field.
  f.position.x=x-.5;await physics_frame;await physics_frame
  var data={}
  for t in ["Near","Far"]:
   var a=1024 if t=="Near"else 2048;var b=4096 if t=="Near"else 8192;var floor=[];var ceiling=[];var rows=[]
   for dx in [-.16,-.08,0.,.08,.16]:
    for dz in [-.16,-.08,0.,.08,.16]:
     var p=Vector3(x+dx,0,.5+dz)
     var h=ray(p+Vector3(0,.05,0),p+Vector3(0,-.2,0),b)
     var q=ray(p+Vector3(0,2.6,0),p+Vector3(0,3.1,0),a)
     if h.is_empty()or q.is_empty():fail.append([id,t,dx,dz])
     else:floor.append(h.position.y);ceiling.append(q.position.y);rows.append([dx,dz,h.position.y,q.position.y])
   data[t]={"floor_range":[floor.min(),floor.max()],"ceiling_range":[ceiling.min(),ceiling.max()],"samples":rows}
  res[id]=data
 var r=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);r.store_string(JSON.stringify({"actual_original":res,"failed":fail},"  ")+"\n");r.close();print("Actual original seats failed ",fail);quit(0 if fail.is_empty()else 6)
