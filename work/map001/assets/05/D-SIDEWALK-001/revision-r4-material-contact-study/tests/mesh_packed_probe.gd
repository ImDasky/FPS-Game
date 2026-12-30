extends SceneTree
func _initialize():
 var scene=load("res://D-SIDEWALK-001-Near.glb").instantiate()
 var m=scene.find_children("*","MeshInstance3D",true,false)[0].mesh
 for p in m.get_property_list():
  if "surface" in str(p.name):print(p.name," ",p.type)
 var s=m.get("_surfaces")
 print("_surfaces type ",typeof(s))
 if s is Array:
  for q in s:
   print(q.keys());for_each(q)
 var d=RenderingServer.mesh_get_surface(m.get_rid(),0);print("RS keys ",d.keys());for_each(d)
 var fmt=d.format;var n=d.vertex_count;var new=fmt|Mesh.ARRAY_FORMAT_COLOR
 print("fmt ",fmt," new ",new," n ",n," attr stride ",RenderingServer.mesh_surface_get_format_attribute_stride(fmt,n)," new stride ",RenderingServer.mesh_surface_get_format_attribute_stride(new,n)," original uv offset ",RenderingServer.mesh_surface_get_format_offset(fmt,n,Mesh.ARRAY_TEX_UV)," new uv offset ",RenderingServer.mesh_surface_get_format_offset(new,n,Mesh.ARRAY_TEX_UV)," new color offset ",RenderingServer.mesh_surface_get_format_offset(new,n,Mesh.ARRAY_COLOR))
 scene.free();quit()
func for_each(q:Dictionary):
 for k in q:
  if q[k] is PackedByteArray:print(k," bytes ",q[k].size())
  elif q[k] is int:print(k," ",q[k])
