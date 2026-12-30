extends SceneTree
func _initialize():go.call_deferred()
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://doorframe-family-expected.json"));var data={}
 for id in exp:
  var g=exp[id];var path="res://assets/map001/architecture/"+id+"/"+g.recipe.name+"/"
  for k in g.roles:
   if k not in ["Near","Far","Backing"]:continue
   var m=load(path+g.roles[k].file);var a=m.surface_get_arrays(0);var vs=a[Mesh.ARRAY_VERTEX];var xs=[]
   for p in vs:
    if absf(p.x)<.0006 or absf(p.x-1.248)<.0006:xs.append([p.x,p.y,p.z])
   data[id+" "+k]={"actual_mesh_x_near_bound":xs}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close();quit()
