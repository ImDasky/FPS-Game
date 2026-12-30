extends SceneTree
func _initialize():go.call_deferred()
func go():
 var data=JSON.parse_string(FileAccess.get_file_as_string("res://special-door-family-expected.json"));var result={}
 for id in data:
  var g=data[id];var folder="res://assets/map001/architecture/"+id+"/"+g.recipe.name+"/";var rows={}
  for k in g.collision_outputs:
   var m=load(folder+g.roles[k].file)as Mesh
   if m==null:push_error("Missing actual pane");quit(6);return
   var sh=m.create_trimesh_shape();sh.backface_collision=true;var p=folder+g.collision_outputs[k]
   if ResourceSaver.save(sh,p)!=OK:push_error("Cannot save actual shape");quit(6);return
   var rr=load(p)as ConcavePolygonShape3D
   rows[k]={"source_mesh":m.resource_path,"actual_triangles":rr.get_faces().size()/3,"backface":rr.backface_collision,"collision_resource":p}
  result[id]=rows
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print(result);quit()
