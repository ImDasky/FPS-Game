extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var wall=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate();root.add_child(wall)
 for t in ["Near","Far"]:proxy(wall,wall.get_node(t+"/PiercedRenderedShell"),1024 if t=="Near"else 2048)
 var fs=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn").instantiate();root.add_child(fs);fs.position=Vector3(6,0,0)
 await physics_frame;await physics_frame
 var d={};var fail=[]
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048;var rows=[]
  for y in [.14,.4,.65,1.,1.4,1.8,2.2,2.6,2.9]:
   for z in [.03,.08,.13,.18,.23]:
    var a=ray(Vector3(-.3,y,z),Vector3(.3,y,z),l);var b=ray(Vector3(4.3,y,z),Vector3(3.7,y,z),l)
    if a.is_empty()or b.is_empty():fail.append([t,y,z])
    else:rows.append([y,z,a.position.x,b.position.x])
  d[t]=rows
 var count=0
 for x in [6.01,6.4,7.,7.5,7.99]:
  for z in [.02,.5,1.,1.5,1.98]:
   var h=ray(Vector3(x,.1,z),Vector3(x,-.2,z),1)
   if not h.is_empty()and absf(h.position.y)<.00005:count+=1
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual_original_wall_endpoints":d,"original_nominal_floor_rays":count,"failed":fail},"  ")+"\n");f.close();print("actual original ends ",d.Near[0]," ",d.Far[0]," floor ",count," failures ",fail);quit(0 if fail.is_empty()and count==25 else 6)
