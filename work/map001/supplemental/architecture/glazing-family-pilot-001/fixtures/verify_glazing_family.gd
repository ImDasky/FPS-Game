extends SceneTree
var checks={};var failed=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failed.append(k)
func proxy(n:Node3D,m:MeshInstance3D,l:int)->StaticBody3D:
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform;return b
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func front(x:float,y:float,l:int):return ray(Vector3(x,y,.12),Vector3(x,y,-.33),l)
func rear(x:float,y:float,l:int):return ray(Vector3(x,y,-.33),Vector3(x,y,.12),l)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://glazing-family-expected.json"));var scene=load("res://PF_GlazingFamilyExactFrameFixture.tscn").instantiate();root.add_child(scene);var metrics={};var prox={}
 for i in range(1,4):
  var id="A-WINDOW_GLASS_SHUTTER-00"+str(i+1);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var frame=group.get_node("ExistingFrame");var glass=group.get_node("Glazing")
  ck(id+" exact existing prior frame prefab untouched",frame.scene_file_path.ends_with("PF_URB_"+a.frame_name+"_"+a.frame_id.right(3)+".tscn") and frame.position==Vector3.ZERO)
  for t in ["Near","Far"]:proxy(frame,frame.get_node(t),1024 if t=="Near"else 2048)
  var body=glass.get_node("FixedGlazingCollision")as StaticBody3D
  var num=1 if i!=2 else 4
  ck(id+" distinct actual replaceable glazing count independent from source",body.get_child_count()==num and g.collision_outputs.size()==num and body.collision_layer==1 and body.collision_mask==0)
  body.collision_layer=65536
  var mm={};var pp={}
  for role in g.roles:
   var mesh=glass.get_node("SeparateContinuousGaskets"if role=="Gaskets"else role)as MeshInstance3D;var p=proxy(glass,mesh,4096 if role=="Gaskets"else 8192);pp[role]=p
   var ar=mesh.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nrm=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[role]
   var ok=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and ix.size()/3==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var t=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nrm[j].is_finite()and t.is_finite();md=maxf(md,absf(t.dot(nrm[j])))
   for j in range(0,ix.size(),3):
    var q=ix[j];var r=ix[j+1];var s=ix[j+2];ma=minf(ma,(vv[r]-vv[q]).cross(vv[s]-vv[q]).length()*.5);mu=minf(mu,absf((uv[r]-uv[q]).cross(uv[s]-uv[q]))*.5)
   ck(id+" "+role+" actual source native mesh/UV normals tangents",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"max_dot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for p0 in rec.components:lo=lo.min(v(p0.bounds_m[0]));hi=hi.max(v(p0.bounds_m[1]))
   var box=mesh.mesh.get_aabb()
   ck(id+" "+role+" exact actual source envelope",box.position.distance_to(lo)<.00005 and box.end.distance_to(hi)<.00005)
   ck(id+" "+role+" independent hard frame/socket envelope",box.position.x>=0. and box.position.y>=0. and box.end.x<=1.2 and box.end.y<=1.35 and box.position.z>=-.113 and box.end.z<=-.071,{"lo":va(box.position),"hi":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   if role=="Gaskets":ck(id+" separate actual original gasket material",mat.resource_path.ends_with("MAT_Frame_Buffer.tres"))
   else:
    var c=body.get_node(role)as CollisionShape3D;var sh=c.shape as ConcavePolygonShape3D
    ck(id+" "+role+" actual corresponding independent native collision exact face arrays",sh.backface_collision and sh.get_faces()==mesh.mesh.get_faces()and sh.resource_path.ends_with(g.collision_outputs[role]))
    ck(id+" "+role+" exact inherited transparent held glass material role",mat.resource_path.ends_with("MAT_URB_SeatedCommercialGlass_006.tres") and mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and absf(mat.albedo_color.a-.16)<.00001 and absf(mat.roughness-.095)<.00001)
    ck(id+" "+role+" physical actual six mm thickness independent from material",absf(box.size.z-.006)<.00004,box.size.z)
   mm[role]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
  metrics[id]=mm;prox[id]=pp
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-WINDOW_GLASS_SHUTTER-00"+str(i+1);var g=exp[id];var a=g.recipe;var x=float(i-1)*3.;var group=scene.get_node("Test"+str(i));var glass=group.get_node("Glazing");var fz=float(a.pane_z[1]);var rz=float(a.pane_z[0]);var stats={}
  for role in g.collision_outputs:
   var pane=glass.get_node(role)as MeshInstance3D;var box=pane.mesh.get_aabb();var cx=x+box.position.x+box.size.x/2.;var cy=box.position.y+box.size.y/2.
   # Actual pane center and surrounding interior field positions, measured front/rear physical faces and real collider.
   var hits=0
   for u in [-.25,0.,.25]:
    for w in [-.25,0.,.25]:
     var px=cx+u*box.size.x;var py=cy+w*box.size.y
     var p=front(px,py,8192);var q=rear(px,py,8192);var r=front(px,py,65536)
     var ok=not p.is_empty()and not q.is_empty()and not r.is_empty()
     var dep=(p.position.z-q.position.z)*1000. if ok else -1.
     ck(id+" "+role+" actual separate thickness plane and closed static pane collision "+str([u,w]),ok and absf(dep-6.)<.06 and absf(p.position.z-fz)<.00005 and absf(q.position.z-rz)<.00005 and p.position.distance_to(r.position)<.00008,dep)
     if ok:hits+=1
   var rr=[]
   # Individual rectangle gasket supports both physical pane and actual pre-existing frame shoulder.
   if i<3:
    for t in ["Near","Far"]:
     var fl=1024 if t=="Near"else 2048
     for side in ["left","right","bottom","top"]:
      var px=cx;var py=cy
      if side=="left":px=x+box.position.x+.002
      if side=="right":px=x+box.end.x-.002
      if side=="bottom":py=box.position.y+.002
      if side=="top":py=box.end.y-.002
      var original=front(px,py,fl);var gasketrear=rear(px,py,4096);var gasketfront=front(px,py,4096);var panerear=rear(px,py,8192)
      var ok=not original.is_empty()and not gasketrear.is_empty()and not gasketfront.is_empty()and not panerear.is_empty()
      var frame_embed=(original.position.z-gasketrear.position.z)*1000. if ok else -10.;var pane_gap=(panerear.position.z-gasketfront.position.z)*1000. if ok else -10.
      ck(id+" "+role+" "+t+" actual existing frame shoulder elastomer contact "+side,ok and frame_embed>=-.05 and frame_embed<=1.30,frame_embed)
      ck(id+" "+role+" "+t+" separate exact pane-gasket contact "+side,ok and absf(pane_gap)<.10,pane_gap)
      rr.append([t,side,frame_embed,pane_gap])
     # Side clearance sampled at mid-glass depth near pane margins. Actual frame must not touch pane bulk at z=-.081.
     var z=-.081
     var left=ray(Vector3(cx,cy,z),Vector3(x-.1,cy,z),fl);var right=ray(Vector3(cx,cy,z),Vector3(x+1.3,cy,z),fl)
     var l=ray(Vector3(x+box.position.x-.002,cy,z),Vector3(cx,cy,z),8192)
     var r=ray(Vector3(x+box.end.x+.002,cy,z),Vector3(cx,cy,z),8192)
     var ok=not left.is_empty()and not right.is_empty()and not l.is_empty()and not r.is_empty()
     var cl=(l.position.x-left.position.x)*1000. if ok else -1.;var cr=(right.position.x-r.position.x)*1000. if ok else -1.
     ck(id+" "+role+" "+t+" actual glass-to-frame clear side margins (no glass interference)",ok and cl>2.8 and cl<7.2 and cr>2.8 and cr<7.2,[cl,cr])
   else:
    for t in ["Near","Far"]:
     var fl=1024 if t=="Near"else 2048
     for px in [.17,.25,.35,.45,.6,.75,.85,.95,1.03]:
      var frame=ray(Vector3(x+px,.7,-.100),Vector3(x+px,1.4,-.100),fl);var p=ray(Vector3(x+px,1.4,-.100),Vector3(x+px,.7,-.100),8192)
      var frame2=ray(Vector3(x+px,.7,-.1045),Vector3(x+px,1.4,-.1045),fl);var seal=ray(Vector3(x+px,1.4,-.1045),Vector3(x+px,.7,-.1045),4096)
      var ok=not frame.is_empty()and not p.is_empty()and not frame2.is_empty()and not seal.is_empty()
      var clearance=(frame.position.y-p.position.y)*1000. if ok else -10.;var embed=(seal.position.y-frame2.position.y)*1000. if ok else -10.
      ck(id+" "+t+" actual curved pane free from pre-existing arch bulk "+str(px),ok and clearance>4.2 and clearance<10.,clearance)
      ck(id+" "+t+" shaped gasket contacts actual curved head "+str(px),ok and embed>=-.08 and embed<4.0,embed)
      var py=p.position.y-.002 if ok else .8;var pg=rear(x+px,py,8192);var sg=front(x+px,py,4096)
      var gap=(pg.position.z-sg.position.z)*1000. if not pg.is_empty()and not sg.is_empty()else 10.
      ck(id+" "+t+" shaped exact pane gasket rear support "+str(px),absf(gap)<.10,gap)
      rr.append([t,px,clearance,embed,gap])
    for t in ["Near","Far"]:
     var fl=1024 if t=="Near"else 2048;var left=ray(Vector3(x+.6,.4,-.100),Vector3(x-.1,.4,-.100),fl);var right=ray(Vector3(x+.6,.4,-.100),Vector3(x+1.3,.4,-.100),fl)
     var p=ray(Vector3(x-.1,.4,-.100),Vector3(x+.6,.4,-.100),8192);var q=ray(Vector3(x+1.3,.4,-.100),Vector3(x+.6,.4,-.100),8192)
     var ok=not left.is_empty()and not right.is_empty()and not p.is_empty()and not q.is_empty()
     var gl=(p.position.x-left.position.x)*1000. if ok else -1.;var gr=(right.position.x-q.position.x)*1000. if ok else -1.
     ck(id+" "+t+" shaped glass independent actual side clearance",ok and absf(gl-5.)<.1 and absf(gr-5.)<.1,[gl,gr])
   stats[role]={"actual_interior_samples":hits,"actual_seat_samples":rr}
  # Original window frame has no pane blockers; actual installed glass/actual existing frame cover all representative projected aperture probes.
  for t in ["Near","Far"]:
   var fl=1024 if t=="Near"else 2048
   for xx in [.065,.14,.30,.57,.60,.63,.85,1.06,1.135]:
    for yy in [.065,.2,.45,.646,.675,.704,1.,1.16,1.285]:
     var p=front(x+xx,yy,fl|8192|4096);var c=front(x+xx,yy,1|65536)
     ck(id+" "+t+" actual projected assembled frame/glass cover "+str([xx,yy]),not p.is_empty()and not c.is_empty())
  # Deliberate native candidate pane +20mm front shift; existing frame and separate gasket remain in place.
  var pane=glass.get_node("Pane1");var pxy=pane.mesh.get_aabb();var xx=x+pxy.position.x+.002;var yy=pxy.position.y+pxy.size.y/2.
  var orig=rear(xx,yy,8192);var gp=front(xx,yy,4096)
  var p0=prox[id]["Pane1"];var pos=p0.position;var ppane=pane.position;p0.position.z+=.02;pane.position.z+=.02;await physics_frame;await physics_frame
  var shifted=rear(xx,yy,8192);var gap=(shifted.position.z-gp.position.z)*1000. if not shifted.is_empty()and not gp.is_empty()else -1.
  ck(id+" deliberate +20mm individual pane shift creates real gasket gap",absf(gap-20.)<.10,gap)
  p0.position=pos;pane.position=ppane;await physics_frame;await physics_frame
  var restored=rear(xx,yy,8192);var rg=(restored.position.z-gp.position.z)*1000. if not restored.is_empty()and not gp.is_empty()else 10.
  ck(id+" restored individual actual pane contact",absf(rg)<.10,rg)
  metrics[id]["actual_seats"]=stats
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual separate original glazing and existing exact frame source. Physical glass body, gasket and static collision; inherited optics held, no live map or operation.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 print("GLAZING_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
