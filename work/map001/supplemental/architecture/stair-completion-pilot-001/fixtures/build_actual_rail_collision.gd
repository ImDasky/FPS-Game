extends SceneTree
func _initialize():go.call_deferred()
func go():
 var data=JSON.parse_string(FileAccess.get_file_as_string("res://stair-completion-expected.json"));var r={}
 for id in data:
  var g=data[id];var p="res://assets/map001/architecture/"+id+"/"+g.recipe.name+"/";var mesh=load(p+g.roles.Rail.file);var sh=mesh.create_trimesh_shape();sh.backface_collision=true;assert(ResourceSaver.save(sh,p+g.rail_collision)==OK);sh=ResourceLoader.load(p+g.rail_collision,"",ResourceLoader.CACHE_MODE_IGNORE);assert(sh.get_faces()==mesh.get_faces());r[id]={"actual_collision_sha":FileAccess.get_sha256(p+g.rail_collision),"triangles":sh.get_faces().size()/3}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n");f.close();print("ACTUAL_RAIL_COLLIDERS ",r.size());quit()
