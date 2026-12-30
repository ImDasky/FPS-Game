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
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func player(n:Node3D,p:Vector3):
 var b=load("res://player/relay_player.tscn").instantiate();b.local_input_enabled=false;n.add_child(b);b.position=p;return b
func step_to(b:CharacterBody3D,target:Vector3):
 var ticks=0;var ground=0;var sample=[]
 for i in range(350):
  var q=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=q.length();var d=q.normalized()*minf(1.,dist*1.85)if dist>.012 else Vector2.ZERO
  b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1
  if b.is_on_floor():ground+=1
  if i%10==0:sample.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var e=Vector2(target.x-b.position.x,target.z-b.position.z).length();var h=absf(target.y-b.position.y)
 return {"target":va(target),"end":va(b.position),"ticks":ticks,"grounded":ground,"horizontal_error":e,"height_error":h,"pass":e<.035 and h<.025 and ground>=ticks-8 and ticks<350,"route_samples":sample}
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://stair-completion-expected.json"));var scene=load("res://PF_StairCompletionActualFixture.tscn").instantiate();root.add_child(scene);var metrics={}
 ck("actual exact original unmodified player",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in [1,2]:
  var id="A-STAIR_LANDING-00"+str(i+4);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var d=group.get_node("Draft");var stats={}
  for fk in ["OriginalUpperFloor","OriginalLowerFloor"]:
   var f=group.get_node(fk);ck(id+" "+fk+" exact original floor source",FileAccess.get_sha256(f.scene_file_path)=="892864dad8dce7afe82b128fcd7f6aa3852fea2bb9faeb8284bd6ba67b16e165")
   for t in ["Near","Far"]:proxy(f,f.get_node(t),1024 if t=="Near"else 2048)
   for k in ["ActualSlab","JointFill"]:proxy(f,f.get_node(k),4096)
  if i==2:
   var old=group.get_node("OriginalStair");ck(id+" exact original Bramwell source",FileAccess.get_sha256(old.scene_file_path)=="116052670e7b32faac37c7a5bc4fc5d2d7d2b6daa5085157452a564dffb437f3")
   for t in ["Near","Far"]:proxy(old,old.get_node(t),8192 if t=="Near"else 16384)
   proxy(old,old.get_node("Core"),32768)
  var wp=d.get_node("WalkProxy")as StaticBody3D;ck(id+" actual nominal walking proxy count/layer",wp.get_child_count()==g.colliders.size()and wp.collision_layer==1 and wp.collision_mask==0)
  for rec in g.colliders:
   var sh=wp.get_node(rec.name)
   if rec.kind=="box":ck(id+" exact original intended box walk role "+rec.name,sh.shape is BoxShape3D and sh.shape.size.is_equal_approx(v(rec.size))and sh.position.is_equal_approx(v(rec.center)))
   else:
    var ok=sh.shape is ConvexPolygonShape3D and sh.shape.margin==0. and sh.shape.points.size()==rec.points.size()
    if ok:
     for j in rec.points.size():ok=ok and sh.shape.points[j].is_equal_approx(v(rec.points[j]))
    ck(id+" actual exact nominal incline shape "+rec.name,ok)
  for k in g.roles:
   var m=d.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[k]
   var l={"Treads":65536,"Landings":131072,"Strings":262144,"Rail":524288,"Near":65536,"Far":131072,"Underside":262144}[k];proxy(d,m,l)
   var ok=vv.size()==uv.size()and vv.size()==nn.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var p=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nn[j].is_finite()and p.is_finite();md=maxf(md,absf(p.dot(nn[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+k+" actual native source UV/normal/tangent arrays",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"maxdot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   var box=m.mesh.get_aabb();var want=box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006
   if i==1:want=want and box.position.x>=-.00002 and box.end.x<=1.50002 and box.position.z>=-2.65002 and box.end.z<=.50002 and box.position.y>=-.18002 and box.end.y<=2.02002
   else:want=want and box.position.x>=-.00002 and box.end.x<=2.00002 and box.position.z>=-.00002 and box.end.z<=2.00002 and box.position.y>=-.23002 and box.end.y<=1.02002
   ck(id+" "+k+" actual source and independent physical envelope",want,[va(box.position),va(box.end)])
   var mat=m.material_override as StandardMaterial3D;var name={"cast":"MAT_URB_Concrete_Cast_001.tres","coat":"MAT_Frame_Powder.tres","metal":"MAT_URB_Zinc_Weathered_001.tres"}[rec.material];ck(id+" "+k+" actual exact original PBR material",mat.resource_path.ends_with(name)and mat.albedo_texture and mat.normal_texture and mat.roughness_texture)
   if k in ["Near","Far"]:ck(id+" "+k+" actual LOD range",m.visibility_range_end==7. if k=="Near"else m.visibility_range_begin==7.)
   if k=="Rail":
    var sh=d.get_node("ActualRailCollision/Rail").shape as ConcavePolygonShape3D;ck(id+" actual source independent railing collider",sh.backface_collision and sh.get_faces()==m.mesh.get_faces())
   stats[k]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
  metrics[id]=stats
 await physics_frame;await physics_frame
 # Actual metal stair, visible open risers distinct from intentional original-player nominal approximation.
 var diffs=[];var treads=[];var feet=[]
 for i in range(6):
  var h=(i+1)/6.
  for t in [.02,.12,.3,.5,.7,.88,.98]:
   var u=(i+t)*.29;var q=ray(Vector3(.75,h+.08,-u),Vector3(.75,h-.11,-u),65536);var b=ray(Vector3(.75,h+.12,-u),Vector3(.75,h-.14,-u),1)
   var ok=not q.is_empty()and not b.is_empty();var dh=(b.position.y-q.position.y)*1000. if ok else INF;var y=q.position.y if ok else -1.;diffs.append(dh);treads.append(y)
   ck("A005 actual separate tread top height "+str([i,t]),ok and absf(y-h)<.003,y)
   ck("A005 actual continuous nominal walk proxy vs physical tread measured bound "+str([i,t]),ok and absf(dh)<85.,dh)
  if i>0:
   var u=i*.29;var yy=i/6.+.073
   ck("A005 actual open riser void physical source not filled "+str(i),ray(Vector3(.75,yy,-u+.045),Vector3(.75,yy,-u-.045),65536|262144).is_empty())
 for x in [.10,.25,.45,.65,.85,1.05,1.25,1.40]:
  for t in ["Near","Far"]:
   var l=(1024 if t=="Near"else 2048)|4096
   for ends in [[.499,.501,0.,.5],[-2.649,-2.651,1.,-2.65]]:
    var q=ray(Vector3(x,float(ends[2])+.03,ends[0]),Vector3(x,float(ends[2])-.10,ends[0]),131072);var f=ray(Vector3(x,float(ends[2])+.03,ends[1]),Vector3(x,float(ends[2])-.10,ends[1]),l);var ok=not q.is_empty()and not f.is_empty();var dy=(q.position.y-f.position.y)*1000. if ok else -10.
    ck("A005 "+t+" actual true existing floor landing lip "+str([x,ends[3]]),ok and absf(dy)<.15,dy)
 for side in [.045,1.455]:
  for i in [0,2,4,5]:
   var z=-(i+.5)*.29;var h=(i+1)/6.;var q=ray(Vector3(side,h+.05,z),Vector3(side,h-.05,z),65536);var f=ray(Vector3(side,h-.035,z),Vector3(side,h+.05,z),524288);var ok=not q.is_empty()and not f.is_empty();var e=(q.position.y-f.position.y)*1000. if ok else -10.;feet.append(e)
   ck("A005 actual native decorative rail foot physically embedded in metal tread "+str([side,i]),ok and e>.05 and e<2.5,e)
 metrics["A-STAIR_LANDING-005"]["actual_proxy_minus_visible_tread_mm_minmax"]=[diffs.min(),diffs.max()];metrics["A-STAIR_LANDING-005"]["actual_rail_foot_embed_mm_minmax"]=[feet.min(),feet.max()]
 # Actual old stair upper lip (known existing mixed-source mismatch) and true new platform.
 var X=10.;var mix=[]
 for t0 in ["Near","Far"]:
  for t1 in ["Near","Far"]:
   var stair=(8192 if t0=="Near"else 16384)|32768;var new=65536 if t1=="Near"else 131072
   for xx in [.10,.25,.45,.65,.85,1.05,1.25,1.40]:
    var q=ray(Vector3(X+xx,3.03,-5.999),Vector3(X+xx,2.9,-5.999),stair);var f=ray(Vector3(X+xx,3.03,-6.001),Vector3(X+xx,2.9,-6.001),new);var ok=not q.is_empty()and not f.is_empty();var dy=(f.position.y-q.position.y)*1000. if ok else -10.;mix.append(dy)
    var a0=ray(Vector3(X+xx,2.95,-6.08),Vector3(X+xx,2.95,-5.92),stair);var b0=ray(Vector3(X+xx,2.95,-5.92),Vector3(X+xx,2.95,-6.08),new)
    ck("A006 "+t0+"/"+t1+" actual mixed old stair visible lip frozen .35mm "+str(xx),ok and absf(dy)<.35,dy)
    ck("A006 "+t0+"/"+t1+" actual old stair and landing end butt "+str(xx),not a0.is_empty()and not b0.is_empty()and absf(a0.position.z-b0.position.z)<.0001)
 for t in ["Near","Far"]:
  var l=(1024 if t=="Near"else 2048)|4096;var n=65536 if t=="Near"else 131072
  for x in [-.10,.10,.3,.5,.7,.9,1.1,1.3,1.5,1.6]:
   var a0=ray(Vector3(X+x,3.03,-8.001),Vector3(X+x,2.9,-8.001),l);var b0=ray(Vector3(X+x,3.03,-7.999),Vector3(X+x,2.9,-7.999),n);var ok=not a0.is_empty()and not b0.is_empty();var dy=(b0.position.y-a0.position.y)*1000. if ok else -10.
   ck("A006 "+t+" actual upper floor physical depressed rim "+str(x),ok and absf(dy)<.15,dy)
  for x in [.10,.5,.75,1.0,1.4]:
   ck("A006 "+t+" actual open narrowed rear stair interface "+str(x),ray(Vector3(X+x,3.5,-5.90),Vector3(X+x,3.5,-6.1),524288).is_empty())
  for x in [-.13,1.63]:
   ck("A006 "+t+" actual physical short return rail on outer wing "+str(x),not ray(Vector3(X+x,3.97,-5.9),Vector3(X+x,3.97,-6.2),524288).is_empty())
 metrics["A-STAIR_LANDING-006"]["actual_mixed_old_stair_lip_delta_mm_minmax"]=[mix.min(),mix.max()]
 # Real unchanged controller, detached actual closed/open source and nominal collision roles.
 for i in [1,2]:
  var id="A-STAIR_LANDING-00"+str(i+4);var group=scene.get_node("Test"+str(i));var b=player(group,Vector3(.75,.03,1.35));await physics_frame;await physics_frame
  for j in range(10):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var target=Vector3(.75,1.,-3.5)if i==1 else Vector3(.75,3.,-8.8);var p1=await step_to(b,target);var p2=await step_to(b,Vector3(.75,0,1.35))
  ck(id+" actual original controller ascent onto existing original upper floor",p1.pass,[p1.grounded,p1.ticks,p1.height_error,p1.horizontal_error]);ck(id+" actual original controller reverse descent",p2.pass,[p2.grounded,p2.ticks,p2.height_error,p2.horizontal_error]);metrics[id]["actual_original_controller_round_trip"]=[p1,p2]
  b.queue_free();await process_frame
 # Deliberately wrong actual visible direct tread-shape collision on metal stair, never active source.
 var g=scene.get_node("Test1");var d=g.get_node("Draft");var wp=d.get_node("WalkProxy")as StaticBody3D;wp.collision_layer=0;var wrong=[]
 for k in ["Treads","Landings"]:wrong.append(proxy(d,d.get_node(k),1))
 await physics_frame;await physics_frame
 var p=player(g,Vector3(.75,.03,1.35));await physics_frame;await physics_frame
 for j in range(120):p.step_motion(1./60.,Vector2(0,1));await physics_frame
 ck("A005 wrong direct visible open tread collision blocks actual original controller or cannot reach upper",p.position.z>-.8 or p.position.y<.1,va(p.position));p.queue_free()
 for n in wrong:n.queue_free()
 wp.collision_layer=1;await process_frame
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual native detached source art, original gameplay controller and separate physical profile/nominal collider. No real stair/guard safety, live map or native optics.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close();print("STAIR_COMPLETION_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
