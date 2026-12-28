extends SceneTree
# Native real registers: each tier samples actual imported sidewalk faces and
# independently imported shoe triangles. A sign-flipped ray, +6mm placement, and
# off-sidewalk query must fail. Only first-fit pose is recorded; this fixture
# is not an approved gameplay placement.
const BIN="res://Map001/Props/B-TRASH_CAN_DUMPSTER-002/PF_FenwickCivicReceptacle.tscn"
var checks:Array[String]=[]
var failed:Array[String]=[]
func req(ok:bool,id:String):
 checks.append(id)
 if not ok:failed.append(id)
func meshes(n:Node)->Array:
 var found=[]
 if n is MeshInstance3D:found.append(n)
 for child in n.get_children():found.append_array(meshes(child))
 return found
func build_tree(n:Node,use_world:bool)->TriangleMesh:
 var geom=PackedVector3Array()
 for m in meshes(n):
  for v in m.mesh.get_faces():geom.append((m.global_transform*v if use_world else v)*1000.)
 var out=TriangleMesh.new();out.create_from_faces(geom);return out
func yh(m:TriangleMesh,p:Vector2,bottom:bool)->float:
 var q=Vector3(p.x,(-1.8 if bottom else 1.8),p.y)*1000.;var en=Vector3(q.x,-q.y,q.z);var f=m.intersect_segment(q,en)
 return NAN if f.is_empty() else (f.position.y*.001)
func footprint(n:int,offset:float)->Array:
 var out=[]
 for r in [.156,.169,.182,.189]:
  for j in n:
   var a=(j+offset)*TAU/n;out.append(r*Vector2(cos(a),sin(a)))
 return out
func _initialize():call_deferred("run")
func run():
 var slab=load("res://D-SIDEWALK-001.tscn").instantiate();var prop=load(BIN).instantiate();root.add_child(slab);root.add_child(prop)
 await process_frame
 var t={};var soles={}
 for lv in ["Near","Far"]:t[lv]=build_tree(slab.get_node(lv),true)
 for lv in ["Near","Far","Distant"]:soles[lv]=build_tree(prop.get_node(lv+"_rubber"),false)
 var fit_stations=footprint(13,.233);var audit=footprint(59,.431);var win={};var err=INF;var total=0;var all_r=[]
 for x in [1.40,1.49,1.58,1.67,1.75]:
  for z in [-1.10,-1.28,-1.46,-1.64,-1.82,-2.0,-2.18]:
   var c=Vector2(x,z);var h=0.;var dx=0.;var dz=0.;var den=0.;var accepted=true;var ys=[]
   for off in fit_stations:
    var v=yh(t.Near,c+off,false);var w=yh(soles.Near,off,true)
    if not (is_finite(v) and is_finite(w)):accepted=false;break
    var hh=v-w;ys.append(hh);h+=hh;dx+=off.x*hh;dz+=off.y*hh;den+=off.x*off.x
   if not accepted:continue
   h/=fit_stations.size();dx/=den;dz/=den
   var er=0.
   for i in fit_stations.size():er=maxf(er,absf(h+dx*fit_stations[i].x+dz*fit_stations[i].y-ys[i]))
   total+=1
   if er<err:err=er;win={"c":c,"h":h,"dx":dx,"dz":dz}
 req(total>=25 and not win.is_empty(),"Independent full-body contact samples on 25+ candidate sidewalk positions")
 if win.is_empty():print("NO RECEIVER");quit(1);return
 # Rigid transform (no nonuniform scale/simplified flatten). Set three columns.
 var up=Vector3(-win.dx,1.,-win.dz).normalized();var right=Vector3(1.,win.dx,0.).normalized();var back=right.cross(up).normalized()
 prop.transform=Transform3D(Basis(right,up,back),Vector3(win.c.x,win.h,win.c.y))
 req(absf(prop.transform.basis.determinant()-1.)<.00001,"Sole placed using true orthonormal transform")
 var measurements={}
 for dt in ["Near","Far","Distant"]:
  for lev in ["Near","Far"]:
   var lo=INF;var hi=-INF;var n_ok=0;var flat_error=0.
   for off in audit:
    var y=yh(soles[dt],off,true)
    if not is_finite(y):continue
    var p=prop.transform*Vector3(off.x,y,off.y);var floor_y=yh(t[lev],Vector2(p.x,p.z),false)
    if not is_finite(floor_y):continue
    n_ok+=1;var gap=(p.y-floor_y)*1000.;lo=minf(lo,gap);hi=maxf(hi,gap);flat_error=maxf(flat_error,absf(y+.1-floor_y)*1000.)
   req(n_ok==236,dt+"/"+lev+" 236 independently sampled real mesh contacts")
   req(maxf(absf(lo),absf(hi))<=.45,dt+"/"+lev+" crown shoe does not visibly float or sink (0.45mm maximum)")
   req(lo+6.>5.4,dt+"/"+lev+" lifted +6mm placement negative control")
   req(flat_error>maxf(absf(lo),absf(hi))+.025,dt+"/"+lev+" guessed flat movement grade is not sufficient")
   measurements[dt+"/"+lev]={"held_out_sites":n_ok,"closest_mm":lo,"farthest_mm":hi,"level_y100mm_error_mm":flat_error}
 var off=yh(t.Near,Vector2(-.8,-2),false);req(not is_finite(off),"Off-sidewalk ray cannot accidentally register to artificial ground")
 var out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);out.store_string(JSON.stringify({"asset":"B-TRASH_CAN_DUMPSTER-002","receiver":"Actual retained D-SIDEWALK-001 R4 true near/far GLBs","engine":Engine.get_version_info().string,"checks":checks,"failures":failed,"measured":measurements,"candidate_sites":total,"fit_sites":52,"final_center_m":[win.c.x,win.h,win.c.y],"transform":str(prop.transform),"scope":"Detached game prop mesh registration only; not a committed level placement, GPU capture or game movement benchmark."},"  ")+"\n");out.close();print("FENWICK_STREET ",checks.size()," ",failed," ",measurements);prop.free();slab.free();quit(0 if failed.is_empty() else 2)
