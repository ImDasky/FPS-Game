extends SceneTree
# Direct actual imported mesh-array geometry test independent of thin triangle PhysicsServer proxies.
var checks={}
var fails=[]
func ck(n:String,v:bool):
 checks[n]=v
 if not v:fails.append(n)
func _initialize():run.call_deferred()
func cross(a:Vector2,b:Vector2)->float:return a.x*b.y-a.y*b.x
func face_count(m:MeshInstance3D,n:Node3D,side:int,y:float,d:float):
 var ar=m.mesh.surface_get_arrays(0)
 var v=ar[Mesh.ARRAY_VERTEX];var indices=ar[Mesh.ARRAY_INDEX];var vv=[]
 for p in v:vv.append(n.to_local(m.to_global(p)))
 var count=0;var plane_count=0;var signed=[]
 for k in range(0,indices.size(),3):
  var a=vv[indices[k]];var b=vv[indices[k+1]];var c=vv[indices[k+2]]
  var p0=a.x if side==0 else a.z-.5
  var p1=b.x if side==0 else b.z-.5
  var p2=c.x if side==0 else c.z-.5
  if maxf(absf(p0),maxf(absf(p1),absf(p2)))>.000002:continue
  plane_count+=1
  var A=Vector2(a.y,a.z if side==0 else .5-a.x);var B=Vector2(b.y,b.z if side==0 else .5-b.x);var C=Vector2(c.y,c.z if side==0 else .5-c.x)
  var e=B-A;var f=C-A;var w=Vector2(y,d)-A;var q=cross(e,f)
  if absf(q)<.0000000001:continue
  var s=cross(w,f)/q;var t=cross(e,w)/q
  if s>=-.00002 and t>=-.00002 and s+t<=1.00002:
   count+=1;signed.append(p0*(1.-s-t)+p1*s+p2*t)
 return {"point_cover_triangles":count,"plane_triangles":plane_count,"actual_plane_offsets":signed}
func run():
 var r=load("res://PF_BrackenwellOriginalBriarwellReceiver_006.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var n=r.get_node("Brackenwell");var i=r.get_node("Incoming");var o=r.get_node("Outgoing");var exact=[];var data=[]
 for j in [0,1]:
  var old=i if j==0 else o
  for role in ["Core","Plaster","Wood"]:
   var positions=[[.40,.06],[1.81,.06],[2.62,.09]] if role=="Core"else [[.45,.004],[1.42,.004],[2.25,.004],[1.42,.125],[1.81,.125],[2.62,.125]] if role=="Plaster" else [[.04,.139],[.12,.135],[.51,.135],[.93,.136],[.995,.157],[1.005,.161]]
   for p in positions:
    var y=p[0];var d=p[1]
    for lt in ["Near","Far"]:
     for rt in ["Near","Far"]:
      var m=n.get_node("Core"if role=="Core"else rt+"/"+role);var w=old.get_node("Visual/Core"if role=="Core"else "Visual/"+role+lt)
      var a=face_count(m,n,j,y,d);var b=face_count(w,n,j,y,d)
      var good=a.point_cover_triangles>0 and b.point_cover_triangles>0
      var er=1.
      if good:
       er=absf(a.actual_plane_offsets[0]-b.actual_plane_offsets[0])*1000.
       exact.append(er)
      ck("direct actual imported socket cap coverage %d %s %.3f %.3f %s %s"%[j,role,y,d,lt,rt],good and er<.003)
      data.append([j,role,y,d,lt,rt,a,b,er])
 var q={"scope":"Actual loaded native indexed triangles, original and new exact cap socket barycentric plane coverage. Independent geometric witness only; no replacement of original thin PhysicsServer probe failures, no GPU proof.","engine":Engine.get_version_info().string,"checks":checks,"failed":fails,"actual_point_plane_error_mm_minmax":[exact.min(),exact.max()],"actual_source_cap_samples":data}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(q,"  ")+"\n");f.close();print("BRACKENWELL_ARRAY_SOCKET ",checks.size()-fails.size(),"/",checks.size()," ",fails," ",q.actual_point_plane_error_mm_minmax);quit(0 if fails.is_empty()else 6)
