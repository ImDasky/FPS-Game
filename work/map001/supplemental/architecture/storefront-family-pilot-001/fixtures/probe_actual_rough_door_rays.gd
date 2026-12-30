extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func triangles(m:MeshInstance3D):
 var a=m.mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var t=[]
 for i in range(0,ix.size(),3):
  var p=vv[ix[i]];var q=vv[ix[i+1]];var r=vv[ix[i+2]]
  if minf(p.z,minf(q.z,r.z))>.171 or maxf(p.z,maxf(q.z,r.z))<.169:continue
  if maxf(p.x,maxf(q.x,r.x))<1.25 or minf(p.x,minf(q.x,r.x))>2.75:continue
  t.append([[p.x,p.y,p.z],[q.x,q.y,q.z],[r.x,r.y,r.z]])
 return t
func go():
 var s=load("res://PF_StorefrontFamilyActualReceiver.tscn").instantiate();root.add_child(s);var d=s.get_node("Test1/Draft");proxy(d,d.get_node("Near"),4096);proxy(d,d.get_node("Far"),8192);proxy(d,d.get_node("Rear"),2097152)
 await physics_frame;await physics_frame
 var data={}
 for t in ["Near","Far"]:
  var l=(4096 if t=="Near"else 8192)|2097152;var rows=[]
  for y in [.2,.7,1.2,1.8,2.1]:
   for z in [.169,.170,.171]:
    for delta in [.10,.04,.15]:
     var a=ray(Vector3(2,y,z),Vector3(1.376-delta,y,z),l);var b=ray(Vector3(2,y,z),Vector3(2.624+delta,y,z),l)
     rows.append([y,z,delta,a.position.x if not a.is_empty()else null,b.position.x if not b.is_empty()else null])
  data[t]={"actual_native_ray_observations":rows,"actual_native_source_triangles_local":triangles(d.get_node(t))}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close()
 print(data.Near.actual_native_ray_observations);quit()
