extends SceneTree
func _initialize():go.call_deferred()
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func va(a:Vector3):return [a.x,a.y,a.z]
func go():
 var s=load("res://PF_FloorCompletionActualReceiverR11.tscn").instantiate();root.add_child(s);var d=s.get_node("Test1/Draft");var c=d.get_node("Collar");var ar=c.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var bad=[]
 for i in vv.size():
  var p=Vector3(tan[i*4],tan[i*4+1],tan[i*4+2])
  if absf(p.dot(nn[i]))>=.003:bad.append({"vertex":va(vv[i]),"uv":[uv[i].x,uv[i].y],"normal":va(nn[i]),"tangent":va(p),"dot":p.dot(nn[i])})
 var L={}
 for k in ["Tile00Near","Tile00Far"]:
  var m=d.get_node(k);L[k]={"begin":m.visibility_range_begin,"end":m.visibility_range_end}
 var d2=s.get_node("Test2/Draft");var p=d2.get_node("Plates");var tr=d2.get_node("Treads");proxy(d2,p,16384);proxy(d2,tr,32768);await physics_frame;await physics_frame
 var rr=[]
 for xx in [.085,.195,.585,.695]:
  for zz in [.085,.195,.585,.695]:
   var h=ray(Vector3(8+xx,.03,zz),Vector3(8+xx,-.01,zz),32768);var b=ray(Vector3(8+xx,.03,zz),Vector3(8+xx,-.01,zz),16384);rr.append({"x":xx,"z":zz,"tread":null if h.is_empty()else h.position.y,"plate":null if b.is_empty()else b.position.y})
 var tfaces=tr.mesh.get_faces();var f0=tr.mesh.surface_get_arrays(0);var tb=[]
 for q in f0[Mesh.ARRAY_VERTEX]:
  if absf(q.x-.085)<.022 and absf(q.z-.085)<.022:tb.append(va(q))
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual_bad_tangent_vertices":bad,"actual_tangent_count":vv.size(),"actual_lod_readback":L,"actual_tread_rays":rr,"actual_first_tread_vertices":tb,"native_tread_face_count":tfaces.size()/3},"  ")+"\n");f.close();quit()
