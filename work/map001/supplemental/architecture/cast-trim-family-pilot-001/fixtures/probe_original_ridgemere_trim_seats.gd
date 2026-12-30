extends SceneTree
func _initialize(): go.call_deferred()
func go():
 var w=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate()
 root.add_child(w)
 var b=StaticBody3D.new();b.collision_layer=1024;b.collision_mask=0
 var sh=CollisionShape3D.new();var s=w.get_node("Near/PiercedRenderedShell").mesh.create_trimesh_shape();s.backface_collision=true;sh.shape=s;b.add_child(sh);w.add_child(b)
 await physics_frame;await physics_frame
 var boxes={"cornice":[0.01,3.99,2.76,2.954],"shaft":[3.52,3.70,.21,2.58],"apron":[.99,1.89,.29,.61]}
 var data={}
 for key in boxes:
  var dims=boxes[key];var list=[];var mn=INF;var mx=-INF;var hits=0
  for a in range(19):
   for c in range(11):
    var x=lerpf(dims[0],dims[1],a/18.);var y=lerpf(dims[2],dims[3],c/10.)
    var ray=PhysicsRayQueryParameters3D.create(Vector3(x,y,.8),Vector3(x,y,-.2),1024);ray.hit_back_faces=true
    var h=root.world_3d.direct_space_state.intersect_ray(ray)
    if h.is_empty():list.append([x,y,null]);continue
    var z=h.position.z;mn=minf(mn,z);mx=maxf(mx,z);hits+=1;list.append([x,y,z])
  data[key]={"samples":list,"hits":hits,"count":list.size(),"min_z":mn,"max_z":mx}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close();print(data.keys());quit()
