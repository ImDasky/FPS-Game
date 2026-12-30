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
func front(x:float,y:float,l:int):return ray(Vector3(x,y,.15),Vector3(x,y,-.10),l)
func rear(x:float,y:float,l:int):return ray(Vector3(x,y,-.10),Vector3(x,y,.15),l)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func capsule(x:float,z:float,l:int):
 var s=CapsuleShape3D.new();s.radius=.30;s.height=1.70
 var p=PhysicsShapeQueryParameters3D.new();p.shape=s;p.transform=Transform3D(Basis.IDENTITY,Vector3(x,.90,z));p.collision_mask=l
 return not root.world_3d.direct_space_state.intersect_shape(p,8).is_empty()
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://special-door-family-expected.json"));var s=load("res://PF_SpecialDoorFamilyActualFrameFixture.tscn").instantiate();root.add_child(s);var metrics={};var raws={};var proxies={}
 for i in range(1,4):
  var id="A-DOOR-00"+str(i+3);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var frame=group.get_node("ExistingFrame");var d=group.get_node("Draft")
  ck(id+" exact original native frame unchanged",frame.scene_file_path.ends_with("PF_URB_Interior_Powder_Frame_002.tscn") and frame.position==Vector3.ZERO)
  for t in ["Near","Far"]:proxy(frame,frame.get_node(t+"/Frame"),1024 if t=="Near"else 2048)
  var body=d.get_node("ActualStaticCollision")as StaticBody3D;ck(id+" actual separate static collision exact intended component count",body.get_child_count()==2 and body.collision_layer==1 and body.collision_mask==0);body.collision_layer=65536
  var mm={};var raw={"Near":{},"Far":{}};var pr={}
  for k in g.roles:
   var mesh=d.get_node(k)as MeshInstance3D;var a0=mesh.mesh.surface_get_arrays(0);var vv=a0[Mesh.ARRAY_VERTEX];var uv=a0[Mesh.ARRAY_TEX_UV];var nr=a0[Mesh.ARRAY_NORMAL];var tan=a0[Mesh.ARRAY_TANGENT];var ix=a0[Mesh.ARRAY_INDEX];var rec=g.roles[k]
   var isbody="Body"in k;var tier="Near"if k.begins_with("Near")else"Far"
   if isbody:pr[k]=proxy(d,mesh,4096 if tier=="Near"else 8192)
   if k=="Glass":pr[k]=proxy(d,mesh,16384)
   if k=="Gaskets":pr[k]=proxy(d,mesh,32768)
   if k=="Slats":pr[k]=proxy(d,mesh,131072)
   var ok=vv.size()==uv.size()and vv.size()==nr.size()and tan.size()==vv.size()*4 and ix.size()/3==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var q=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nr[j].is_finite()and q.is_finite();md=maxf(md,absf(q.dot(nr[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+k+" actual source mesh UV normals tangent",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_UV":mu,"max_dot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   var box=mesh.mesh.get_aabb()
   ck(id+" "+k+" actual source envelope exact",box.position.distance_to(lo)<.00005 and box.end.distance_to(hi)<.00005)
   # Independent hard receiver bound. Decorative handles extend depth only; leaf and all inserts remain within exact closed socket.
   if "Pull"in k:
    ck(id+" "+k+" decorative pull extent in physical door opening",box.position.x>.0114 and box.end.x<1.2366 and box.position.y>.0059 and box.end.y<2.2121 and box.position.z>-.04 and box.end.z<.095)
   else:
    ck(id+" "+k+" independent hard leaf envelope",box.position.x>=.01145 and box.end.x<=1.23655 and box.position.y>=.00595 and box.end.y<=2.21205 and box.position.z>=.00627 and box.end.z<=.05137,{"lo":va(box.position),"hi":va(box.end)})
   if isbody:
    ck(id+" "+k+" exact prior native door body depth and height",absf(box.position.z-.00632)<.00004 and absf(box.end.z-.05132)<.00004 and absf(box.position.y-.006)<.00004 and absf(box.end.y-2.212)<.00004)
    raw[tier][k]={"vertices":Array(vv).map(func(q):return va(q)),"indices":Array(ix)}
   var mat=mesh.material_override as StandardMaterial3D
   var mp="res://MAT_URB_Zinc_Weathered_001.tres" if "Pull"in k else ("res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres" if k=="Glass"else("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres" if k=="Gaskets"else("res://assets/map001/architecture/A-INT-008/Briarwell/MAT_URB_BriarwellWood092Varnish_008.tres" if i==2 else"res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres")))
   ck(id+" "+k+" actual original shared material refs",mat.resource_path==mp and (k in ["Glass","Gaskets"]or(mat.albedo_texture and mat.normal_texture and mat.roughness_texture)))
   if k=="Glass":ck(id+" inherited actual transparent held optics and six mm physical body",mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and absf(mat.albedo_color.a-.16)<.00001 and absf(box.size.z-.006)<.00004)
   if k in g.collision_outputs:
    var sh=body.get_node(k).shape as ConcavePolygonShape3D;ck(id+" "+k+" exact actual native source-face collider",sh.backface_collision and sh.get_faces()==mesh.mesh.get_faces() and sh.resource_path.ends_with(g.collision_outputs[k]))
   if k.begins_with("Near")or k.begins_with("Far"):ck(id+" "+k+" actual shared LOD switch",mesh.visibility_range_end==9. if tier=="Near"else mesh.visibility_range_begin==9.)
   mm[k]={"triangles":int(ix.size()/3),"native_vertices":vv.size()};metrics[id]=mm
  raws[id]=raw;proxies[id]=pr
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-DOOR-00"+str(i+3);var g=exp[id];var d=s.get_node("Test"+str(i)+"/Draft");var x=float(i-1)*3.;var stat={}
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near"else 2048;var bl=4096 if tier=="Near"else 8192
   var gaps=[];var topg=[]
   for y in [.15,.315,.7,1.1,1.5,1.895,2.1]:
    for z in [.010,.023,.040,.048]:
     var origL=ray(Vector3(x+.024,y,z),Vector3(x-.06,y,z),ol);var origR=ray(Vector3(x+1.224,y,z),Vector3(x+1.30,y,z),ol)
     var L=ray(Vector3(x-.06,y,z),Vector3(x+.08,y,z),bl);var R=ray(Vector3(x+1.30,y,z),Vector3(x+1.16,y,z),bl)
     var ok=not origL.is_empty()and not origR.is_empty()and not L.is_empty()and not R.is_empty()
     var gl=(L.position.x-origL.position.x)*1000. if ok else -1.;var gr=(origR.position.x-R.position.x)*1000. if ok else -1.;gaps.append(gl);gaps.append(gr)
     ck(id+" "+tier+" exact measured original straight jamb and independent leaf clearance "+str([y,z]),ok and absf(gl-3.8)<.06 and absf(gr-3.8)<.06,[gl,gr])
   for z in [.010,.023,.040,.048]:
    for xx in [.12,.32,.88,1.12]:
     var orig=ray(Vector3(x+xx,1.5,z),Vector3(x+xx,2.3,z),ol);var leaf=ray(Vector3(x+xx,2.3,z),Vector3(x+xx,2.1,z),bl)
     var gap=(orig.position.y-leaf.position.y)*1000. if not orig.is_empty()and not leaf.is_empty()else -1.;topg.append(gap)
     ck(id+" "+tier+" exact straight head reveal "+str([xx,z]),absf(gap-4.3)<.06,gap)
   for y in [.15,.7,1.1,1.895,2.1]:
    var z=.051;var orig=ray(Vector3(x+1.224,y,z),Vector3(x+1.3,y,z),ol);var leaf=ray(Vector3(x+1.3,y,z),Vector3(x+1.16,y,z),bl)
    var gap=(orig.position.x-leaf.position.x)*1000. if not orig.is_empty()and not leaf.is_empty()else -1.
    var target=.0115+(.0022-(.0022-.0009)*.00032/.00044 if tier=="Near"else .0022-.0022*.00032/.0018)
    ck(id+" "+tier+" actual curved original lip and physical arris clearance "+str(y),absf(gap-(target-.0085)*1000.)<.06,gap)
   for y in [-.015,2.23]:
    for xx in [.2,.6,1.0]:ck(id+" "+tier+" strict outside body height negative "+str([xx,y]),front(x+xx,y,bl|16384|131072|65536).is_empty())
   for xx in [-.015,1.265]:
    ck(id+" "+tier+" strict outside body width negative "+str(xx),front(x+xx,.9,bl|16384|131072|65536).is_empty())
   if i==1:
    for xx in [.25,.45,.624,.85,1.0]:
     for yy in [1.36,1.5,1.75,1.92]:
      ck(id+" "+tier+" actual true upper body aperture "+str([xx,yy]),front(x+xx,yy,bl).is_empty())
      var a=front(x+xx,yy,16384);var b=rear(x+xx,yy,16384);var c=front(x+xx,yy,65536)
      var ok=not a.is_empty()and not b.is_empty()and not c.is_empty()
      ck(id+" "+tier+" separate physical 6mm glass and actual native collision "+str([xx,yy]),ok and absf(a.position.z-b.position.z-.006)<.00005 and a.position.distance_to(c.position)<.00005)
    for side in ["left","right","bottom","top"]:
     var xx=.624;var yy=1.65
     if side=="left":xx=.160
     if side=="right":xx=1.088
     if side=="bottom":yy=1.260
     if side=="top":yy=2.030
     var a=rear(x+xx,yy,16384);var b=ray(Vector3(x+xx,yy,.028),Vector3(x+xx,yy,-.08),32768)
     var c=front(x+xx,yy,16384);var e=ray(Vector3(x+xx,yy,.028),Vector3(x+xx,yy,.12),32768)
     var ok=not a.is_empty()and not b.is_empty()and not c.is_empty()and not e.is_empty()
     ck(id+" "+tier+" real separate double glass gaskets seat "+side,ok and absf(a.position.z-b.position.z)<.00005 and absf(c.position.z-e.position.z)<.00005)
    for side in [-1,1]:
     var z=.0288;var start=x+.624;var orig=ray(Vector3(start,1.65,z),Vector3(x+(.05 if side<0 else 1.20),1.65,z),bl)
     var pan=ray(Vector3(x+(.05 if side<0 else 1.20),1.65,z),Vector3(start,1.65,z),16384)
     var gap=(pan.position.x-orig.position.x)*side*-1000. if not orig.is_empty()and not pan.is_empty()else -1.
     ck(id+" "+tier+" actual glass no body intersection side "+str(side),absf(gap-5.)<.09,gap)
   elif i==2:
    for yy in [.13,.4,.8,1.1,1.5,1.9,2.1]:
     var L=ray(Vector3(x+.624,yy,.028),Vector3(x+.5,yy,.028),bl);var R=ray(Vector3(x+.624,yy,.028),Vector3(x+.75,yy,.028),bl)
     var gap=(R.position.x-L.position.x)*1000. if not L.is_empty()and not R.is_empty()else -1.
     ck(id+" "+tier+" independent physical three-mm center seam "+str(yy),absf(gap-3.)<.06,gap)
     ck(id+" "+tier+" actual open seam no invisible body collider "+str(yy),front(x+.624,yy,bl|65536).is_empty())
    for xx in [.3,.9]:
     ck(id+" "+tier+" separate actual two leaf bodies present "+str(xx),not front(x+xx,1.,bl).is_empty()and not front(x+xx,1.,65536).is_empty())
   else:
    for j in range(8):
     var y=.27+j*.085
     for xx in [.25,.5,.8,1.0]:
      ck(id+" "+tier+" actual distinct slat source/collision and independently open cutout "+str([j,xx]),front(x+xx,y,bl).is_empty()and not front(x+xx,y,131072).is_empty()and not front(x+xx,y,65536).is_empty())
      if j<7:ck(id+" "+tier+" real physical gap between adjacent slats no invisible pane "+str([j,xx]),front(x+xx,y+.0425,bl|131072|65536).is_empty())
   stat[tier]={"actual_jamb_min_max_mm":[gaps.min(),gaps.max()],"actual_head_min_max_mm":[topg.min(),topg.max()]}
  ck(id+" original frame-only static capsule remains clear",not capsule(x+.624,.02882,1))
  ck(id+" detached actual static door body blocks center capsule",capsule(x+.624,.02882,65536))
  var op=d.position;d.position.x+=.008;await physics_frame;await physics_frame
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near"else 2048;var bl=4096 if tier=="Near"else 8192
   var O=ray(Vector3(x+1.224,1.1,.028),Vector3(x+1.3,1.1,.028),ol);var D=ray(Vector3(x+1.3,1.1,.028),Vector3(x+1.16,1.1,.028),bl)
   var gap=(O.position.x-D.position.x)*1000. if not O.is_empty()and not D.is_empty()else 1.
   ck(id+" "+tier+" deliberately wrong +8mm original jamb interference",absf(gap+4.2)<.06,gap)
  d.position=op;await physics_frame;await physics_frame
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near"else 2048;var bl=4096 if tier=="Near"else 8192
   var O=ray(Vector3(x+1.224,1.1,.028),Vector3(x+1.3,1.1,.028),ol);var D=ray(Vector3(x+1.3,1.1,.028),Vector3(x+1.16,1.1,.028),bl)
   var gap=(O.position.x-D.position.x)*1000. if not O.is_empty()and not D.is_empty()else -1.
   ck(id+" "+tier+" restored actual original straight clearance",absf(gap-3.8)<.06,gap)
  metrics[id]["actual_interface"]=stat
 var out=OS.get_cmdline_user_args();var f=FileAccess.open(out[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual native static distinct special door source/collision and detached exact original frame. No functional door/live route; visual optics and AAA held.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 if out.size()>1:var q=FileAccess.open(out[1],FileAccess.WRITE);q.store_string(JSON.stringify(raws));q.close()
 print("SPECIAL_DOOR_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
