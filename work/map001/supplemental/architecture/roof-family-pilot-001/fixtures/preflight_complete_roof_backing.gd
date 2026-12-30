extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var ceil=load("res://assets/map001/architecture/A-CEILING-004/Cairnwell/PF_URB_CairnwellExposedBeamSoffit_004.tscn").instantiate();root.add_child(ceil)
 for t in ["Near","Far"]:proxy(ceil,ceil.get_node(t+"/Slab"),1024 if t=="Near"else 2048)
 proxy(ceil,ceil.get_node("Common/Backing"),65536)
 var a=load("res://assets/map001/architecture/A-WINDOW_FRAME-004/Ashford/PF_URB_AshfordFixedHighTransom_004.tscn").instantiate();root.add_child(a);a.position.x=6.;proxy(a,a.get_node("Visual/OuterSeal"),4096);proxy(a,a.get_node("Visual/Outer"),8192)
 await physics_frame;await physics_frame
 var data={};var fails=[]
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048;var samples=[]
  for x in [.04,.08,.12,.25,.75,1.5,2.,2.5,3.25,3.75,3.88,3.92,3.96]:
   for z in [.04,.08,.12,.25,1.,2.,3.,3.75,3.88,3.92,3.96]:
    var p=ray(Vector3(x,.3,z),Vector3(x,-.2,z),l|65536)
    if p.is_empty():fails.append([t,x,z])
    else:samples.append([x,z,p.position.y])
  data[t]={"samples":samples,"actual_top_m_min_max":[samples.map(func(r):return r[2]).min(),samples.map(func(r):return r[2]).max()]}
 var seal=[]
 for y in [.08,.16,.25,.35,.42]:
  var a0=ray(Vector3(5.9,y,-.104),Vector3(6.15,y,-.104),4096);var b=ray(Vector3(8.1,y,-.104),Vector3(7.85,y,-.104),4096)
  if a0.is_empty()or b.is_empty():fails.append(["transom seal",y])
  else:seal.append([y,a0.position.x-6.,b.position.x-6.])
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"ceiling_supported_top":data,"actual_original_transom_seal":seal,"failed":fails},"  ")+"\n");f.close();print("Existing roof source preflight top ",data.Near.actual_top_m_min_max," ",data.Far.actual_top_m_min_max," fails ",fails);print("Original transom seal ",seal);quit(0 if fails.is_empty()else 6)
