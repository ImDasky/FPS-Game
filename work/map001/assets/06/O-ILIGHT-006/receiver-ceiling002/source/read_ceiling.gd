extends SceneTree
func v3(v:Vector3)->Array:return [v.x,v.y,v.z]
func _initialize()->void:call_deferred("run")
func run()->void:
 var path:=OS.get_environment("ACTUAL_CEILING");var aliases:=DirAccess.get_files_at(path)
 var near:=[];var far:=[];var ntri:=[0,0]
 for fn in aliases:
  if not fn.ends_with(".obj"):continue
  var m:=load(path+"/"+fn) as ArrayMesh
  if m==null:printerr(fn);quit(2);return
  var idx:=int("_LOD1" in fn);var parts:=[]
  for k in m.get_surface_count():
   var a:=m.surface_get_arrays(k);var v:=[];var n:=[];var uv:=[]
   for x:Vector3 in a[Mesh.ARRAY_VERTEX]:v.append(v3(x))
   for x:Vector3 in a[Mesh.ARRAY_NORMAL]:n.append(v3(x))
   for x:Vector2 in a[Mesh.ARRAY_TEX_UV]:uv.append([x.x,x.y])
   parts.append({"v":v,"n":n,"uv":uv,"ix":Array(a[Mesh.ARRAY_INDEX])});ntri[idx]+=a[Mesh.ARRAY_INDEX].size()/3
  var dest=near if idx==0 else far;dest.append({"asset_source":fn,"surfaces":parts})
 var f=FileAccess.open(OS.get_environment("ACTUAL_CEILING_JSON"),FileAccess.WRITE);f.store_string(JSON.stringify({"near":near,"far":far,"total_triangles":ntri,"engine":Engine.get_version_info().string},"",false,true));f.close()
 quit(0 if ntri==[9336,2648] and near.size()==5 and far.size()==5 else 2)
