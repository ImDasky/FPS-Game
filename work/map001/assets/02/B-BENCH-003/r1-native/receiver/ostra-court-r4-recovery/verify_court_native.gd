extends SceneTree
# Independently intersect the true triangle data imported by Godot, not the receiver's simplified movement proxy.
var checks:Array[String]=[]
var fail:Array[String]=[]
var model:Dictionary={}
func req(ok:bool,msg:String):
 checks.append(msg)
 if not ok:fail.append(msg)
func meshes(n:Node)->Array:
 var out:Array=[]
 if n is MeshInstance3D:out.append(n)
 for ch in n.get_children():out.append_array(meshes(ch))
 return out
func geometry(n:Node)->PackedVector3Array:
 var out=PackedVector3Array()
 for m in meshes(n):
  for f in m.mesh.get_faces():out.append(m.global_transform*f)
 return out
# xz segment -> true world/local y of nearest face. TriangleMesh BVH traversed by Godot from an independent direction.
func bvh(arr:PackedVector3Array)->TriangleMesh:
 var tm=TriangleMesh.new()
 tm.create_from_faces(arr)
 return tm
func yhit(tm:TriangleMesh,x:float,z:float,bottom:bool)->float:
 var s=Vector3(x,-2.5 if bottom else 2.5,z)
 var e=Vector3(x,2.5 if bottom else -2.5,z)
 var q=tm.intersect_segment(s,e)
 if q.is_empty():return NAN
 return q.position.y
func _initialize():call_deferred("check_all")
func check_all():
 var sc=load("res://PF_Court_Test_Ostra_Silvo_R4.tscn")
 if not sc:print("Fixture missing.");quit(5);return
 var ob=sc.instantiate();get_root().add_child(ob)
 await process_frame
 var floors={}
 for t in ["Near","Far"]:
  var nd=ob.get_node("Sidewalk/"+t)
  var gg=geometry(nd);req(gg.size()>1200,"R4 real triangles "+t);floors[t]=bvh(gg)
 var report={}
 for name_asset in ["Ostra","Silvo"]:
  var node:Node3D=ob.get_node(name_asset)
  req(abs(node.transform.basis.determinant()-1.0)<.00005,"unit rigid transform "+name_asset)
  var per={}
  for t in ["Near","Far"]:
   var child=node.get_node(t if name_asset=="Ostra" else t+"steel") as MeshInstance3D
   var model_faces=child.mesh.get_faces()
   var shape=bvh(model_faces)
   var xz=[]
   if name_asset=="Ostra":
    for r in [.1131,.1183]:
     for i in range(17):
      var a=(i+.391)*TAU/17;xz.append(Vector2(r*cos(a),r*sin(a)))
   else:
    for sx in [-1,1]:
     for z in [-.2677,.253]:
      for i in range(11):
       var a=(i+.391)*TAU/11;xz.append(Vector2(.788*sx+.018*cos(a),z+.029*sin(a)))
   for target in ["Near","Far"]:
    var lo=INF;var hi=-INF;var n=0;var low_flat_error=0.
    for pt in xz:
     var y=yhit(shape,pt.x,pt.y,true)
     if not is_finite(y):continue
     var p=node.global_transform*Vector3(pt.x,y,pt.y)
     var h=yhit(floors[target],p.x,p.z,false)
     if not is_finite(h):continue
     var gap=(p.y-h)*1000.;lo=minf(lo,gap);hi=maxf(hi,gap);n+=1
     low_flat_error=maxf(low_flat_error,absf((.100-h)*1000.))
    req(n==xz.size(),"%s %s/%s all real upward/downward intersections"%[name_asset,t,target])
    var limit=.055 if name_asset=="Ostra" else .16
    req(maxf(absf(lo),absf(hi))<limit,"%s %s/%s held-out support <%.3fmm"%[name_asset,t,target,limit])
    req(lo+6>5.5 and hi+6>5.5,"%s %s/%s +6mm lift rejected"%[name_asset,t,target])
    req(low_flat_error>limit,"%s %s/%s flat proxy rejected"%[name_asset,t,target])
    per[t+"/"+target]={"distinct_points":n,"minmax_mm":[lo,hi],"misuse_flat_proxy_max_mm":low_flat_error,"known_lift_min_mm":lo+6}
  report[name_asset]=per
 var output={"passed":fail.is_empty(),"checks":checks,"failures":fail,"geometry_on_native_engine":report,"scope":"Godot 4.8 headless native imports and actual indexed mesh intersections, isolated off-map bench/planter receiving proof. No GPU pixels, whole-game placement or donor binary publication claim."}
 var args=OS.get_cmdline_user_args()
 if args.size()>0:
  var p=FileAccess.open(args[0],FileAccess.WRITE);p.store_string(JSON.stringify(output,"  ")+"\n");p.close()
 print("COURT_RECOVERY ",JSON.stringify({"pass":fail.is_empty(),"failures":fail,"tests":checks.size(),"geometry":report}))
 ob.free();quit(0 if fail.is_empty() else 7)
