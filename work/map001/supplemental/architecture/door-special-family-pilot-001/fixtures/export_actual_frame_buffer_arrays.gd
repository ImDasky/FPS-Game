extends SceneTree
func _initialize():go.call_deferred()
func go():
 var frame=load("res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn").instantiate()
 root.add_child(frame);await process_frame
 var result={}
 for tier in ["Near","Far"]:
  var mesh=frame.get_node(tier+"/Buffers").mesh
  var a=mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX]
  var hits=[]
  for y in [.315,1.10,1.895]:
   for delta in [Vector2(.0008,.0004),Vector2(.0021,.0017),Vector2(-.0012,.0013),Vector2(.0013,-.0023)]:
    var p=Vector3(1.2325+delta.x,y+delta.y,-.1);var q=Vector3(p.x,p.y,.16);var zs=[]
    for i in range(0,ix.size(),3):
     var h=Geometry3D.segment_intersects_triangle(p,q,vv[ix[i]],vv[ix[i+1]],vv[ix[i+2]])
     if h!=null:zs.append(h.z)
    hits.append([y,delta.x,delta.y,zs])
  result[tier]={"triangles":ix.size()/3,"aabb":[str(mesh.get_aabb().position),str(mesh.get_aabb().size)],"hits":hits,"vertices":Array(vv).map(func(v):return [v.x,v.y,v.z]),"indices":Array(ix)}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close();print(result);quit()
