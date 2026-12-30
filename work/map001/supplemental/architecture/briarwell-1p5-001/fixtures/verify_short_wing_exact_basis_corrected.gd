extends SceneTree
var checks:Dictionary={}
var failure:Array=[]
var uv_checks:Dictionary={}
var uv_fails:Array=[]
var uv_rows=[]
func ck(n:String,v:bool):
 checks[n]=v
 if not v:failure.append(n)
func _initialize():run.call_deferred()
func proxy(r:Node3D,m:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0
 var s=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;s.shape=sh;b.add_child(s);r.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func cross(a:Vector2,b:Vector2):return a.x*b.y-a.y*b.x
func arrays(m:MeshInstance3D,f:Transform3D):
 var data=m.mesh.surface_get_arrays(0);var verts=data[Mesh.ARRAY_VERTEX];var ix=data[Mesh.ARRAY_INDEX];var uv=data[Mesh.ARRAY_TEX_UV];var pos=[]
 var t=f.affine_inverse()*m.global_transform
 for p in verts:pos.append(t*p)
 return [pos,ix,uv]
func caps(m:MeshInstance3D,f:Transform3D):
 var ar=arrays(m,f);var v=ar[0];var ix=ar[1];var rows=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]]
  if maxf(absf(a.x),maxf(absf(b.x),absf(c.x)))<.00003:rows.append([a,b,c])
 return rows
func cap_hit(rows:Array,spot:Vector2):
 var hit=[]
 for t in rows:
  var a=Vector2(t[0].y,t[0].z);var b=Vector2(t[1].y,t[1].z);var c=Vector2(t[2].y,t[2].z);var e=b-a;var f=c-a;var w=spot-a;var q=cross(e,f)
  if absf(q)<.0000000001:continue
  var s=cross(w,f)/q;var z=cross(e,w)/q
  if s>=-.00002 and z>=-.00002 and s+z<=1.00002:hit.append(t[0].x*(1-s-z)+t[1].x*s+t[2].x*z)
 return hit
func edge(m:MeshInstance3D,f:Transform3D,front:bool):
 var a=arrays(m,f);var p=a[0];var ix=a[1];var U=a[2];var rows={};var d=.15 if front else 0.
 for k in range(0,ix.size(),3):
  var ends=[];var third=[]
  for q in [ix[k],ix[k+1],ix[k+2]]:
   if absf(p[q].x)<.00003 and absf(p[q].z-d)<.000025:ends.append(q)
   elif absf(p[q].x)>.00004:third.append(q)
  if ends.size()!=2 or third.size()!=1 or absf(p[third[0]].z-d)>.0025:continue
  for q in ends:rows[str(round(p[q].y*1000000.)/1000000.)]=[p[q].y,U[q].x,U[q].y]
 var result=rows.values();result.sort_custom(func(a,b):return a[0]<b[0]);return result
func interp(r:Array,y:float):
 for k in range(r.size()-1):
  if y>=r[k][0]and y<=r[k+1][0]:
   var t=(y-r[k][0])/(r[k+1][0]-r[k][0]);return Vector2(lerpf(r[k][1],r[k+1][1],t),lerpf(r[k][2],r[k+1][2],t))
 return Vector2(INF,INF)
