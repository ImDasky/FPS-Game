extends SceneTree
func _initialize():go.call_deferred()
func go():
 var d=JSON.parse_string(FileAccess.get_file_as_string("res://window-family-expected.json"));var result={}
 for id in d:
  var g=d[id];var folder="res://assets/map001/architecture/"+id+"/"+g.recipe.name+"/";var m=load(folder+g.roles.Far.file)as Mesh
  if m==null:push_error("Missing actual imported Far source "+id);quit(6);return
  var sh=m.create_trimesh_shape();sh.backface_collision=true
  var p=folder+g.collision_output;var e=ResourceSaver.save(sh,p)
  if e!=OK:push_error("Save actual collision error "+str(e));quit(6);return
  var reload=load(p)as ConcavePolygonShape3D
  result[id]={"source_far_mesh":m.resource_path,"actual_faces":reload.get_faces().size()/3,"backface_collision":reload.backface_collision,"collision_path":p}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print(result);quit()
