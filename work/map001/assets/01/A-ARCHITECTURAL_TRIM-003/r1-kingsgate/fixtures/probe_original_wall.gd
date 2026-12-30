extends SceneTree
func _initialize():go.call_deferred()
func go():
 var w=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate();root.add_child(w);var b=StaticBody3D.new();b.collision_layer=1024;b.collision_mask=0;var sh=CollisionShape3D.new();var s=w.get_node('Near/PiercedRenderedShell').mesh.create_trimesh_shape();s.backface_collision=true;sh.shape=s;b.add_child(sh);w.add_child(b);await physics_frame;await physics_frame
 var values=[];var lo=INF;var hi=-INF
 for i in range(1,40):
  var x=i*.1
  for y in [.570,.625,.690,.742]:
   var r=PhysicsRayQueryParameters3D.create(Vector3(x,y,.8),Vector3(x,y,-.2),1024);r.hit_back_faces=true;var h=root.world_3d.direct_space_state.intersect_ray(r)
   if h.is_empty():values.append([x,y,null]);continue
   var z=h.position.z;lo=minf(lo,z);hi=maxf(hi,z);values.append([x,y,z])
 var v={'asset':'Kingsgate receiver original wall sampling','scope':'Native actual original Ridgemere shell below both windows. No new trim present.','minmax_z_m':[lo,hi],'samples':values};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(v,'  ')+'\n');f.close();print('KINGS_GATE_SOCKET ',values.size(),' original points ',lo,' ',hi);quit(0)
