extends SceneTree
func _initialize():run.call_deferred()
# Native actual open mesh vertices exactly on geometric endpoint. Only outward/inward front-surface attributes, not end-cap UV charts.
func edge(m:MeshInstance3D,n:Node3D,j:int,front:bool):
 var a=m.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var indices=a[Mesh.ARRAY_INDEX];var uv=a[Mesh.ARRAY_TEX_UV];var d={};var points=[];var planes=[];var depths=[]
 for k in v.size():
  var p=n.to_local(m.to_global(v[k]));points.append(p);planes.append(p.x if j==0 else p.z-.5);depths.append(p.z if j==0 else .5-p.x)
 var depth=.15 if front else 0.
 for k in range(0,indices.size(),3):
  var ids=[indices[k],indices[k+1],indices[k+2]];var endpoints=[];var nonplane=[]
  for ix in ids:
   if absf(planes[ix])<.000002 and absf(depths[ix]-depth)<.000025:endpoints.append(ix)
   elif absf(planes[ix])>.00002:nonplane.append(ix)
  if endpoints.size()!=2 or nonplane.size()!=1 or absf(depths[nonplane[0]]-depth)>.0025:continue
  for ix in endpoints:
   var pp=points[ix];d[str(round(pp.y*1000000.)/1000000.)]=[pp.y,uv[ix].x,uv[ix].y]
 var rows=d.values();rows.sort_custom(func(a,b):return a[0]<b[0]);return rows
func interp(r:Array,y:float):
 for i in range(r.size()-1):
  if y>=r[i][0]and y<=r[i+1][0]:
   var q=(y-r[i][0])/(r[i+1][0]-r[i][0]);return Vector2(lerpf(r[i][1],r[i+1][1],q),lerpf(r[i][2],r[i+1][2],q))
 return Vector2(INF,INF)
func run():
 var r=load("res://PF_BrackenwellOriginalBriarwellReceiver_006.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var n=r.get_node("Brackenwell");var tests={};var fails=[];var errs=[];var counts=[]
 for j in range(2):
  var old=r.get_node("Incoming"if j==0 else"Outgoing")
  for tf in [false,true]:
   for lt in ["Near","Far"]:
    for rt in ["Near","Far"]:
     var a=edge(n.get_node(rt+"/Plaster"),n,j,tf);var b=edge(old.get_node("Visual/Plaster"+lt),n,j,tf);counts.append([j,tf,lt,rt,a.size(),b.size()])
     for y in [1.21,1.53,1.88,2.21,2.61,2.84]:
      var valid=a.size()>1 and b.size()>1;var x=Vector2(INF,INF);var w=x
      if valid:x=interp(a,y);w=interp(b,y)
      var ok=x.is_finite()and w.is_finite()
      var err=1.
      if ok:
       var delta=x-w;delta.x-=round(delta.x);delta.y-=round(delta.y);err=delta.length();errs.append(err)
      var key="actual native plaster front/rear UV endpoint %d %d %s %s %.2f"%[j,int(tf),lt,rt,y]
      tests[key]=ok and err<.0001
      if not tests[key]:fails.append(key)
 var q={"scope":"Actual imported plaster front and rear surface UV edge attributes at both true socket planes: interpolate actual native endpoint vertices, direct native surface triangles having two exact endpoint edge vertices and a third inboard, depth selector 25 micrometres covers actual Godot OBJ compression quantization, exclude endcaps, compare modulo original tile. No wood chart claim or game renderer equivalence.","checks":tests,"failed":fails,"max_uv_modulo_error":errs.max(),"actual_vertex_edges_per_comparison":counts}
 var file=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);file.store_string(JSON.stringify(q,"  ")+"\n");file.close();print("BRACKENWELL_PLASTER_UV ",tests.size()-fails.size(),"/",tests.size()," ",fails," ",q.max_uv_modulo_error);quit(0 if fails.is_empty()else 6)
