extends SceneTree
func _initialize():go.call_deferred()
func go():
 var d=JSON.parse_string(FileAccess.get_file_as_string("res://beam-family-expected-r11-both.json"));var r={}
 for id in d:
  var g=d[id];var path="res://assets/map001/architecture/"+id+"/"+(g.runtime_name if g.has("runtime_name")else g.recipe.name)+"/"
  if id!="A-COLUMN_BEAM-006":continue
  for k in g.collision_outputs:
   var m=load(path+g.roles[k].file);var sh=m.create_trimesh_shape();sh.backface_collision=true;assert(ResourceSaver.save(sh,path+g.collision_outputs[k])==OK)
   sh=ResourceLoader.load(path+g.collision_outputs[k],"",ResourceLoader.CACHE_MODE_IGNORE);assert(sh.get_faces()==m.get_faces());r[id+" "+k]={"triangles":sh.get_faces().size()/3,"sha":FileAccess.get_sha256(path+g.collision_outputs[k])}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n");f.close();print("NATIVE_SHAPES ",r.size());quit()
