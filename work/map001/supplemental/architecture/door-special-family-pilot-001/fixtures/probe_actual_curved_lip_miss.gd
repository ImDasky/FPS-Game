extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func triangles(m:MeshInstance3D):
 var a=m.mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var res=[]
 for i in range(0,ix.size(),3):
  var p=vv[ix[i]];var q=vv[ix[i+1]];var r=vv[ix[i+2]]
  if maxf(p.x,maxf(q.x,r.x))<1.16 or minf(p.x,minf(q.x,r.x))>1.30:continue
  if maxf(p.y,maxf(q.y,r.y))<2.095 or minf(p.y,minf(q.y,r.y))>2.105:continue
  if maxf(p.z,maxf(q.z,r.z))<.0508 or minf(p.z,minf(q.z,r.z))>.0512:continue
  res.append([[p.x,p.y,p.z],[q.x,q.y,q.z],[r.x,r.y,r.z]])
 return res
func go():
 var s=load("res://PF_SpecialDoorFamilyActualFrameFixture.tscn").instantiate();root.add_child(s);var q=s.get_node("Test1");var f=q.get_node("ExistingFrame");var d=q.get_node("Draft");var data={}
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048;var b=4096 if t=="Near"else 8192;proxy(f,f.get_node(t+"/Frame"),l);proxy(d,d.get_node(t+"Body1"),b)
 await physics_frame;await physics_frame
 for t in ["Near","Far"]:
  var l=1024 if t=="Near"else 2048;var b=4096 if t=="Near"else 8192;var rays=[]
  for y in [2.098,2.099,2.0998,2.1,2.1002,2.101,2.102]:
   var z=.051;var O=ray(Vector3(1.224,y,z),Vector3(1.3,y,z),l);var D=ray(Vector3(1.3,y,z),Vector3(1.16,y,z),b)
   rays.append([y,z,O.position.x if not O.is_empty()else null,D.position.x if not D.is_empty()else null])
  data[t]={"actual_original_frame_triangles_local":triangles(f.get_node(t+"/Frame")),"actual_leaf_triangles_local":triangles(d.get_node(t+"Body1")),"actual_native_ray_observations":rays}
 var f0=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f0.store_string(JSON.stringify(data,"  ")+"\n");f0.close();print(data.Near.actual_native_ray_observations);quit()
