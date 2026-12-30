extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,l))
func go():
 var c=load("res://assets/map001/architecture/A-CEILING-004/Cairnwell/PF_URB_CairnwellExposedBeamSoffit_004.tscn").instantiate();root.add_child(c);c.position.y=3.
 for t in ["Near","Far"]:proxy(c,c.get_node(t+"/Slab"),1024 if t=="Near"else 2048)
 var a=[]
 for z in [.20,3.80]:
  var p=load("res://assets/map001/architecture/A-COLUMN_BEAM-001/RavenfordChamferedPier/PF_URB_RavenfordChamferedPier_001.tscn").instantiate();root.add_child(p);p.position=Vector3(.65,0,z);a.append(p)
  for t in ["Near","Far"]:proxy(p,p.get_node(t),4096 if t=="Near"else 8192)
 await physics_frame;await physics_frame
 var rr={};var failed=[]
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048;var p=4096 if t=="Near"else 8192
  var soff=[];var tops=[]
  for z in [.12,.20,.40,.8,1.2,1.6,2.,2.4,2.8,3.2,3.6,3.80,3.88]:
   for dx in [-.12,-.08,-.04,0.,.04,.08,.12]:
    var q=ray(Vector3(.65+dx,2.8,z),Vector3(.65+dx,3.12,z),l)
    if q.is_empty():failed.append([t,"soffit",z,dx]);continue
    soff.append([dx,z,q.position.y])
  for z in [.20,3.80]:
   for dx in [-.09,0.,.09]:
    for dz in [-.08,0.,.08]:
     var q=ray(Vector3(.65+dx,2.9,z+dz),Vector3(.65+dx,2.7,z+dz),p)
     if q.is_empty():failed.append([t,"pier",z,dx,dz]);continue
     tops.append([dx,z+dz,q.position.y])
  rr[t]={"soffit":soff,"tops":tops}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"original_ceiling_sha256":FileAccess.get_sha256(c.scene_file_path),"original_pier_sha256":FileAccess.get_sha256(a[0].scene_file_path),"samples":rr,"failed":failed},"  ")+"\n");f.close();print("ORIGINAL SPAN ",failed);quit(0 if failed.is_empty()else 6)
