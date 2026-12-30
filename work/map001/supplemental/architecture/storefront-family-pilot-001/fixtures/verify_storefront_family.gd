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
func depth(x:float,y:float,l:int):return ray(Vector3(x,y,.50),Vector3(x,y,-.72),l)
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
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://storefront-family-expected.json"));var s=load("res://PF_StorefrontFamilyActualReceiver.tscn").instantiate();root.add_child(s);var metrics={}
 ck("original player unchanged native source hashes",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in range(1,4):
  var id="A-STOREFRONT-00"+str(i);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var d=group.get_node("Draft")
  for side in ["OriginalLeft","OriginalRight"]:
   var old=group.get_node(side);ck(id+" exact actual original adjacent Ridgemere "+side,old.scene_file_path.ends_with("PF_URB_RidgemereTwinSashResidence_007.tscn"))
   for t in ["Near","Far"]:proxy(old,old.get_node(t+"/PiercedRenderedShell"),1024 if t=="Near"else 2048)
  var door=d.get_node("OriginalOpenDoorCasing")
  ck(id+" original open door frame exact source and authored position",door.scene_file_path.ends_with("PF_URB_Interior_Powder_Frame_002.tscn")and door.position.is_equal_approx(Vector3(float(a.door[0]),0,float(a.door_z))))
  proxy(door,door.get_node("Near/Frame"),131072);proxy(door,door.get_node("Far/Frame"),262144)
  for j in [1,2]:
   var win=d.get_node("Window"+str(j));var frame=win.get_node("OriginalFrame");var glass=win.get_node("SeparateOriginalGlazing")
   ck(id+" exact reused native frame and separate glass "+str(j),frame.scene_file_path.contains(a.frame_asset)and glass.scene_file_path.contains(a.glass_asset)and win.position.is_equal_approx(Vector3(float(a.windows[j-1][0]),float(a.windows[j-1][1]),.25)))
   for t in ["Near","Far"]:proxy(frame,frame.get_node(t),32768 if t=="Near"else 65536)
   proxy(frame,frame.get_node("MountSeal"),16384)
   for k in glass.find_children("Pane*","MeshInstance3D",true,false):proxy(glass,k,524288)
  var body=d.get_node("ActualShellCollision")as StaticBody3D;ck(id+" actual native shell collision separate exact count",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==g.collision_outputs.size())
  var stats={}
  for role in g.roles:
   var mesh=d.get_node(role)as MeshInstance3D;var ar=mesh.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nrm=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[role]
   var l=4096 if role=="Near"else(8192 if role=="Far"else(1048576 if role=="Trim"else 2097152));proxy(d,mesh,l)
   var ok=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var p=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nrm[j].is_finite()and p.is_finite();md=maxf(md,absf(p.dot(nrm[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+role+" actual native source UV normals tangent",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"max_dot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   var box=mesh.mesh.get_aabb();ck(id+" "+role+" exact actual source native bounds",box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006)
   ck(id+" "+role+" independent 4×3 facade envelope and declared depth",box.position.x>=-.00002 and box.position.y>=-.00002 and box.end.x<=4.00002 and box.end.y<=3.00002 and box.position.z>=float(a.independent_depth_m[0])-.00002 and box.end.z<=float(a.independent_depth_m[1])+.00002,{"lo":va(box.position),"hi":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   var want="MAT_URB_Concrete_Cast_001.tres" if role!="Trim"else("MAT_Frame_Powder.tres"if a.trim=="coat"else"MAT_URB_Stone_Plinth_001.tres")
   ck(id+" "+role+" actual existing PBR roles",mat.resource_path.ends_with(want)and mat.albedo_texture and mat.normal_texture and mat.roughness_texture)
   if role in g.collision_outputs:
    var sh=body.get_node(role).shape as ConcavePolygonShape3D;ck(id+" "+role+" actual native exact imported shape faces",sh.backface_collision and sh.get_faces()==mesh.mesh.get_faces())
   if role in ["Near","Far"]:ck(id+" "+role+" actual LOD range",mesh.visibility_range_end==14. if role=="Near"else mesh.visibility_range_begin==14.)
   stats[role]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
  metrics[id]=stats
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-STOREFRONT-00"+str(i);var g=exp[id];var a=g.recipe;var X=float(i-1)*16.;var group=s.get_node("Test"+str(i));var d=group.get_node("Draft");var cx=(float(a.door[0])+float(a.door[1]))/2.;var stats={}
  for t in ["Near","Far"]:
   var ol=1024 if t=="Near"else 2048;var shell=4096 if t=="Near"else 8192;var allshell=shell|2097152
   var endg=[];var mountg=[]
   for y in [.14,.4,.65,1.,1.4,1.8,2.2,2.6,2.9]:
    for z in [.03,.08,.13,.18,.23]:
     var L=ray(Vector3(X+.03,y,z),Vector3(X-.14,y,z),ol);var R=ray(Vector3(X+3.97,y,z),Vector3(X+4.14,y,z),ol)
     var l=ray(Vector3(X-.1,y,z),Vector3(X+.06,y,z),allshell);var r=ray(Vector3(X+4.1,y,z),Vector3(X+3.94,y,z),allshell)
     var ok=not L.is_empty()and not R.is_empty()and not l.is_empty()and not r.is_empty()
     var g1=(l.position.x-L.position.x)*1000. if ok else 10.;var g2=(R.position.x-r.position.x)*1000. if ok else 10.;endg.append(g1);endg.append(g2)
     ck(id+" "+t+" actual original Ridgemere butt interface "+str([y,z]),ok and absf(g1)<.08 and absf(g2)<.08,[g1,g2])
   for j in range(2):
    var rect=a.windows[j];var x0=float(rect[0]);var y0=float(rect[1])
    for xx in [.14,.34,.6,.85,1.06]:
     for yy in [.15,.40,.70,1.,1.20]:
      ck(id+" "+t+" actual window rough aperture (not painted) "+str([j,xx,yy]),depth(X+x0+xx,y0+yy,allshell).is_empty())
      ck(id+" "+t+" actual original separate installed window/glazing closes projected aperture "+str([j,xx,yy]),not depth(X+x0+xx,y0+yy,32768|65536|524288).is_empty()and not depth(X+x0+xx,y0+yy,1).is_empty())
    for yy in [.12,.35,.60,.95,1.20]:
     var z=.1455;var y=y0+yy
     var O=ray(Vector3(X+x0+.04,y,z),Vector3(X+x0-.05,y,z),allshell)
     var Q=ray(Vector3(X+x0-.04,y,z),Vector3(X+x0+.05,y,z),16384)
     var R=ray(Vector3(X+x0+1.16,y,z),Vector3(X+x0+1.25,y,z),allshell)
     var D=ray(Vector3(X+x0+1.24,y,z),Vector3(X+x0+1.15,y,z),16384)
     var ok=not O.is_empty()and not Q.is_empty()and not R.is_empty()and not D.is_empty()
     var a0=(Q.position.x-O.position.x)*1000. if ok else -1.;var b0=(R.position.x-D.position.x)*1000. if ok else -1.;mountg.append(a0);mountg.append(b0)
     ck(id+" "+t+" actual exact original frame mounting seal in new wall socket "+str([j,yy]),ok and absf(a0-.2444)<.07 and absf(b0-.2444)<.07,[a0,b0])
   for xx in [-.36,0.,.36]:
    for y in [.10,.5,1.10,1.7,2.0]:
     ck(id+" "+t+" genuine unobstructed open doorway through source wall "+str([xx,y]),depth(X+cx+xx,y,allshell|1048576|1).is_empty())
   # Exact physical casing socket and stepped rear reveal: current original casing designed for 150mm depth.
   for y in [.20,.7,1.2,1.8,2.1]:
    var x0=float(a.door[0]);var x1=float(a.door[1]);var z=float(a.door_z)+.07
    var l=ray(Vector3(X+cx,y,z),Vector3(X+x0-.10,y,z),allshell);var r=ray(Vector3(X+cx,y,z),Vector3(X+x1+.10,y,z),allshell)
    var ok=not l.is_empty()and not r.is_empty()
    ck(id+" "+t+" actual exact rough door jamb receiving span "+str(y),ok and absf(l.position.x-X-x0)<.0001 and absf(r.position.x-X-x1)<.0001)
    var zrear=float(a.door_z)-.02
    var b=ray(Vector3(X+cx,y,zrear),Vector3(X+x0-.10,y,zrear),allshell)
    var q=ray(Vector3(X+cx,y,zrear),Vector3(X+x1+.10,y,zrear),allshell)
    var ok2=not b.is_empty()and not q.is_empty()
    ck(id+" "+t+" actual 75mm wider rear casing rebate shoulder "+str(y),ok2 and absf(b.position.x-(X+x0-.075))<.0001 and absf(q.position.x-(X+x1+.075))<.0001)
   # True source physical wall thickness and projecting lintel; localized face relief remains separate optical gate.
   var f=depth(X+.4,2.29,allshell);var trim=depth(X+.4,2.50,1048576)
   ck(id+" "+t+" actual dimensional lintel projects from shell",not f.is_empty()and not trim.is_empty()and trim.position.z-f.position.z>.025)
   for xx in [-.02,4.02]:
    ck(id+" "+t+" independent outside module source footprint",depth(X+xx,1.4,allshell|1048576).is_empty())
   stats[t]={"actual_old_butt_gap_mm_minmax":[endg.min(),endg.max()],"actual_window_seal_gap_mm_minmax":[mountg.min(),mountg.max()]}
  var b=player(group,Vector3(cx,.03,1.35));await physics_frame;await physics_frame
  for j in range(10):b.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var p1=await step_to(b,Vector3(cx,0,-1.25));var p2=await step_to(b,Vector3(cx,0,1.35))
  ck(id+" actual original unmodified pedestrian controller enters and exits detached open storefront",p1.pass and p2.pass,[p1.pass,p2.pass,p1.height_error,p2.height_error])
  b.queue_free();await process_frame
  # Wrong actual known static closed leaf inserted in exact original casing only as diagnostic, never source prefab.
  var neg=load("res://assets/map001/architecture/A-DOOR-001/WrenfordVeneerLeaf/PF_URB_WrenfordVeneerLeaf_001.tscn").instantiate();d.add_child(neg);neg.position=Vector3(float(a.door[0]),0,float(a.door_z))
  var p=player(group,Vector3(cx,.03,1.35));await physics_frame;await physics_frame
  for j in range(110):p.step_motion(1./60.,Vector2(0,1));await physics_frame
  ck(id+" wrong exact original decorative closed leaf blocks native pedestrian",p.position.z>float(a.door_z)+.24 and absf(p.position.y)<.09,va(p.position))
  p.queue_free();neg.queue_free();await process_frame;await physics_frame
  # Deliberately shift entire new fixture +20mm to break actual original left module seam, no permanent change.
  var op=d.position;d.position.x+=.02;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var shell=4096 if t=="Near"else 8192
   ck(id+" "+t+" deliberate 20mm side gap opens physical module seam",ray(Vector3(X+.01,1.4,.40),Vector3(X+.01,1.4,-.02),shell|2097152).is_empty())
  d.position=op;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var shell=4096 if t=="Near"else 8192
   ck(id+" "+t+" restored actual shell butt seam",not ray(Vector3(X+.01,1.4,.40),Vector3(X+.01,1.4,-.02),shell|2097152).is_empty())
  metrics[id]["actual_fit"]=stats;metrics[id]["actual_original_pedestrian_round_trip"]=[p1,p2];metrics[id]["wrong_existing_leaf_end"]=va(p.position)if is_instance_valid(p)else null
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual original detached neighbor wall/floor, real shell and reused source frames, original unchanged pedestrian controller. No live map, operational door, native GPU or AAA.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 print("STOREFRONT_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
