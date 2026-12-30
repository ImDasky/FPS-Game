extends SceneTree
func _initialize():go.call_deferred()
func go():
 var d=JSON.parse_string(FileAccess.get_file_as_string("res://storefront-family-expected.json"));var g=d["A-STOREFRONT-001"];var folder="res://assets/map001/architecture/A-STOREFRONT-001/"+g.recipe.name+"/"
 var m=load(folder+g.roles.Far.file)as Mesh
 var sh=m.create_trimesh_shape();sh.backface_collision=true
 var p=folder+g.collision_outputs.Far
 if ResourceSaver.save(sh,p)!=OK:quit(6);return
 var c=load(p)as ConcavePolygonShape3D
 print("Exact affected imported uncomp-source Far collider ",c.get_faces().size()/3," ",c.get_faces()==m.get_faces());quit(0 if c.get_faces()==m.get_faces()else 6)
