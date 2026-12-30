extends SceneTree
func _initialize():go.call_deferred()
func va(a:Vector3):return [a.x,a.y,a.z]
func go():
 var s=load("res://PF_FloorCompletionActualReceiverR11.tscn").instantiate();root.add_child(s);var d=s.get_node("Test2/Draft");var m=d.get_node("Treads");var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var ix=ar[Mesh.ARRAY_INDEX];var fs=m.mesh.get_faces();var all=[]
 for x in [.085,.195,.585,.695,1.085,1.195,1.585,1.695]:
  for z in [.085,.195,.585,.695,1.085,1.195,1.585,1.695]:
   var ri=[];var rf=[]
   for j in range(0,ix.size(),3):
    var q=vv[ix[j]];var r=vv[ix[j+1]];var t=vv[ix[j+2]]
    if x>=minf(q.x,minf(r.x,t.x))-.000002 and x<=maxf(q.x,maxf(r.x,t.x))+.000002 and z>=minf(q.z,minf(r.z,t.z))-.000002 and z<=maxf(q.z,maxf(r.z,t.z))+.000002:ri.append([va(q),va(r),va(t)])
   for j in range(0,fs.size(),3):
    var q=fs[j];var r=fs[j+1];var t=fs[j+2]
    if x>=minf(q.x,minf(r.x,t.x))-.000002 and x<=maxf(q.x,maxf(r.x,t.x))+.000002 and z>=minf(q.z,minf(r.z,t.z))-.000002 and z<=maxf(q.z,maxf(r.z,t.z))+.000002:rf.append([va(q),va(r),va(t)])
   all.append({"x":x,"z":z,"actual_indexed_native_triangles_at_point_aabb":ri,"actual_native_mesh_get_faces_triangles_at_point_aabb":rf})
 var dm=s.get_node("Test1/Draft/DistantTile");var da=dm.mesh.surface_get_arrays(0);var dv=da[Mesh.ARRAY_VERTEX];var uv=da[Mesh.ARRAY_TEX_UV];var di=da[Mesh.ARRAY_INDEX];var top=[]
 for j in range(0,di.size(),3):
  var tri=[di[j],di[j+1],di[j+2]]
  if minf(dv[tri[0]].y,minf(dv[tri[1]].y,dv[tri[2]].y))>-.006:
   for k in tri:top.append({"position":va(dv[k]),"uv":[uv[k].x,uv[k].y]})
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual_tread_source_total_triangles":ix.size()/3,"actual_tread_mesh_get_faces_total_triangles":fs.size()/3,"actual_selected_tread_triangle_queries":all,"actual_distant_tile_top_native_indexed_vertices_and_uv":top},"  ")+"\n");f.close();quit()
