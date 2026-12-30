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
func top(x:float,z:float,l:int):
 return ray(Vector3(x,1.8,z),Vector3(x,-.3,z),l)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func posbase(a:Dictionary,u:float)->float:
 var lo=float(a.base_height);var hi=float(a.top_height)
 return lo+(hi-lo)*(1.-absf(u-2.)/2.) if a.kind=="gable"else lo+(hi-lo)*u/4.
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://roof-family-expected.json"));var scene=load("res://PF_RoofFamilyActualPairedBackingFixture.tscn").instantiate();root.add_child(scene);var metrics={};var proxies={}
 for i in range(1,4):
  var id="A-ROOF-00"+str(i+4);var g=exp[id];var spec=g.recipe;var group=scene.get_node("Test"+str(i));var P=[]
  for n in range(1,3):
   var b=group.get_node("ExistingBacking"+str(n));var d=group.get_node("Draft"+str(n));var want=Vector3.ZERO if n==1 else(Vector3(4,0,0)if spec.pair_axis=="x"else Vector3(0,0,4))
   ck(id+" actual exact native backing and roof placement "+str(n),b.scene_file_path.ends_with("PF_URB_CairnwellExposedBeamSoffit_004.tscn")and b.position.is_equal_approx(want)and d.position.is_equal_approx(want+Vector3(0,.16,0)))
   proxy(b,b.get_node("Common/Backing"),1024)
   P.append({"Shell":proxy(d,d.get_node("Shell"),2048),"Near":proxy(d,d.get_node("Near"),4096),"Far":proxy(d,d.get_node("Far"),8192)})
   if i==3:
    var tr=d.get_node("ExistingAshfordClerestory");ck(id+" actual exact reused old original transom "+str(n),tr.scene_file_path.ends_with("PF_URB_AshfordFixedHighTransom_004.tscn")and tr.position.is_equal_approx(Vector3(1,.34,4)))
    proxy(tr,tr.get_node("Visual/OuterSeal"),16384)
    for node in ["Outer","Mullions","Glass1","Glass2","Glass3"]:proxy(tr,tr.get_node("Visual/"+node),32768)
    ck(id+" inherited source glass role optics explicitly separate "+str(n),tr.get_node("Visual/Glass1").material_override.resource_path.ends_with("MAT_URB_SeatedCommercialGlass_006.tres"))
   var c=d.get_node("ActualRoofCollision")as StaticBody3D
   ck(id+" actual original closed static shape count "+str(n),c.collision_layer==1 and c.collision_mask==0 and c.get_child_count()==2)
  proxies[id]=P
  var d=group.get_node("Draft1");var m={}
  for role in ["Shell","Near","Far"]:
   var mesh=d.get_node(role)as MeshInstance3D;var a=mesh.mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var nrm=a[Mesh.ARRAY_NORMAL];var tan=a[Mesh.ARRAY_TANGENT];var ix=a[Mesh.ARRAY_INDEX];var rec=g.roles[role]
   var ok=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var t=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nrm[j].is_finite()and t.is_finite();md=maxf(md,absf(t.dot(nrm[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+role+" actual native finite UV normals tangents",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"max_dot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   var box=mesh.mesh.get_aabb()
   ck(id+" "+role+" exact actual source envelope",box.position.distance_to(lo)<.00005 and box.end.distance_to(hi)<.00005)
   ck(id+" "+role+" independent 4m plan bound and declared max height",box.position.x>=-.00003 and box.position.z>=-.00003 and box.end.x<=4.00003 and box.end.z<=4.00003 and box.position.y>=-.00003 and box.end.y<=float(spec.independent_max_y)+.00003,{"min":va(box.position),"max":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   var want="MAT_URB_Concrete_Cast_001.tres" if role=="Shell"else("MAT_Frame_Powder.tres" if i==2 else"MAT_URB_Zinc_Weathered_001.tres")
   ck(id+" "+role+" exact existing original material role",mat.resource_path.ends_with(want) and mat.albedo_texture and mat.normal_texture and mat.roughness_texture)
   if role in ["Shell","Far"]:
    var sh=d.get_node("ActualRoofCollision/"+role).shape as ConcavePolygonShape3D
    ck(id+" "+role+" actual separate native collision exact imported source faces",sh.backface_collision and sh.get_faces()==mesh.mesh.get_faces())
   if role!="Shell":ck(id+" "+role+" actual native LOD switch",mesh.visibility_range_end==14. if role=="Near"else mesh.visibility_range_begin==14.)
   m[role]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
  metrics[id]=m
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-ROOF-00"+str(i+4);var g=exp[id];var a=g.recipe;var X=float(i-1)*12.;var group=scene.get_node("Test"+str(i));var stat={}
  # True exact perimeter source shell on actual continuous old support top. Detached roof artwork remains hollow.
  for q in [Vector2(.06,.15),Vector2(.06,1.),Vector2(.06,2.),Vector2(.06,3.6),Vector2(3.94,.15),Vector2(3.94,1.),Vector2(3.94,2.),Vector2(3.94,3.6),Vector2(.5,.05),Vector2(1.5,.05),Vector2(2.5,.05),Vector2(3.5,.05),Vector2(.5,3.95),Vector2(1.5,3.95),Vector2(2.5,3.95),Vector2(3.5,3.95)]:
   var old=top(X+q.x,q.y,1024);var shell=ray(Vector3(X+q.x,.08,q.y),Vector3(X+q.x,.4,q.y),2048)
   # ray can start inside original slab; mask only candidate shell, exact contact should occur at y=.16
   var err=absf(old.position.y-shell.position.y)*1000. if not old.is_empty()and not shell.is_empty()else 100.
   ck(id+" exact actual continuous receiver support and shell foot "+str(q),err<.08,err)
  var cavity=ray(Vector3(X+1.,.23,1.5),Vector3(X+3.,.23,1.5),2048|4096|8192)
  ck(id+" actual hollow enclosure inside remains empty (not filled giant box)",cavity.is_empty())
  for t in ["Near","Far"]:
   var l=4096 if t=="Near"else 8192
   var profile_samples=[]
   for u in [.60,1.2,2.8,3.4]:
    # Real geometric base and crest measurement, independent from shader or texture.
    var cross0=.2 if a.profile=="corrugated"else .25
    var cross1=.1 if a.profile=="corrugated"else .5
    var x0=X+(cross0 if i==3 else u);var z0=u if i==3 else cross0
    var x1=X+(cross1 if i==3 else u);var z1=u if i==3 else cross1
    var h0=top(x0,z0,l);var h1=top(x1,z1,l);var ok=not h0.is_empty()and not h1.is_empty()
    var delta=(h1.position.y-h0.position.y)*1000. if ok else -1.;profile_samples.append(delta)
    var expected=36. if a.profile=="corrugated"else 24.
    ck(id+" "+t+" actual physical formed crest height "+str(u),ok and absf(delta-expected)<.12,delta)
    var base=posbase(a,u)+.16
    var back=ray(Vector3(x0,base-.10,z0),Vector3(x0,base+.10,z0),l)
    var deck=top(x0,z0,2048)
    var err=absf(back.position.y-deck.position.y)*1000. if not back.is_empty()and not deck.is_empty()else 100.
    ck(id+" "+t+" actual cover trough underside on real deck "+str(u),err<.12,err)
    var collision=top(x1,z1,1)
    ck(id+" "+t+" actual physical cover/collision crest agreement "+str(u),not collision.is_empty()and not h1.is_empty()and absf(collision.position.y-h1.position.y)<.001)
   for q in [Vector2(-.04,1.),Vector2(1.,-.04)]:
    ck(id+" "+t+" independent roof source outside footprint negative "+str(q),top(X+q.x,q.y,l|2048).is_empty())
   stat[t]={"actual_crest_height_mm_minmax":[profile_samples.min(),profile_samples.max()]}
  # Same module and mixed actual LOD butt pair seam, physical source roof cover elevation continuity. No guarantee of optical seam hiding.
  for combo in [["Near","Near"],["Far","Far"],["Near","Far"],["Far","Near"]]:
   var p=proxies[id]
   for j in [0,1]:
    for tier in ["Near","Far"]:p[j][tier].collision_layer=65536 if tier==combo[j]else 0
   await physics_frame;await physics_frame
   for u in [.3,1.05,1.6,2.4,3.0,3.7]:
    for delta in [-.001,0.,.001]:
     var qx=X+(4.+delta if a.pair_axis=="x"else u);var qz=u if a.pair_axis=="x"else 4.+delta
     var h=top(qx,qz,65536)
     var crest=.024 if a.profile=="standing"else 0.
     var target=posbase(a,u)+.16+crest
     ck(id+" "+str(combo)+" actual modular paired cover edge "+str([u,delta]),not h.is_empty()and absf(h.position.y-target)<.00035,h.position.y-target if not h.is_empty()else 4.)
  for j in [0,1]:proxies[id][j].Near.collision_layer=4096;proxies[id][j].Far.collision_layer=8192
  await physics_frame;await physics_frame
  # Deliberately separate second physical source module 20mm; actual roof gap must be detected and restored.
  var second=group.get_node("Draft2");var op=second.position
  if a.pair_axis=="x":second.position.x+=.02
  else:second.position.z+=.02
  await physics_frame;await physics_frame
  for u in [.7,1.4,2.6,3.3]:
   var x0=X+(4.01 if a.pair_axis=="x"else u);var z0=u if a.pair_axis=="x"else 4.01
   ck(id+" deliberate 20mm real roof-shell seam gap "+str(u),top(x0,z0,4096|8192|2048).is_empty())
  second.position=op;await physics_frame;await physics_frame
  for u in [.7,1.4,2.6,3.3]:
   var x0=X+(4.001 if a.pair_axis=="x"else u);var z0=u if a.pair_axis=="x"else 4.001
   ck(id+" restored actual roof cover seam "+str(u),not top(x0,z0,4096).is_empty())
  if i==3:
   # Exact actual physically pierced clerestory rough opening and original existing Ashford transom. Original trim hood may extend 13mm beyond wall face (inherited).
   for px in [1.17,1.30,1.6,1.9,2.1,2.4,2.7,2.83]:
    for py in [.41,.53,.70,.78]:
     var p=Vector3(X+px,.16+py,4.15);var q=Vector3(X+px,.16+py,3.55)
     ck(id+" actual physically open clerestory shell "+str([px,py]),ray(p,q,2048).is_empty())
     ck(id+" existing genuine original frame/glass occupies separate aperture "+str([px,py]),not ray(p,q,32768).is_empty()and not ray(p,q,1).is_empty())
   for yy in [.42,.49,.59,.71,.76]:
    var y=.16+yy;var z=3.896
    var O=ray(Vector3(X+1.25,y,z),Vector3(X+.85,y,z),2048);var D=ray(Vector3(X+.85,y,z),Vector3(X+1.3,y,z),16384)
    var o=ray(Vector3(X+2.75,y,z),Vector3(X+3.15,y,z),2048);var d=ray(Vector3(X+3.15,y,z),Vector3(X+2.75,y,z),16384)
    var ok=not O.is_empty()and not D.is_empty()and not o.is_empty()and not d.is_empty()
    var gl=(D.position.x-O.position.x)*1000. if ok else -1.;var gr=(o.position.x-d.position.x)*1000. if ok else -1.
    ck(id+" exact actual original transom mounting source clearance "+str(yy),ok and absf(gl-.3)<.08 and absf(gr-.3)<.08,[gl,gr])
   var d=group.get_node("Draft1/ExistingAshfordClerestory");var w=d.get_node("Visual/WeatherCap")as MeshInstance3D;var wb=w.mesh.get_aabb()
   ck(id+" inherited original transom trim hood explicit 13mm external overhang not new roof footprint",absf(wb.end.z-.013)<.00005,wb.end.z)
  metrics[id]["actual_cover"]=stat
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual native source roof shells, complete original corrected backing, paired real physical seams, actual reused clerestory. No live map, real construction, rooftop movement, optical/AAA.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 print("ROOF_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
