extends SceneTree
func _initialize():go.call_deferred()
func go():
 var d=JSON.parse_string(FileAccess.get_file_as_string("res://stair-family-expected.json"));var data={}
 for id in d:
  var g=d[id]
  if g.rail_collision_output==null:continue
  var path="res://assets/map001/architecture/"+id+"/"+g.recipe.name+"/";var m=load(path+g.roles.Rail.file)as Mesh
  var sh=m.create_trimesh_shape();sh.backface_collision=true;var dest=path+g.rail_collision_output
  if ResourceSaver.save(sh,dest)!=OK:quit(6);return
  var r=load(dest)as ConcavePolygonShape3D;data[id]={"source":m.resource_path,"collision":dest,"triangles":r.get_faces().size()/3,"backface":r.backface_collision}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close();print(data);quit()
