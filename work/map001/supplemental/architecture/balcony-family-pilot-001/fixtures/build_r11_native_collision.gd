extends SceneTree
func _initialize():go.call_deferred()
func go():
 var d=JSON.parse_string(FileAccess.get_file_as_string("res://balcony-family-expected-r11.json"));var r={}
 for id in d:
  var g=d[id];var path="res://assets/map001/architecture/"+id+"/"+g.runtime_name+"/";var list=[g]
  if g.has("terminal"):list.append(g.terminal)
  for rec in list:
   for k in rec.collision_outputs:
    var m=load(path+rec.roles[k].file);var sh=m.create_trimesh_shape();sh.backface_collision=true;assert(ResourceSaver.save(sh,path+rec.collision_outputs[k])==OK)
    sh=ResourceLoader.load(path+rec.collision_outputs[k],"",ResourceLoader.CACHE_MODE_IGNORE);assert(sh.get_faces()==m.get_faces());r[id+" "+k]={"triangles":sh.get_faces().size()/3,"sha":FileAccess.get_sha256(path+rec.collision_outputs[k])}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n");f.close();print("NATIVE_SHAPES ",r.size());quit()
