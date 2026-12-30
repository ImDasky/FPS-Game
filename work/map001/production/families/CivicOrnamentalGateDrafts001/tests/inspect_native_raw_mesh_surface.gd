extends SceneTree
func run()->void:
 var p=load("res://civic-ornamental-gate-drafts/PF_URB_FarnleyDoubleArchScreen.tscn").instantiate();root.add_child(p)
 var m=p.get_node("Near").mesh
 var s=RenderingServer.mesh_get_surface(m.get_rid(),0)
 var F=int(s.get("format",-1));var n=int(s.get("vertex_count",0))
 var meta={}
 for k in s:
  var v=s[k]
  meta[k]=v.size() if v is PackedByteArray else ("array_size="+str(v.size()) if v is Array else ("dictionary keys="+str(v.keys()) if v is Dictionary else str(v)))
 print("surface raw fields ",meta)
 print("vertex strides ",RenderingServer.mesh_surface_get_format_vertex_stride(F,n)," normal tangent ",RenderingServer.mesh_surface_get_format_normal_tangent_stride(F,n)," attrs ",RenderingServer.mesh_surface_get_format_attribute_stride(F,n)," skin ",RenderingServer.mesh_surface_get_format_skin_stride(F,n)," index ",RenderingServer.mesh_surface_get_format_index_stride(F,n))
 for i in [0,1,2,4,5,12]:
  print("offset ",i," ",RenderingServer.mesh_surface_get_format_offset(F,n,i))
 for d in m.get_method_list():
  if "surface" in d.name:print("ArrayMesh method ",d.name)
 for d in m.get_property_list():
  if "surface" in d.name:print("ArrayMesh property ",d.name," usage ",d.usage)
 quit()
func _initialize()->void:call_deferred("run")
