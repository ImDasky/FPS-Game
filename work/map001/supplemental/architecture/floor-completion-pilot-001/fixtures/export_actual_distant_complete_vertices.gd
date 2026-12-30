extends SceneTree
func _initialize():go.call_deferred()
func go():
 var s=load("res://PF_FloorCompletionActualReceiverR11.tscn").instantiate();root.add_child(s);var d=s.get_node("Test1/Draft");var out={}
 for k in ["DistantTile","DistantCollar"]:
  var a=d.get_node(k).mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX];var r=[]
  # Actual complete decoded vertices, not the original tight perimeter sample filter.
  for j in vv.size():r.append({"pos":[vv[j].x,vv[j].y,vv[j].z],"uv":[uv[j].x,uv[j].y]})
  out[k]={"all_actual_native_vertices":r,"actual_triangles":ix.size()/3}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(out,"  ")+"\n");f.close();quit()
