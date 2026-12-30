extends SceneTree
func _initialize():go.call_deferred()
func go():
 var out={};var hashes={}
 for t in ["Near","Far"]:
  var edges={"left":[],"right":[],"back":[],"front":[]};var n=0;var tris=0
  for i in range(3):
   for j in range(3):
    var path="res://sourcekit/bramridge/SM_Bramridge_QuarryFloor_"+str(i)+"_"+str(j)+"_"+t+".obj";var m=load(path);var ar=m.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var ix=ar[Mesh.ARRAY_INDEX];n+=vv.size();tris+=ix.size()/3;hashes[path]=FileAccess.get_sha256(path)
    for q in vv:
     if absf(q.x)<.000002:edges.left.append([q.z,q.y])
     if absf(q.x-1.695)<.000002:edges.right.append([q.z,q.y])
     if absf(q.z)<.000002:edges.back.append([q.x,q.y])
     if absf(q.z-1.695)<.000002:edges.front.append([q.x,q.y])
  out[t]={"actual_native_vertices":n,"actual_native_triangles":tris,"edges":edges}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"native":out,"actual_source_hashes":hashes},"  ")+"\n");f.close();print("ACTUAL BRAMRIDGE NATIVE ",out.Near.actual_native_triangles," ",out.Far.actual_native_triangles);quit()
