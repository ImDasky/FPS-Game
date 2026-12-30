extends SceneTree
func _initialize():go.call_deferred()
func va(a:Vector3):return [a.x,a.y,a.z]
func gather(rootnode:Node3D,names:Array,x:float,y:float):
 var out={}
 for k in names:
  var m=rootnode.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var ix=ar[Mesh.ARRAY_INDEX];var rows=[]
  for j in range(0,ix.size(),3):
   var p=m.transform*vv[ix[j]];var q=m.transform*vv[ix[j+1]];var r=m.transform*vv[ix[j+2]]
   if x>=minf(p.x,minf(q.x,r.x))-.000002 and x<=maxf(p.x,maxf(q.x,r.x))+.000002 and y>=minf(p.y,minf(q.y,r.y))-.000002 and y<=maxf(p.y,maxf(q.y,r.y))+.000002:rows.append([va(p),va(q),va(r)])
  out[k]=rows
 return out
func go():
 var args=OS.get_cmdline_user_args();var s=load(args[0]).instantiate();root.add_child(s);var records={}
 var f=s.get_node("Test1/NewFrame");var glass=[]
 for pr in [[.023,2.13],[1.225,2.13],[.624,2.057],[.624,2.201]]:
  glass.append({"sample":pr,"actual_indexed_native_triangles":gather(f,["Glass","Gaskets"],pr[0],pr[1])})
 records["Transom"]=glass
 for i in [2,3]:
  var d=s.get_node("Test"+str(i)+"/Leaf");var center=1.110 if i==2 else 1.158;var ys=[.973,1.077]if i==2 else[.835,1.065];var samples=[]
  center+=d.get_node("NearPull").position.x
  for y in ys:
   for dx in [-.008,0.,.004,.008]:
    var p=[center+dx,y];var names=["Core","Boards","NearPull","FarPull"]if i==2 else ["Body","NearPull","FarPull"];samples.append({"sample":p,"actual_indexed_native_triangles":gather(d,names,p[0],p[1])})
  records["A-DOOR-00"+str(i+5)]=samples
  if i==3:
   var gg=[]
   for pr in [[.160,1.0],[1.088,1.0],[.624,.280],[.624,1.830]]:
    gg.append({"sample":pr,"actual_indexed_native_triangles":gather(d,["Glass","Gaskets"],pr[0],pr[1])})
   records["LeafGlass"]=gg
 var file=FileAccess.open(args[1],FileAccess.WRITE);file.store_string(JSON.stringify(records)+"\n");file.close();quit()
