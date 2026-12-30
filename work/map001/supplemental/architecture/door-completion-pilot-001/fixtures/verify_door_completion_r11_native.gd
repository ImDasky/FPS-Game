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
 var ticks=0;var ground=0;var sample=[]
 for i in range(240):
  var q=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=q.length();var d=q.normalized()*minf(1.,dist*1.85)if dist>.012 else Vector2.ZERO
  b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1
  if b.is_on_floor():ground+=1
  if i%10==0:sample.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var e=Vector2(target.x-b.position.x,target.z-b.position.z).length();var h=absf(target.y-b.position.y)
 return {"target":va(target),"end":va(b.position),"ticks":ticks,"grounded":ground,"horizontal_error":e,"height_error":h,"pass":e<.035 and h<.025 and ground>=ticks-6 and ticks<240,"route_samples":sample}
func meshcheck(d:Node3D,g:Dictionary,s:String,layers:Dictionary):
 var stats={};var body=d.get_node("ActualStaticCollision")as StaticBody3D;var a=g.recipe;var count=g.collision_outputs.size()+(1 if a.kind=="planks"else 0)
 ck(s+" actual static collision count and layer",body.get_child_count()==count and body.collision_layer==1 and body.collision_mask==0)
 if a.kind=="planks":
  var c=body.get_node("NominalClosedLeaf");ck(s+" exact static nominal closed core box",c.shape.size.is_equal_approx(Vector3(1.225,2.206,.045))and c.position.is_equal_approx(Vector3(.624,1.109,.02882)))
 for k in g.roles:
  var m=d.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[k];proxy(d,m,layers[k])
  var ok=vv.size()==uv.size()and vv.size()==nn.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
  for j in vv.size():
   var p=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nn[j].is_finite()and p.is_finite();md=maxf(md,absf(p.dot(nn[j])))
  for j in range(0,ix.size(),3):
   var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
  ck(s+" "+k+" actual native indexed geometry/UV/normals/tangent",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"maxdot":md})
  var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
  for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
  var box=m.mesh.get_aabb();var bounds=box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006
  if a.kind=="frame":bounds=bounds and box.position.x>=-.03202 and box.end.x<=1.28002 and box.position.y>=-.00002 and box.end.y<=2.25602 and box.position.z>=-.01802 and box.end.z<=.16902
  else:bounds=bounds and box.position.x>=.01148 and box.end.x<=1.23652 and box.position.y>=.00598 and box.end.y<=(2.21202 if a.kind=="planks"else 1.98572) and box.position.z>=.00630 and box.end.z<=.05134
  ck(s+" "+k+" exact native source and independent authored physical envelope",bounds,[va(box.position),va(box.end)])
  var mat=m.material_override as StandardMaterial3D;var want={"wood":"MAT_URB_BriarwellWood092Varnish_008.tres","coat":"MAT_Frame_Powder.tres","glass":"MAT_URB_SeatedCommercialGlass_006.tres","seal":"MAT_Frame_Buffer.tres"}[rec.material]
  ck(s+" "+k+" exact existing material role",mat.resource_path.ends_with(want)and (bool(mat.albedo_texture and mat.normal_texture and mat.roughness_texture)if rec.material in ["wood","coat"]else true))
  if k in g.collision_outputs:
   var sh=body.get_node(k).shape as ConcavePolygonShape3D;ck(s+" "+k+" actual native shape exact mesh faces",sh.backface_collision and sh.get_faces()==m.mesh.get_faces())
  stats[k]={"triangles":int(ix.size()/3),"vertices":vv.size()}
 for r in g.original_pull_references:
  var m=d.get_node(r.node)as MeshInstance3D
  ck(s+" exact original fixed decorative pull reference "+r.node,FileAccess.get_sha256("res://"+r.runtime_source)==r.actual_source_sha256 and m.mesh.resource_path=="res://"+r.runtime_source and m.material_override.resource_path.ends_with("MAT_URB_Zinc_Weathered_001.tres"))
  ck(s+" exact original pull source instance placement "+r.node,m.position.is_equal_approx(v(r.actual_placement_m)) if r.has("actual_placement_m")else m.position.is_zero_approx())
  ck(s+" original pull LOD range "+r.node,m.visibility_range_end==9. if r.tier=="Near"else m.visibility_range_begin==9.)
 return stats
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://door-completion-expected-r11.json"));var scene=load("res://PF_DoorCompletionActualReceiverR11.tscn").instantiate();root.add_child(scene);var metrics={}
 ck("original exact unchanged native player",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in range(1,4):
  var group=scene.get_node("Test"+str(i));var store=group.get_node("OriginalStorefront")
  ck("Test"+str(i)+" original exact active storefront receiver",FileAccess.get_sha256(store.scene_file_path)=="17f8fd573acd8194a9b9bf99ff63653c39060a430f099a10174312af69568db3")
  for t in ["Near","Far","Rear"]:proxy(store,store.get_node(t),1024 if t=="Near"else(2048 if t=="Far"else 4096))
  if i!=2:
   store.get_node("OriginalOpenDoorCasing").free()
   var f=group.get_node("NewFrame");metrics["frame"+str(i)]=meshcheck(f,exp["A-DOOR_FRAME-006"],"A006 "+str(i),{"Frame":8192,"Transom":16384,"Glass":32768,"Gaskets":65536})
  else:
   var old=store.get_node("OriginalOpenDoorCasing")
   ck("old exact frame source plus frame/pad code",FileAccess.get_sha256(old.scene_file_path)=="d746031d2d13b641de7a7ab806ab49df13482df688376e79307ad4b8ae6238e9"and FileAccess.get_sha256("res://assets/map001/architecture/A-DOOR_FRAME-002/frame_mesh.gd")=="a267ad786220b9e2ea31abff6049282094454bcba2aa17998c053ec51bddea2c"and FileAccess.get_sha256("res://assets/map001/architecture/A-DOOR_FRAME-002/pads_mesh.gd")=="e675e0aeb3e906402189166a628e1544541c890da6c83bec8b5b3a45ccf4b2b2")
   proxy(old,old.get_node("Near/Frame"),8192);proxy(old,old.get_node("Far/Frame"),16384)
  if i>1:
   var id="A-DOOR-00"+str(i+5);var d=group.get_node("Leaf");metrics[id]=meshcheck(d,exp[id],id,{"Core":131072,"Boards":262144,"Body":131072,"Glass":262144,"Gaskets":524288})
 await physics_frame;await physics_frame
 var z=.10
 # Actual mounted source frame, independent from original rough wall shell and native frame collision.
 for i in [1,3]:
  var group=scene.get_node("Test"+str(i));var x=(i-1)*12.+1.376;var mt=[]
  for t in ["Near","Far"]:
   var wl=1024 if t=="Near"else 2048
   for y in [.15,.5,1.,1.5,2.1]:
    for dz in [.025,.065,.10,.145]:
     var a=ray(Vector3(x+.624,y,z+dz),Vector3(x-.08,y,z+dz),wl);var b=ray(Vector3(x-.06,y,z+dz),Vector3(x+.15,y,z+dz),8192)
     var c=ray(Vector3(x+.624,y,z+dz),Vector3(x+1.328,y,z+dz),wl);var d=ray(Vector3(x+1.308,y,z+dz),Vector3(x+1.098,y,z+dz),8192)
     var ok=not a.is_empty()and not b.is_empty()and not c.is_empty()and not d.is_empty();var h1=(a.position.x-b.position.x)*1000. if ok else -10.;var h2=(d.position.x-c.position.x)*1000. if ok else -10.;mt.append(h1);mt.append(h2)
     ck("A006 "+str(i)+" "+t+" actual new .30mm side mount seat "+str([y,dz]),ok and absf(h1-.30)<.07 and absf(h2-.30)<.07,[h1,h2])
   for xx in [.27,.62,.96]:
    for dz in [.025,.065,.10,.145]:
     var a=ray(Vector3(x+xx,2.13,z+dz),Vector3(x+xx,2.34,z+dz),wl);var b=ray(Vector3(x+xx,2.34,z+dz),Vector3(x+xx,2.13,z+dz),8192);var ok=not a.is_empty()and not b.is_empty();var h=(b.position.y-a.position.y)*1000. if ok else -10.
     ck("A006 "+str(i)+" "+t+" actual new head mount seat "+str([xx,dz]),ok and absf(h-.30)<.07,h)
  for xx in [.16,.42,.62,.84,1.07]:
   var lo=ray(Vector3(x+xx,1.90,z+.025),Vector3(x+xx,2.09,z+.025),16384)
   ck("A006 "+str(i)+" transom actual lower head datum "+str(xx),not lo.is_empty()and absf(lo.position.y-1.99)<.0001,null if lo.is_empty()else lo.position.y)
   var f=ray(Vector3(x+xx,2.13,z+.2),Vector3(x+xx,2.13,z),32768);var b=ray(Vector3(x+xx,2.13,z),Vector3(x+xx,2.13,z+.2),32768)
   ck("A006 "+str(i)+" actual upper six mm pane "+str(xx),not f.is_empty()and not b.is_empty()and absf(f.position.z-b.position.z-.006)<.00005)
   ck("A006 "+str(i)+" real fixed transom native collider "+str(xx),not ray(Vector3(x+xx,2.13,z+.2),Vector3(x+xx,2.13,z),1).is_empty())
   if i==1:
    for y in [.15,.5,1.,1.5,1.9]:
     ck("A006 real lower opening no phantom collision "+str([xx,y]),ray(Vector3(x+xx,y,.45),Vector3(x+xx,y,-.55),8192|16384|32768|65536|1).is_empty())
  metrics["frame"+str(i)]["actual_mount_embed_mm_minmax"]=[mt.min(),mt.max()]
 # Original frame002 and new physically measured transom leaf, both exact source body seat. Old curved buffer region is separately measured by direct source (no reconstructed old source).
 for i in [2,3]:
  var id="A-DOOR-00"+str(i+5);var x=(i-1)*12.+1.376;var gaps=[];var head=[];var wanted=.0038 if i==2 else .0035
  for y in [.20,.65,1.1,1.55,1.9]:
   for dz in [.025,.040]:
    for tier in ["Near","Far"] if i==2 else ["Shared"]:
     var frame=(8192 if tier!="Far"else 16384)
     var wl=ray(Vector3(x+.624,y,z+dz),Vector3(x-.05,y,z+dz),frame);var wr=ray(Vector3(x+.624,y,z+dz),Vector3(x+1.298,y,z+dz),frame)
     var fl=ray(Vector3(x-.03,y,z+dz),Vector3(x+.20,y,z+dz),131072);var fr=ray(Vector3(x+1.278,y,z+dz),Vector3(x+1.048,y,z+dz),131072)
     var ok=not wl.is_empty()and not wr.is_empty()and not fl.is_empty()and not fr.is_empty();var a0=fl.position.x-wl.position.x if ok else -1.;var b0=wr.position.x-fr.position.x if ok else -1.;gaps.append(a0*1000.);gaps.append(b0*1000.)
     ck(id+" "+tier+" actual physical straight jamb receiver reveal "+str([y,dz]),ok and absf(a0-wanted)<.00016 and absf(b0-wanted)<.00016,[a0*1000.,b0*1000.])
  for xx in [.22,.42,.62,.82,1.02]:
   for dz in [.025,.040]:
    var f=ray(Vector3(x+xx,2.1 if i==2 else 1.9,z+dz),Vector3(x+xx,2.25 if i==2 else 2.06,z+dz),8192 if i==2 else 16384)
    var b=ray(Vector3(x+xx,2.25 if i==2 else 2.06,z+dz),Vector3(x+xx,2.1 if i==2 else 1.9,z+dz),131072)
    var ok=not f.is_empty()and not b.is_empty();var h=(f.position.y-b.position.y)*1000. if ok else -10.;head.append(h)
    ck(id+" actual physical head reveal "+str([xx,dz]),ok and absf(h-4.3)<.18,h)
  metrics[id]["physical_jamb_reveal_mm_minmax"]=[gaps.min(),gaps.max()];metrics[id]["physical_head_reveal_mm_minmax"]=[head.min(),head.max()]
  if i==2:
   for j in range(1,10):
    var xx=.0115+j*.1225
    for y in [.3,1.1,1.9]:
     var seam=ray(Vector3(x+xx,y,z-.03),Vector3(x+xx,y,z+.06),131072|262144);var board=ray(Vector3(x+xx+.025,y,z-.03),Vector3(x+xx+.025,y,z+.06),131072|262144)
     var rear_seam=ray(Vector3(x+xx,y,z+.08),Vector3(x+xx,y,z-.02),131072|262144);var rear_board=ray(Vector3(x+xx+.025,y,z+.08),Vector3(x+xx+.025,y,z-.02),131072|262144)
     ck(id+" real backed front board joint not flat texture "+str([j,y]),not seam.is_empty()and not board.is_empty()and absf(seam.position.z-board.position.z-.00568)<.0002)
     ck(id+" real backed rear board joint "+str([j,y]),not rear_seam.is_empty()and not rear_board.is_empty()and absf(rear_board.position.z-rear_seam.position.z-.00632)<.0002)
  else:
   for xx in [.25,.45,.62,.82,1.02]:
    for y in [.4,.7,1.,1.3,1.6,1.78]:
     ck(id+" true large opening in closed source shell "+str([xx,y]),ray(Vector3(x+xx,y,z-.06),Vector3(x+xx,y,z+.10),131072).is_empty())
     var f=ray(Vector3(x+xx,y,z+.10),Vector3(x+xx,y,z-.06),262144);var b=ray(Vector3(x+xx,y,z-.06),Vector3(x+xx,y,z+.10),262144)
     ck(id+" true separate 6mm glass pane "+str([xx,y]),not f.is_empty()and not b.is_empty()and absf(f.position.z-b.position.z-.006)<.00008)
     ck(id+" actual closed transparent leaf physics separate glass collider "+str([xx,y]),not ray(Vector3(x+xx,y,z+.10),Vector3(x+xx,y,z-.06),1).is_empty())
   for xx in [.25,.62,1.02]:ck(id+" defined solid lower kick rail "+str(xx),not ray(Vector3(x+xx,.12,z+.10),Vector3(x+xx,.12,z-.06),131072).is_empty())
 # Detached true open portal controller moves through, static leaves deliberately block.
 for i in range(1,4):
  var group=scene.get_node("Test"+str(i));var b=player(group,Vector3(2,.03,1.35));await physics_frame;await physics_frame
  for j in range(10):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
  if i==1:
   var p1=await step_to(b,Vector3(2,0,-1.25));var p2=await step_to(b,Vector3(2,0,1.35))
   ck("A006 actual original open lower portal controller round trip",p1.pass and p2.pass,[p1.grounded,p1.ticks,p2.grounded,p2.ticks]);metrics["open_actual_controller"]=[p1,p2]
  else:
   for j in range(110):b.step_motion(1./60.,Vector2(0,1));await physics_frame
   ck("A-DOOR-00"+str(i+5)+" actual stationary closed leaf blocks original pedestrian",b.position.z>z+.24 and absf(b.position.y)<.08,va(b.position))
  b.queue_free();await process_frame
 var d=scene.get_node("Test1/NewFrame");var op=d.position;d.position.x+=.020;await physics_frame;await physics_frame
 var x=1.376;var q=ray(Vector3(x-.06,1.1,z+.10),Vector3(x+.08,1.1,z+.10),8192)
 ck("A006 deliberately +20mm physical mount gap",not q.is_empty()and q.position.x-x>.019,null if q.is_empty()else q.position.x-x)
 d.position=op;await physics_frame;await physics_frame
 q=ray(Vector3(x-.06,1.1,z+.10),Vector3(x+.08,1.1,z+.10),8192)
 ck("A006 restored exact physical mount source .30mm",not q.is_empty()and absf(q.position.x-x+.0003)<.00005,null if q.is_empty()else q.position.x-x)
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Exact detached original storefront and actual static decorative source frame and leaves. No operative door, locking or live game integration. Final optics held.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close();print("DOOR_COMPLETION_NATIVE ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
