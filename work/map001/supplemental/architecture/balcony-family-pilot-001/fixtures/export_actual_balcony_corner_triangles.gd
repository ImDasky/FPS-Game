extends SceneTree
func _initialize():go.call_deferred()
func va(v:Vector3):return [v.x,v.y,v.z]
func go():
 var args=OS.get_cmdline_user_args();var g=JSON.parse_string(FileAccess.get_file_as_string(args[0]));var out={}
 for id in g:
  var r=g[id];var base="res://assets/map001/architecture/"+id+"/"+(r.runtime_name if r.has("runtime_name")else r.recipe.name)+"/"
  var entries={}
  if r.roles.has("Rail"):entries["Rail"]=r.roles.Rail.file
  if r.has("terminal"):entries["Stone"]=r.roles.Stone.file;entries["TerminalCap"]=r.terminal.roles.TerminalCap.file
  for k in entries:
   var m=load(base+entries[k]);var ar=m.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var ix=ar[Mesh.ARRAY_INDEX];var rows=[]
   for j in range(0,ix.size(),3):
    var p=vv[ix[j]];var q=vv[ix[j+1]];var t=vv[ix[j+2]]
    if absf(p.y-q.y)<.000001 and absf(p.y-t.y)<.000001 and (absf(p.y-.99)<.000001 or absf(p.y-.97)<.000001):rows.append([va(p),va(q),va(t)])
   out[id+" "+k]=rows
 var f=FileAccess.open(args[1],FileAccess.WRITE);f.store_string(JSON.stringify(out)+"\n");f.close();quit()
