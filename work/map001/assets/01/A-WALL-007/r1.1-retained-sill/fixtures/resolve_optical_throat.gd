extends SceneTree
const P="res://assets/map001/architecture/A-WALL-007/"
func _initialize():go.call_deferred()
func ray(a:Vector3,b:Vector3):
 var q=PhysicsRayQueryParameters3D.create(a,b,4);return root.world_3d.direct_space_state.intersect_ray(q)
func native_under(faces:PackedVector3Array,x:float,z:float):
 var best=100.
 for k in range(0,faces.size(),3):
  var a=faces[k];var b=faces[k+1];var c=faces[k+2]
  var det:float=(float(b.z)-c.z)*(float(a.x)-c.x)+(float(c.x)-b.x)*(float(a.z)-c.z)
  if absf(det)<1e-16:continue
  var u:float=((float(b.z)-c.z)*(x-c.x)+(float(c.x)-b.x)*(z-c.z))/det
  var v:float=((float(c.z)-a.z)*(x-c.x)+(float(a.x)-c.x)*(z-c.z))/det
  var w=1.-u-v;if minf(minf(u,v),w)<-0.0000003:continue
  var y=u*a.y+v*b.y+w*c.y;best=minf(best,y)
 return best
func go():
 var wall=load(P+"PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate();root.add_child(wall);var results={};var facts={}
 for tier in ["Near","Far"]:
  var mesh=wall.get_node(tier+"/TwinWeatherSills").mesh;var faces=mesh.get_faces();var test=StaticBody3D.new();test.collision_layer=4;test.collision_mask=0;var c=CollisionShape3D.new();c.shape=mesh.create_trimesh_shape();test.add_child(c);root.add_child(test);await physics_frame;await physics_frame
  facts[tier]={"mesh_triangles":faces.size()/3,"debug_trimesh_triangles":c.shape.get_faces().size()/3,"is_backface_collision_enabled":c.shape.backface_collision,"test_shape_is_debug_only":true}
  var paired=0;var minn=100.
  for mid in [1.4,2.51]:
   for i in range(25):
    var x=mid-.3197+.64*i/24.;var lo=native_under(faces,x,.294);var hi=native_under(faces,x,.304);var dy=hi-lo;minn=minf(minn,dy)
    if minf(lo,hi)<1.0 and dy>.009 and dy<.0108:paired+=1
  results[tier+"_native_triangle_direct"]={"paired_10mm_throat":paired,"minimum_relief_m":minn}
  for span in [.08,.25,.50,1.0,2.0]:
   var lip=0;var groove=0;var pair=0;var mindy=100.
   for mid in [1.4,2.51]:
    for i in range(25):
     var x=mid-.3197+.64*i/24.;var start=.878-span*.50;var end=.878+span*.50;var l=ray(Vector3(x,start,.294),Vector3(x,end,.294));var g=ray(Vector3(x,start,.304),Vector3(x,end,.304))
     if not l.is_empty():lip+=1
     if not g.is_empty():groove+=1
     if not l.is_empty() and not g.is_empty():
      var dy=g.position.y-l.position.y
      mindy=minf(mindy,dy);if dy>.009 and dy<.0108:pair+=1
   results[tier+"_"+str(span)]={"lip_hit":lip,"groove_hit":groove,"pair_correct":pair,"minimum_relief_m":mindy}
  test.collision_layer=0;test.queue_free();await physics_frame
 var dst=OS.get_cmdline_user_args()[0];var f=FileAccess.open(dst,FileAccess.WRITE);f.store_string(JSON.stringify({"results":results,"facts":facts},"  ")+"\n");f.close();print("RIDGEMERE optical profile ",results);quit()
