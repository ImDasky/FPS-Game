extends SceneTree
func _initialize():go.call_deferred()
func va(v:Vector3):return [v.x,v.y,v.z]
func go():
 var s=load("res://PF_FloorCompletionActualReceiverR11.tscn").instantiate();root.add_child(s);var d=s.get_node("Test2/Draft");var m=d.get_node("Treads");var b=StaticBody3D.new();b.collision_layer=32768;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);d.add_child(b);b.global_transform=m.global_transform
 await physics_frame;await physics_frame
 var out=[];var rv=[];var fv=[]
 for dx in [0.,.0005,.001,-.001,.002,-.002,.003]:
  for dz in [0.,.0005,.001,-.001,.002,-.002,.003]:
   var q=PhysicsRayQueryParameters3D.create(Vector3(8.085+dx,.020,.085+dz),Vector3(8.085+dx,-.02,.085+dz),32768);q.hit_back_faces=true;var h=root.world_3d.direct_space_state.intersect_ray(q);out.append([dx,dz,null if h.is_empty()else h.position.y])
 var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var ix=ar[Mesh.ARRAY_INDEX]
 for i in range(0,ix.size(),3):
  var tri=[vv[ix[i]],vv[ix[i+1]],vv[ix[i+2]]]
  if absf(tri[0].x-.085)<.025 and absf(tri[0].z-.085)<.025:rv.append([va(tri[0]),va(tri[1]),va(tri[2])])
 var fs=m.mesh.get_faces()
 for i in range(0,fs.size(),3):
  var tri=[fs[i],fs[i+1],fs[i+2]]
  if absf(tri[0].x-.085)<.025 and absf(tri[0].z-.085)<.025:fv.append([va(tri[0]),va(tri[1]),va(tri[2])])
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual_offset_queries":out,"actual_indexed_native_first_tread_triangles":rv,"actual_native_mesh_faces_first_tread_triangles":fv},"  ")+"\n");f.close();quit()
