extends SceneTree
func _initialize():go.call_deferred()
func go():
 var r=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var q=StaticBody3D.new();q.collision_layer=1024;q.collision_mask=0;var s=CollisionShape3D.new();var shape=r.get_node('Near/PiercedRenderedShell').mesh.create_trimesh_shape();shape.backface_collision=true;s.shape=shape;q.add_child(s);r.add_child(q);await physics_frame;await physics_frame
 var points=[];var lo=INF;var hi=-INF
 for x in [.904,.929,.954,.979,1.807,1.832,1.857,1.882]:
  for y in [1.12,1.16,1.20,1.24,2.11,2.15,2.19,2.23]:
   var ray=PhysicsRayQueryParameters3D.create(Vector3(x,y,.8),Vector3(x,y,-.6),1024);ray.hit_back_faces=true;var h=root.world_3d.direct_space_state.intersect_ray(ray)
   if h.is_empty():points.append([x,y,null]);continue
   lo=minf(lo,h.position.z);hi=maxf(hi,h.position.z);points.append([x,y,h.position.z])
 var o={'scope':'Actual original untouched Ridgemere native front plaster shell, static geometric socket reference. No shutters in this inspection.','source_mesh':r.get_node('Near/PiercedRenderedShell').mesh.resource_path,'probes':points,'minmax_z_m':[lo,hi]};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,'  ')+'\n');f.close();print('EXACT RECEIVER ',points.size(),' ',lo,' ',hi);quit(0)
