extends SceneTree
var checks={};var failed=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failed.append(k)
func proxy(n:Node3D,m:MeshInstance3D,l:int)->StaticBody3D:
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform;return b
func meshproxy(n:Node3D,m:Mesh,l:int):
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b)
func ray(x:float,z:float,y:float,l:int):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,y+.28,z),Vector3(x,y-.30,z),l);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func map(a:Dictionary,u:float,w:float,y:float)->Vector3:
 var p=Vector2(a.origin[0],a.origin[1])+Vector2(a.axis[0],a.axis[1])*u+Vector2(a.right[0],a.right[1])*w
 return Vector3(p.x,y,p.y)
func player(n:Node3D,p:Vector3):
 var b=load("res://player/relay_player.tscn").instantiate();b.local_input_enabled=false;n.add_child(b);b.position=p;return b
func step_to(b:CharacterBody3D,target:Vector3):
 var ticks=0;var grounded=0;var peak=0.;var px=b.position;var samples=[]
 for i in range(420):
  var q=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=q.length();var d=q.normalized()*minf(1.,dist*1.85) if dist>.012 else Vector2.ZERO
  b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1;peak=maxf(peak,absf(b.position.y-px.y));px=b.position
  if b.is_on_floor():grounded+=1
  if i%10==0:samples.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var err=Vector2(target.x-b.position.x,target.z-b.position.z).length();var h=absf(target.y-b.position.y)
 return {"target":va(target),"end":va(b.position),"ticks":ticks,"grounded":grounded,"horizontal_error":err,"height_error":h,"max_abs_vertical_per_tick_m":peak,"samples":samples,"pass":err<.035 and h<.025 and grounded>=ticks-6 and ticks<420}
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://stair-family-expected.json"));var s=load("res://PF_StairFamilyActualFloorFixture.tscn").instantiate();root.add_child(s);var metrics={}
 ck("actual unmodified original project player script and scene",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in range(1,4):
  var id="A-STAIR_LANDING-00"+str(i+1);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var d=group.get_node("Draft");var lower=group.get_node("LowerFloor");var upper=group.get_node("UpperFloor")
  ck(id+" actual original verified floor native instance and exact requested elevations",lower.scene_file_path.ends_with("PF_URB_HarecroftScoredScreed_002.tscn")and upper.scene_file_path==lower.scene_file_path and lower.position.is_equal_approx(v(a.floor_lower))and upper.position.is_equal_approx(v(a.floor_upper)))
  var m={};var proxybody=d.get_node("WalkProxy")as StaticBody3D;ck(id+" actual continuous walk proxy count and layer",proxybody.get_child_count()==g.colliders.size() and proxybody.collision_layer==1 and proxybody.collision_mask==0)
  for c in g.colliders:
   var n=proxybody.get_node(c.name)as CollisionShape3D
   if c.kind=="box":ck(id+" actual nominal landing box "+c.name,n.shape is BoxShape3D and n.shape.size.is_equal_approx(v(c.size))and n.position.is_equal_approx(v(c.center)))
   else:
    var ok=n.shape is ConvexPolygonShape3D and n.shape.margin==0. and n.shape.points.size()==c.points.size()
    if ok:
     for j in c.points.size():ok=ok and n.shape.points[j].is_equal_approx(v(c.points[j]))
    ck(id+" actual native conservative continuous incline "+c.name,ok)
  for role in g.roles:
   var mesh=d.get_node(role)as MeshInstance3D;var ar=mesh.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nr=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[role]
   if role in ["Near","Far"]:proxy(d,mesh,1024 if role=="Near"else 2048)
   if role=="Core":proxy(d,mesh,4096)
   var ok=vv.size()==uv.size()and vv.size()==nr.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var mm=0.
   for j in vv.size():
    var t=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nr[j].is_finite()and t.is_finite();mm=maxf(mm,absf(t.dot(nr[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+role+" actual native finite UV normals tangents",ok and ma>1e-12 and mu>1e-12 and mm<.003,{"triangles":int(ix.size()/3),"min_area":ma,"min_UV":mu,"max_dot":mm})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   var box=mesh.mesh.get_aabb();ck(id+" "+role+" actual written source envelope exact",box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006)
   var L=v(a.independent_bbox[0]);var H=v(a.independent_bbox[1])
   ck(id+" "+role+" independent predefined actual hard footprint",box.position.x>=L.x-.00003 and box.position.z>=L.z-.00003 and box.end.x<=H.x+.00003 and box.end.z<=H.z+.00003 and box.position.y>=L.y-.0015 and box.end.y<=H.y+.0015,{"min":va(box.position),"max":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   ck(id+" "+role+" actual original registered material",mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.resource_path.ends_with("MAT_Frame_Powder.tres"if role=="Rail"else"MAT_URB_Concrete_Cast_001.tres"))
   if role=="Rail":
    var sh=d.get_node("ActualRailCollision/Rail").shape as ConcavePolygonShape3D;ck(id+" actual modeled rail static shape exactly imported source, no invisible guard",sh.backface_collision and sh.get_faces()==mesh.mesh.get_faces())
   if role in ["Near","Far"]:ck(id+" "+role+" actual LOD threshold",mesh.visibility_range_end==7. if role=="Near"else mesh.visibility_range_begin==7.)
   m[role]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
  metrics[id]=m
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-STAIR_LANDING-00"+str(i+1);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var w=float(a.width);var X=float(i-1)*12.;var stat={}
  for t in ["Near","Far"]:
   var l=1024 if t=="Near"else 2048;var n=0;var deviations=[];var source=[]
   for j in a.flights.size():
    var f=a.flights[j]
    for k in range(int(f.count)):
     var y=float(f.height)+(k+1)*float(f.rise);var u=(float(k)+.5)*float(f.run);var p=map(f,u,w*.50,y);p.x+=X
     var h=ray(p.x,p.z,y,l);var yv=h.position.y if not h.is_empty()else -10.
     ck(id+" "+t+" actual distinct physical tread nominal rise "+str([j,k]),not h.is_empty()and absf(yv-y)<.003,yv);n+=1
     for frac in [.10,.30,.50,.70,.90]:
      var q=map(f,(k+frac)*float(f.run),w*.50,y);q.x+=X
      var v0=ray(q.x,q.z,y,l);var c=ray(q.x,q.z,y,1)
      var ok=not v0.is_empty()and not c.is_empty();var gap=absf(c.position.y-v0.position.y)*1000. if ok else 1000.;deviations.append(gap);source.append(v0.position.y if ok else -10.)
      ck(id+" "+t+" actual visible tread vs independent continuous walk approximation "+str([j,k,frac]),ok and gap<115.,gap)
   ck(id+" "+t+" independent intended tread inventory",n==[3,18,12][i-1])
   # Actual independent plan outside bounds, plus L-shape empty inner quadrant.
   var L=v(a.independent_bbox[0]);var H=v(a.independent_bbox[1])
   for q in [Vector2(L.x-.04,L.z+.22),Vector2(H.x+.04,L.z+.22),Vector2(L.x+.3,L.z-.04),Vector2(L.x+.3,H.z+.04)]:
    # Source only: existing original attached floor may occupy outside.
    var p=PhysicsRayQueryParameters3D.create(Vector3(q.x+X,H.y+.3,q.y),Vector3(q.x+X,L.y-.3,q.y),l|4096);p.hit_back_faces=true
    ck(id+" "+t+" independent outside extent no stair source "+str(q),root.world_3d.direct_space_state.intersect_ray(p).is_empty())
   if i==3:
    var q=PhysicsRayQueryParameters3D.create(Vector3(X+2.6,3.,-.7),Vector3(X+2.6,-.5,-.7),l|4096);q.hit_back_faces=true
    ck(id+" "+t+" real L plan unused inner quadrant stays empty",root.world_3d.direct_space_state.intersect_ray(q).is_empty())
   var samples=[]
   for xx in [w*.25,w*.5,w*.75]:
    for dz in [.499,.501]:
     var p=ray(X+xx,dz,0.,1);ck(id+" "+t+" exact native original lower floor seam "+str([xx,dz]),not p.is_empty()and absf(p.position.y)<.0005)
   if i<3:
    var end=float(a.independent_bbox[0][2])
    for xx in [w*.25,w*.5,w*.75]:
     for zz in [end-.001,end+.001]:
      var p=ray(X+xx,zz,float(a.total_rise),1);ck(id+" "+t+" exact native original upper floor seam "+str([xx,zz]),not p.is_empty()and absf(p.position.y-float(a.total_rise))<.0005)
   else:
    for zz in [-3.,-2.55,-2.10]:
     for xx in [3.999,4.001]:
      var p=ray(X+xx,zz,2.,1);ck(id+" "+t+" actual original upper orthogonal seam "+str([xx,zz]),not p.is_empty()and absf(p.position.y-2.)<.0005)
   for land in a.landings:
    var rect=land.rect;var px=X+(rect[0]+rect[2])/2.;var pz=(rect[1]+rect[3])/2.;var y=float(land.y)
    var p=ray(px,pz,y,l);var c=ray(px,pz,y,1)
    ck(id+" "+t+" actual landing physical grade and nominal collision "+str(land.rect),not p.is_empty()and not c.is_empty()and absf(p.position.y-y)<.003 and absf(c.position.y-y)<.0005)
   stat[t]={"actual_treads":n,"visual_vs_continuous_proxy_samples":deviations.size(),"max_abs_error_mm":deviations.max()}
  var path=[];var b=player(group,v(a.waypoints[0])+Vector3(0,.03,0));await physics_frame;await physics_frame
  for j in range(12):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
  for j in range(1,a.waypoints.size()):path.append(await step_to(b,v(a.waypoints[j])))
  for j in range(a.waypoints.size()-2,-1,-1):path.append(await step_to(b,v(a.waypoints[j])))
  ck(id+" exact original pedestrian controller climbs turns where applicable descends and returns",path.all(func(p):return p.pass),[path.map(func(p):return [p.pass,p.horizontal_error,p.height_error,p.grounded,p.ticks])])
  b.queue_free();await process_frame
  # Deliberate wrong approach: only direct actual visible stepped collision, no ramp. Original controller unchanged.
  var neg=Node3D.new();root.add_child(neg);neg.position=Vector3(X+60.,0,0);var floor=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn").instantiate();neg.add_child(floor);floor.position=v(a.floor_lower)
  var d=group.get_node("Draft");meshproxy(neg,d.get_node("Core").mesh,1);meshproxy(neg,d.get_node("Near").mesh,1)
  var p=player(neg,v(a.waypoints[0])+Vector3(0,.03,0));await physics_frame;await physics_frame
  for j in range(170):p.step_motion(1./60.,Vector2(0,1));await physics_frame
  ck(id+" deliberately wrong direct visual riser-only original pedestrian blocked",p.position.z>-.05 and p.position.y<.09,va(p.position))
  metrics[id]["actual_grade"]=stat;metrics[id]["actual_original_pedestrian_round_trip"]=path;metrics[id]["wrong_direct_riser_player_end"]=va(p.position)
  neg.queue_free();await process_frame
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual visible stepped native geometry, separate conservative pedestrian ramp, exact existing floor and actual pinned unmodified player controller detached route. No live game, real construction, multiplayer or optical AAA claim.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 print("STAIR_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