func mesh(n:Node3D,role:String,t:String):return n.get_node("Core"if role=="Core"else t+"/"+role)as MeshInstance3D
func cname(n:Node3D):return "StaticCorner"if n.name.begins_with("Corner")else"StaticWing"
func rg(a:Array):return [a.min(),a.max()] if a.size()else []
func run():
 var r=load("res://PF_BriarwellShortWingFullPerimeterExactBasisCorrected001.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var pieces=[];var corners=[];var wings=[]
 for i in range(4):
  var c=r.get_node("Corner%d"%i);corners.append(c);pieces.append(c)
  var a=r.get_node("Wing%dA"%i);var b=r.get_node("Wing%dB"%i);wings.append([a,b]);pieces.append(a);pieces.append(b)
 var mask={}
 var coremask={}
 for i in range(pieces.size()):
  var p=pieces[i];var m=1<<i;var cm=1<<(i+12)
  mask[p.name]=m;coremask[p.name]=cm;p.get_node(cname(p)).collision_layer=m
  proxy(r,p.get_node("Core"),cm)
 var roof=r.get_node("ExistingRoof");proxy(r,roof.get_node("Common/Base"),1<<24);roof.get_node("StructuralStatic").collision_layer=1<<26
 for i in range(2):
  for j in range(2):
   var f=r.get_node("Floor%d_%d"%[i,j]);f.get_node("FloorContact").collision_layer=1<<25
 await physics_frame;await physics_frame
 var contacts=[];var uvok=[];var uvbad=[];var pose=[];var collision_err=[];var footprint=[]
 for side in range(4):
  var prev=corners[(side+3)%4];var a=wings[side][0];var b=wings[side][1];var next=corners[side]
  var connects=[[prev,a,prev.to_global(Vector3(.5,0,.5)),a.global_position],[a,b,a.to_global(Vector3(1.5,0,0)),b.global_position],[b,next,b.to_global(Vector3(1.5,0,0)),next.global_position]]
  for k in range(3):
   var L=connects[k][0];var R=connects[k][1];var f=Transform3D(a.global_transform.basis,connects[k][3]);var name="%d:%d"%[side,k]
   var err=connects[k][2].distance_to(connects[k][3])*1000.;pose.append(err);ck("actual nominal exact source mating pose "+name,err<.005)
   for role in ["Core","Plaster","Wood"]:
    var spots=[Vector2(.6,.07),Vector2(2.3,.07)]if role=="Core"else [Vector2(.45,.004),Vector2(1.42,.125),Vector2(2.25,.125)]if role=="Plaster"else[Vector2(.04,.139),Vector2(.12,.135),Vector2(.51,.135),Vector2(.93,.136),Vector2(.995,.157),Vector2(1.005,.161)]
    for lt in ["Near","Far"]:
     for rt in ["Near","Far"]:
      var aa=caps(mesh(L,role,lt),f);var bb=caps(mesh(R,role,rt),f)
      for spot in spots:
       var left=cap_hit(aa,spot);var right=cap_hit(bb,spot);var good=left.size()>0 and right.size()>0
       if good:contacts.append(absf(left[0]-right[0])*1000.);good=absf(left[0]-right[0])<.00006
       ck("direct actual native indexed cap geometry "+name+" "+role+" "+lt+rt+str(spot),good)
   for p in [[.6,.10],[1.7,.10],[.03,.157],[.994,.167]]:
    var from=f*Vector3(-.012,p[0],p[1]);var to=f*Vector3(.012,p[0],p[1]);var l=ray(to,from,mask[L.name]);var rr=ray(from,to,mask[R.name]);var ok=not l.is_empty()and not rr.is_empty()
    if ok:collision_err.append(l.position.distance_to(rr.position)*1000.);ok=l.position.distance_to(rr.position)<.0005
    ck("actual installed geometry nominal collision socket "+name+str(p),ok)
   for front in [false,true]:
    for lt in ["Near","Far"]:
     for rt in ["Near","Far"]:
      var l=edge(mesh(L,"Plaster",lt),f,front);var rr=edge(mesh(R,"Plaster",rt),f,front)
      for y in [1.32,2.01,2.71]:
       var u=interp(l,y)if l.size()>1 else Vector2(INF,INF);var v=interp(rr,y)if rr.size()>1 else Vector2(INF,INF);var ok=u.is_finite()and v.is_finite()
       var error=1.
       if ok:
        var dd=u-v;dd.x-=round(dd.x);dd.y-=round(dd.y);error=dd.length()
       var key="actual plaster phase "+name+":"+str(int(front))+":"+lt+":"+rt+":"+str(y);uv_checks[key]=ok and error<.00012
       if not uv_checks[key]:uv_fails.append(key);uvbad.append(error)
       else:uvok.append(error)
       uv_rows.append([side,k,front,lt,rt,y,error,l.size(),rr.size()])
 # Actual support and unchanged wall bodies within 4m perimeter.
 var roofcontact=[];var floorcontact=[]
 for p in pieces:
  var samples=[Vector2(.08,.06),Vector2(.25,.06),Vector2(.44,.30),Vector2(.44,.44)]if p.name.begins_with("Corner")else[Vector2(.16,.06),Vector2(.75,.06),Vector2(1.34,.06)]
  for s in samples:
   var v=p.to_global(Vector3(s.x,0,s.y));var x=v.x;var z=v.z
   var top=ray(Vector3(x,.0,z),Vector3(x,-.4,z),coremask[p.name]);var rt=ray(Vector3(x,-.4,z),Vector3(x,.1,z),1<<24)
   var foot=ray(Vector3(x,-3.4,z),Vector3(x,-3.05,z),mask[p.name]);var ground=ray(Vector3(x,-3.05,z),Vector3(x,-3.4,z),1<<25)
   var ok=not top.is_empty()and not rt.is_empty()and not foot.is_empty()and not ground.is_empty()
   if ok:roofcontact.append(absf(top.position.y-rt.position.y)*1000.);floorcontact.append(absf(foot.position.y-ground.position.y)*1000.);ok=absf(top.position.y-rt.position.y)<.0005 and absf(foot.position.y-ground.position.y)<.0005
   ck("actual original roof/floor support "+str(p.name)+str(s),ok)
 # Closed diagnostic no doorway: exact four faces from inside and clear central point. Geometry only, no player path/shooter gameplay.
 for y in [-2.4,-1.62,-.4]:
  for i in range(4):
   var a=Vector3(2,y,2);var b=[Vector3(2,y,-.2),Vector3(4.2,y,2),Vector3(2,y,4.2),Vector3(-.2,y,2)][i];var q=ray(a,b,4095)
   ck("four actual closed nominal perimeter walls %.2f side %d"%[y,i],not q.is_empty() and absf(q.position.distance_to(a)-1.85)<.0005)
   if i==1:
    print("EAST_CENTER_CARDINAL ",y," ",q.position if not q.is_empty()else "none")
    for off in [-.02,.02]:
     var t=ray(a+Vector3(0,0,off),b+Vector3(0,0,off),4095)
     ck("east seam adjacent exact parallel control %.2f %.2f"%[y,off],not t.is_empty()and absf(t.position.distance_to(a+Vector3(0,0,off))-1.85)<.0005)

 ck("actual concave room center not occupied by a placeholder wall box",ray(Vector3(2,-3.0,2),Vector3(2,-.17,2),4095).is_empty())
 var q={"scope":"Supplemental 1.5m actual new source wings and four previously held Brackenwell source corners in 4m square, exact original Kirkstead and Rowan. Closed diagnostic with no doorway; not playable room or complete approval. Actual triangle mating/collider and plaster endpoint UV gates separate; old Brackenwell thin-proxy holds remain. No art, GPU, real construction or gameplay claim.","engine":Engine.get_version_info().string,"physical_checks":checks,"physical_failed":failure,"actual_plaster_uv_checks":uv_checks,"actual_plaster_uv_failed":uv_fails,"actual_uv_rows":uv_rows,"metrics":{"nominal_pose_error_mm":rg(pose),"actual_direct_cap_contact_mm":rg(contacts),"actual_static_collision_socket_error_mm":rg(collision_err),"actual_roof_underface_contact_error_mm":rg(roofcontact),"actual_native_floor_contact_error_mm":rg(floorcontact),"actual_uv_passing_modulo_error":rg(uvok),"actual_uv_failing_modulo_error":rg(uvbad)}}
 var o=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);o.store_string(JSON.stringify(q,"  ")+"\n");o.close();print("SHORT_WING_PERIMETER physical ",checks.size()-failure.size(),"/",checks.size()," ",failure," UV ",uv_checks.size()-uv_fails.size(),"/",uv_checks.size()," ",q.metrics);quit(0 if failure.is_empty()and uv_fails.is_empty()else 6)
