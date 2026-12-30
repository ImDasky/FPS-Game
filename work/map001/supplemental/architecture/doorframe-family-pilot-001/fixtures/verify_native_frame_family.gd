extends SceneTree
var checks={};var failed=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failed.append(k)
func proxy(n:Node3D,m:MeshInstance3D,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,l:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func player(n:Node3D,p:Vector3):
 var b=load("res://player/relay_player.tscn").instantiate();b.local_input_enabled=false;n.add_child(b);b.position=p;return b
func step_to(b:CharacterBody3D,target:Vector3):
 var ticks=0;var grounded=0;var sample=[]
 for i in range(240):
  var q=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=q.length();var d=q.normalized()*minf(1.,dist*1.85)if dist>.012 else Vector2.ZERO
  b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1
  if b.is_on_floor():grounded+=1
  if i%10==0:sample.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var e=Vector2(target.x-b.position.x,target.z-b.position.z).length();var h=absf(target.y-b.position.y)
 return {"target":va(target),"end":va(b.position),"ticks":ticks,"grounded":grounded,"horizontal_error":e,"height_error":h,"pass":e<.035 and h<.025 and grounded>=ticks-6 and ticks<240,"route_samples":sample}
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://doorframe-family-expected.json"));var s=load("res://PF_DoorFrameActualFamilyReceiver.tscn").instantiate();root.add_child(s);var metrics={}
 ck("original player unchanged",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in range(1,4):
  var id="A-DOOR_FRAME-00"+str(i+2);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var old=group.get_node("OriginalReceiver");var d=group.get_node("DraftFrame")
  ck(id+" exact receiver source and datum",FileAccess.get_sha256(old.scene_file_path)==a.receiver_sha and d.position.is_equal_approx(Vector3(a.door_x,0,a.door_z)))
  old.get_node("OriginalOpenDoorCasing").free()
  for k in ["Near","Far","Rear"]:
   proxy(old,old.get_node(k),1024 if k=="Near"else(2048 if k=="Far"else 4096))
  var body=d.get_node("ActualShapeCollision")as StaticBody3D
  ck(id+" actual collision count, layer and mask",body.get_child_count()==g.collision_outputs.size()and body.collision_layer==1 and body.collision_mask==0)
  var stats={}
  for k in g.roles:
   var m=d.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[k]
   var l=8192 if k=="Near"else(16384 if k=="Far"else(32768 if k=="Backing"else(65536 if k=="Pane"else 131072)));proxy(d,m,l)
   var ok=vv.size()==uv.size()and vv.size()==nn.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var p=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nn[j].is_finite()and p.is_finite();md=maxf(md,absf(p.dot(nn[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+k+" actual native indexed geometry/UV/normals/tangent",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"maxdot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   var box=m.mesh.get_aabb();ck(id+" "+k+" exact source/native bounds and independent authored envelope",box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006 and box.position.x>=float(a.bounds[0][0])-.00002 and box.end.x<=float(a.bounds[1][0])+.00002 and box.position.y>=-.00002 and box.end.y<=float(a.bounds[1][1])+.00002 and box.position.z>=float(a.bounds[0][2])-.00002 and box.end.z<=float(a.bounds[1][2])+.00002,[va(box.position),va(box.end)])
   var mat=m.material_override as StandardMaterial3D
   var want={"wood":"MAT_URB_BriarwellWood092Varnish_008.tres","stone":"MAT_URB_Stone_Plinth_001.tres","cast":"MAT_URB_Concrete_Cast_001.tres","coat":"MAT_Frame_Powder.tres","rubber":"MAT_Frame_Buffer.tres","glass":"MAT_URB_SeatedCommercialGlass_006.tres"}[rec.material]
   ck(id+" "+k+" exact original material role",mat.resource_path.ends_with(want)and (bool(mat.albedo_texture and mat.normal_texture and mat.roughness_texture)if rec.material in ["wood","stone","cast","coat"]else true))
   if k in g.collision_outputs:
    var sh=body.get_node(k).shape as ConcavePolygonShape3D;ck(id+" "+k+" actual native collision exact imported faces",sh.backface_collision and sh.get_faces()==m.mesh.get_faces())
   if k in ["Near","Far"]:ck(id+" "+k+" LOD ranges",m.visibility_range_end==12. if k=="Near"else m.visibility_range_begin==12.)
   stats[k]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
  metrics[id]=stats
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-DOOR_FRAME-00"+str(i+2);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var d=group.get_node("DraftFrame");var x=16.*(i-1)+float(a.door_x);var z=float(a.door_z);var center=float(a.portal_x);var fit={}
  for t in ["Near","Far"]:
   var wall=1024 if t=="Near"else 2048;var layer=8192 if t=="Near"else 16384;var l=layer|(32768 if a.kind=="stone"else 0);var gaps=[]
   for y in [.15,.52,1.1,1.7,2.12]:
    for zz in [.025,.065,.10,.145]:
     var wl=ray(Vector3(x+.624,y,z+zz),Vector3(x-.10,y,z+zz),wall);var wr=ray(Vector3(x+.624,y,z+zz),Vector3(x+1.348,y,z+zz),wall)
     var fl=ray(Vector3(x-.06,y,z+zz),Vector3(x+.10,y,z+zz),l);var fr=ray(Vector3(x+1.308,y,z+zz),Vector3(x+1.148,y,z+zz),l)
     var ok=not wl.is_empty()and not wr.is_empty()and not fl.is_empty()and not fr.is_empty();var b1=(wl.position.x-fl.position.x)*1000. if ok else INF;var b2=(fr.position.x-wr.position.x)*1000. if ok else INF
     gaps.append(b1);gaps.append(b2)
     ck(id+" "+t+" actual side mount embed 0.25mm nominal "+str([y,zz]),ok and b1>.05 and b1<.50 and b2>.05 and b2<.50,[b1,b2])
   for xx in [.43,.62,.83,1.05]:
    for zz in [.025,.065,.10,.145]:
     var w=ray(Vector3(x+xx,2.1,z+zz),Vector3(x+xx,2.34,z+zz),wall);var f=ray(Vector3(x+xx,2.30,z+zz),Vector3(x+xx,2.1,z+zz),l);var ok=not w.is_empty()and not f.is_empty();var b=(f.position.y-w.position.y)*1000. if ok else INF
     gaps.append(b);ck(id+" "+t+" actual head seal at real receiver "+str([xx,zz]),ok and b>.05 and b<.50,b)
   for xx in [center-.32,center,center+.32]:
    for y in [.12,.35,.7,1.25,1.7,2.08]:
     ck(id+" "+t+" actual clear route across source and collision "+str([xx,y]),ray(Vector3(x+xx,y,.65),Vector3(x+xx,y,-.60),l|65536|131072|1).is_empty())
   var p=ray(Vector3(x-.020,1.2,z+.30),Vector3(x-.020,1.2,z+.15),layer)
   ck(id+" "+t+" genuine projected casing beyond receiver front",not p.is_empty()and p.position.z-z>.155,null if p.is_empty()else p.position.z-z)
   fit[t]={"actual_mount_embed_mm_minmax":[gaps.min(),gaps.max()]}
   if a.kind=="stone":
    for yy in [.43,.91,1.39,1.86]:
     var joint=ray(Vector3(x+.012,yy,z+.30),Vector3(x+.012,yy,z+.12),l)
     var solid=ray(Vector3(x+.012,yy+.025,z+.30),Vector3(x+.012,yy+.025,z+.12),l)
     ck(id+" "+t+" actual recessed stone course joint "+str(yy),not joint.is_empty()and not solid.is_empty()and solid.position.z-joint.position.z>.045,[null if joint.is_empty()else joint.position.z-z,null if solid.is_empty()else solid.position.z-z])
   if a.kind=="sidelight":
    for yy in [.40,.85,1.3,1.8,2.10]:
     var pane=ray(Vector3(x+.15,yy,z+.3),Vector3(x+.15,yy,z),65536);var back=ray(Vector3(x+.15,yy,z),Vector3(x+.15,yy,z+.3),65536)
     ck(id+" "+t+" exact physical 6mm fixed glass thickness "+str(yy),not pane.is_empty()and not back.is_empty()and absf(pane.position.z-back.position.z-.006)<.00005)
     ck(id+" "+t+" actual fixed glass has independent native collision "+str(yy),not ray(Vector3(x+.15,yy,z+.3),Vector3(x+.15,yy,z),1).is_empty())
    ck(id+" "+t+" real opaque kick panel distinct lower portion",not ray(Vector3(x+.15,.18,z+.3),Vector3(x+.15,.18,z),layer).is_empty())
    ck(id+" "+t+" actual dimensional fixed mullion",not ray(Vector3(x+.31,1.2,z+.3),Vector3(x+.31,1.2,z),layer).is_empty())
  var b=player(group,Vector3(float(a.door_x)+center,.03,1.35));await physics_frame;await physics_frame
  for j in range(10):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var p1=await step_to(b,Vector3(float(a.door_x)+center,0,-1.25));var p2=await step_to(b,Vector3(float(a.door_x)+center,0,1.35))
  ck(id+" actual original unchanged pedestrian controller enters/exits detached open doorway",p1.pass and p2.pass,[p1.pass,p2.pass,p1.grounded,p2.grounded])
  b.queue_free();await process_frame
  if a.kind=="sidelight":
   var neg=player(group,Vector3(float(a.door_x)+.15,.03,1.35));await physics_frame;await physics_frame
   for j in range(110):neg.step_motion(1./60.,Vector2(0,1));await physics_frame
   ck(id+" fixed sidelight is not a false walk-through opening",neg.position.z>z+.24,va(neg.position));neg.queue_free();await process_frame
  else:
   var neg=load("res://assets/map001/architecture/A-DOOR-001/WrenfordVeneerLeaf/PF_URB_WrenfordVeneerLeaf_001.tscn").instantiate();group.add_child(neg);neg.position=Vector3(a.door_x,0,a.door_z)
   var p=player(group,Vector3(float(a.door_x)+center,.03,1.35));await physics_frame;await physics_frame
   for j in range(110):p.step_motion(1./60.,Vector2(0,1));await physics_frame
   ck(id+" wrong original known closed leaf blocks passage",p.position.z>z+.24,va(p.position));p.queue_free();neg.queue_free();await process_frame;await physics_frame
  var o=d.position;d.position.x+=.020;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var l=(8192 if t=="Near"else 16384)|(32768 if a.kind=="stone"else 0)
   var h=ray(Vector3(x-.06,1.1,z+.10),Vector3(x+.08,1.1,z+.10),l)
   ck(id+" "+t+" deliberate 20mm mount shift opens physical side seam",not h.is_empty()and h.position.x-x>.019,null if h.is_empty()else h.position.x-x)
  d.position=o;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var l=(8192 if t=="Near"else 16384)|(32768 if a.kind=="stone"else 0)
   var h=ray(Vector3(x-.06,1.1,z+.10),Vector3(x+.08,1.1,z+.10),l)
   ck(id+" "+t+" restored actual source mount seam",not h.is_empty()and absf(h.position.x-x+.00025)<.00005,{"actual":null if h.is_empty()else h.position.x-x,"draft_position":va(d.position),"original_position":va(o)})
  metrics[id]["fit"]=fit;metrics[id]["actual_controller_round_trip"]=[p1,p2]
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual isolated original storefront receiver and original pedestrian movement. Native physical source/geometry/collision checks, not live map or optics/AAA.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 print("DOOR_FRAME_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
