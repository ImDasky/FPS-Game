extends SceneTree
const NER="res://Map001/Props/B-BENCH-004/PF_NerlowCrescentCourtyardBench.tscn"
var cklist=[];var fails=[]
func ck(x:bool,s:String):cklist.append(s);if not x:fails.append(s)
func allm(n):
 var out=[]
 if n is MeshInstance3D:out.append(n)
 for x in n.get_children():out.append_array(allm(x))
 return out
func tree(g,world):
 var q=PackedVector3Array()
 for m in allm(g):
  for v in m.mesh.get_faces():q.append((m.global_transform*v if world else v)*1000.)
 var t=TriangleMesh.new();t.create_from_faces(q);return t
func height(t,xz,bottom):
 var h=t.intersect_segment(Vector3(xz.x,(-1. if bottom else 1.),xz.y)*1000.,Vector3(xz.x,(1. if bottom else -1.),xz.y)*1000.);return NAN if h.is_empty() else h.position.y*.001
func board(a,x,z):
 return Vector2(x*cos(a)+(1.860+z)*sin(a),-x*sin(a)+(1.860+z)*cos(a)-1.860)
func sole_points(audit):
 var out=[]
 for ang in [-.278,.278]:
  for signz in [-1.,1.]:
   if audit:
    for x in [-.031,-.019,-.008,.001,.014,.029]:
     for z in [.119,.127,.137,.144,.154,.158]:out.append(board(ang,x,signz*z))
   else:
    for x in [-.023,.007,.023]:
     for z in [.124,.135,.151]:out.append(board(ang,x,signz*z))
 return out
func fitted(floor,foot,c:Vector2,P):
 var xr=0.;var zr=0.;var mean=0.;var obs=[]
 for q in P:
  var f=height(foot,q,true);var x=q.y;var z=-q.x;var h=height(floor,c+Vector2(x,z),false)
  if not (is_finite(h) and is_finite(f)):return {}
  var y=h-f;obs.append([x,z,y]);xr+=x;zr+=z;mean+=y
 var n=P.size();xr/=n;zr/=n;mean/=n;var xx=0.;var zz=0.;var xz=0.;var xy=0.;var zy=0.
 for v in obs:
  var x=v[0]-xr;var z=v[1]-zr;var y=v[2]-mean;xx+=x*x;zz+=z*z;xz+=x*z;xy+=x*y;zy+=z*y
 var det=xx*zz-xz*xz;var m_x=(zz*xy-xz*zy)/det;var m_z=(xx*zy-xz*xy)/det;var h0=mean-m_x*xr-m_z*zr
 var up=Vector3(-m_x,1,-m_z).normalized();var front=(Vector3.RIGHT-up*up.dot(Vector3.RIGHT)).normalized();var right=up.cross(front).normalized();var X=Transform3D(Basis(right,up,front),Vector3(c.x,h0,c.y));var err=0.
 for v in obs:err=maxf(err,absf((v[2]-h0-m_x*v[0]-m_z*v[1])*1000.))
 return {"pose":X,"fit_error_mm":err,"floor_m_per_m":[m_x,m_z],"site":c}
func _initialize():call_deferred("run")
func run():
 var slab=load("res://D-SIDEWALK-001.tscn").instantiate();var bench=load(NER).instantiate();root.add_child(slab);root.add_child(bench)
 for i in 5:await physics_frame
 var floor={};var feet={}
 for t in ["Near","Far"]:floor[t]=tree(slab.get_node(t),true);feet[t]=tree(bench.get_node(t+"_stone"),false)
 var fit=sole_points(false);var audit=sole_points(true);var best=INF;var selected={};var choices=[]
 for cx in [1.53,1.59,1.65,1.71]:
  for cz in [-1.68,-1.85,-2.02,-2.19,-2.34]:
   var trial=fitted(floor.Near,feet.Near,Vector2(cx,cz),fit)
   if trial.is_empty():continue
   choices.append([cx,cz,trial.fit_error_mm])
   if trial.fit_error_mm<best:best=trial.fit_error_mm;selected=trial
 ck(choices.size()>=12 and not selected.is_empty(),"At least twelve genuine candidate sites evaluated from cast feet against the registered native sidewalk")
 if selected.is_empty():quit(2);return
 bench.transform=selected.pose;ck(absf(bench.basis.determinant()-1.)<1e-5,"Registered receiving pose orthonormal, no mesh deformation")
 for i in 4:await physics_frame
 var measure={}
 for b in ["Near","Far"]:
  for f in ["Near","Far"]:
   var lo=inf_value();var hi=-lo;var n=0;var wrong_ground=0.;var worst=0.
   for q in audit:
    var x=height(feet[b],q,true)
    if not is_finite(x):continue
    var world=bench.transform*Vector3(q.x,x,q.y);var ground=height(floor[f],Vector2(world.x,world.z),false)
    if not is_finite(ground):continue
    var diff=(world.y-ground)*1000.;lo=minf(lo,diff);hi=maxf(hi,diff);n+=1;worst=maxf(worst,absf(diff));wrong_ground=maxf(wrong_ground,absf((x+.1-ground)*1000.))
   ck(n==144 and worst<1.30,b+"/"+f+" all 144 held-out cast foot/pavement intersections, <1.30mm maximum offset")
   ck(lo+5.>3.60 and wrong_ground>worst+.03,b+"/"+f+" +5mm raised prop and guessed level-100mm controls distinct from fitted mesh pose")
   measure[b+"/"+f]={"stations":n,"min_mm":lo,"max_mm":hi,"nominal_flat_error_mm":wrong_ground}
 var walk=CharacterBody3D.new();var c=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.245;cap.height=1.66;c.shape=cap;c.position=Vector3.UP*.83;walk.add_child(c);root.add_child(walk);walk.collision_mask=1;walk.position=Vector3(.75,.105,-.47);walk.floor_snap_length=.07
 for j in 16:await physics_frame;walk.velocity=Vector3(0,-2,0);walk.move_and_slide()
 var grounded=0;var walls=0
 for j in 180:
  await physics_frame;walk.velocity=Vector3(0,-.80,-.88);walk.move_and_slide();if walk.is_on_floor():grounded+=1
  if walk.is_on_wall():walls+=1
 ck(grounded>=178 and walls==0 and walk.position.z<-2.99,"Native human-scale collision capsule traverses the genuine remaining sidewalk between both bench feet")
 var a=PhysicsShapeQueryParameters3D.new();a.shape=cap;a.collision_mask=1;a.exclude=[walk.get_rid(),slab.get_node("WalkGrade").get_rid()];a.transform=Transform3D(Basis(),Vector3(selected.site.x,.94,selected.site.y));var hits=bench.get_world_3d().direct_space_state.intersect_shape(a)
 ck(hits.size()>0,"Wrong capsule placed inside actual bench has real positive collision")
 var out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);out.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Detached true native D-SIDEWALK-001 R4 and actual Nerlow B-BENCH-004. Fitted furniture geometry and one human-scale clearance walk only; not a full map, urban-plaza acceptance or GPU measurement.","checks":cklist,"failures":fails,"fit_candidates":choices,"chosen":str(selected.pose),"fit_stations":fit.size(),"fresh_audit":measure,"walk":{"grounded":grounded,"ticks":180,"walls":walls,"finish":str(walk.position),"positive_wrong_position":hits.size()}},"  ")+"\n");out.close();print("NERLOW_STREET ",cklist.size()," ",fails," ",measure," grounded ",grounded," walls ",walls," ",walk.position);walk.free();bench.free();slab.free();quit(0 if fails.is_empty() else 3)
func inf_value():return INF
