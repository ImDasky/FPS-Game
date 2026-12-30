extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,l))
func go():
 var sp="res://assets/map001/architecture/A-STAIR_LANDING-003/BramwellStraightResidentialFlight/PF_URB_BramwellStraightResidentialFlight_003.tscn";var fp="res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn";var s=load(sp).instantiate();root.add_child(s);var f=load(fp).instantiate();root.add_child(f);f.position=Vector3(-.25,3,-10)
 for t in ["Near","Far"]:
  proxy(s,s.get_node(t),1024 if t=="Near"else 2048);proxy(f,f.get_node(t),4096 if t=="Near"else 8192)
 proxy(s,s.get_node("Core"),16384)
 for k in ["ActualSlab","JointFill"]:proxy(f,f.get_node(k),32768)
 await physics_frame;await physics_frame
 var r={};var failed=[]
 for t in ["Near","Far"]:
  var sl=(1024 if t=="Near"else 2048)|16384;var fl=(4096 if t=="Near"else 8192)|32768;var a=[];var b=[]
  for x in [.1,.25,.45,.65,.85,1.05,1.25,1.4]:
   var q=ray(Vector3(x,3.03,-5.999),Vector3(x,2.8,-5.999),sl);var p=ray(Vector3(x,2.95,-6.08),Vector3(x,2.95,-5.92),sl)
   if q.is_empty()or p.is_empty():failed.append([t,"stair",x]);continue
   a.append([x,q.position.y,p.position.z])
  for x in [-.1,.1,.3,.5,.7,.9,1.1,1.3,1.5,1.6]:
   var q=ray(Vector3(x,3.03,-8.001),Vector3(x,2.8,-8.001),fl);var p=ray(Vector3(x,2.95,-7.92),Vector3(x,2.95,-8.08),fl)
   if q.is_empty()or p.is_empty():failed.append([t,"old floor",x]);continue
   b.append([x,q.position.y,p.position.z])
  r[t]={"actual_stair_upper_edge":a,"actual_original_upper_floor_edge":b}
 var f0=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f0.store_string(JSON.stringify({"old_stair_sha":FileAccess.get_sha256(sp),"old_floor_sha":FileAccess.get_sha256(fp),"actual":r,"failed":failed},"  ")+"\n");f0.close();print("ACTUAL ORIGINAL LANDING PREFLIGHT ",failed);quit(0 if failed.is_empty()else 6)
