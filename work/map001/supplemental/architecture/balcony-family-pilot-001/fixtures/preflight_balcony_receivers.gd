extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();c.shape=m.mesh.create_trimesh_shape();c.shape.backface_collision=true;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,l))
func go():
 var fpath="res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn"
 var d=load("res://assets/map001/architecture/A-STOREFRONT-001/BramleyCenteredPictureShop/PF_URB_BramleyCenteredPictureShop_001.tscn").instantiate();root.add_child(d)
 for x in [0.,2.]:
  var f=load(fpath).instantiate();root.add_child(f);f.position=Vector3(x,0,-1.75)
  for t in ["Near","Far"]:proxy(f,f.get_node(t),1024 if t=="Near"else 2048)
  proxy(f,f.get_node("ActualSlab"),16384);proxy(f,f.get_node("JointFill"),16384)
 var st=load("res://assets/map001/architecture/A-STAIR_LANDING-002/HarthfordWideExteriorStoop/PF_URB_HarthfordWideExteriorStoop_002.tscn").instantiate();root.add_child(st);st.position=Vector3(5.25,-.5,2.25);st.rotation_degrees.y=90
 for t in ["Near","Far"]:proxy(st,st.get_node(t),4096 if t=="Near"else 8192)
 proxy(st,st.get_node("Core"),32768)
 await physics_frame;await physics_frame
 var out={};var fails=[]
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048;var stair=4096 if t=="Near"else 8192;var seats=[];var ends=[];var stairseats=[]
  for x in [.15,.35,.75,1.05,1.35,1.45,1.65,1.85,2.15,2.35,2.55,2.65,2.95,3.25,3.65,3.85]:
   var a=ray(Vector3(x,.04,.249),Vector3(x,-.10,.249),l|16384);var q=ray(Vector3(x,-.05,.32),Vector3(x,-.05,.18),l|16384)
   if a.is_empty()or q.is_empty():fails.append([t,x]);continue
   seats.append([x,a.position.y]);ends.append([x,q.position.z])
  for z in [.35,.55,.75,.95,1.15,1.35,1.55,1.75,1.95,2.15]:
   var a=ray(Vector3(3.251,.03,z),Vector3(3.251,-.08,z),stair|32768);var b=ray(Vector3(3.15,-.04,z),Vector3(3.38,-.04,z),stair|32768)
   if a.is_empty()or b.is_empty():fails.append([t,"stair",z]);continue
   stairseats.append([z,a.position.y,b.position.x])
  out[t]={"actual_floor_top":seats,"actual_floor_end":ends,"actual_rotated_stair_top_and_end":stairseats}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"samples":out,"original_floor_sha":FileAccess.get_sha256(fpath),"original_stair_sha":FileAccess.get_sha256(st.scene_file_path),"original_storefront_sha":FileAccess.get_sha256(d.scene_file_path),"failed":fails},"  ")+"\n");f.close();print("BALCONY_PREFLIGHT ",fails);quit(0 if fails.is_empty()else 6)
