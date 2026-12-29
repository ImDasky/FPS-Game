extends SceneTree
func _initialize()->void:start.call_deferred()
func start()->void:
 var sc:PackedScene=load("res://art/D-SIDEWALK-005.tscn"); var host=sc.instantiate();root.add_child(host);await physics_frame
 var mesh:ArrayMesh=host.get_node("Near").mesh;var rows=[]
 for i in mesh.get_surface_count():
  var arr=mesh.surface_get_arrays(i); var ps=[];var ns=[];var uvs=[];var ix=[]
  for v in arr[Mesh.ARRAY_VERTEX]:ps.append([v.x,v.y,v.z])
  for v in arr[Mesh.ARRAY_NORMAL]:ns.append([v.x,v.y,v.z])
  for v in arr[Mesh.ARRAY_TEX_UV]:uvs.append([v.x,v.y])
  for j in arr[Mesh.ARRAY_INDEX]:ix.append(j)
  rows.append({"p":ps,"n":ns,"uv":uvs,"i":ix})
 var file=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);file.store_string(JSON.stringify(rows));file.close()
 print("EXPORTED ",mesh.get_surface_count()," original structural/soil surfaces")
 quit(0 if rows.size()==4 else 2)
