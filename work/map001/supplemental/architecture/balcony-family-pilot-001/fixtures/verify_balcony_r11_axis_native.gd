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
 var ticks=0;var ground=0;var samples=[]
 for i in range(260):
  var q=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=q.length();var d=q.normalized()*minf(1.,dist*1.85)if dist>.012 else Vector2.ZERO
  b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1
  if b.is_on_floor():ground+=1
  if i%10==0:samples.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var e=Vector2(target.x-b.position.x,target.z-b.position.z).length();var h=absf(target.y-b.position.y)
 return {"target":va(target),"end":va(b.position),"ticks":ticks,"grounded":ground,"horizontal_error":e,"height_error":h,"pass":e<.035 and h<.025 and ground>=ticks-8 and ticks<260,"route_samples":samples}
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://balcony-family-expected-r11.json"));var scene=load("res://PF_BalconyFamilyActualReceiverR11Axis.tscn").instantiate();root.add_child(scene);var metrics={}
 ck("unchanged original player",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in range(1,4):
  var id="A-BALCONY-00"+str(i+2);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var store=group.get_node("OriginalStorefront");var d=group.get_node("Draft")
  ck(id+" actual exact original storefront source",FileAccess.get_sha256(store.scene_file_path)=="17f8fd573acd8194a9b9bf99ff63653c39060a430f099a10174312af69568db3")
  for fk in ["Floor0","Floor1"]+ (["GalleryFloor0","GalleryFloor1"]if a.kind=="gallery"else []):
   var f=group.get_node(fk);ck(id+" "+fk+" exact original Harecroft",FileAccess.get_sha256(f.scene_file_path)=="892864dad8dce7afe82b128fcd7f6aa3852fea2bb9faeb8284bd6ba67b16e165")
   for t in ["Near","Far"]:proxy(f,f.get_node(t),1024 if t=="Near"else 2048)
   for k in ["ActualSlab","JointFill"]:proxy(f,f.get_node(k),4096)
  var dd=[d]
  if a.kind=="gallery":dd.append(group.get_node("SecondDraft"));ck(id+" second exact original storefront",FileAccess.get_sha256(group.get_node("SecondOriginalStorefront").scene_file_path)=="17f8fd573acd8194a9b9bf99ff63653c39060a430f099a10174312af69568db3")
  if a.kind=="stair":
   var st=group.get_node("OriginalRotatedStair");ck(id+" actual unchanged original rotated Harthford and lower floor",FileAccess.get_sha256(st.scene_file_path)=="906362f725dd466aa9d127a859f9ff96c0f5ddd907b673848d3eb4c571f1e01d"and FileAccess.get_sha256(group.get_node("OriginalLowerFloor").scene_file_path)=="892864dad8dce7afe82b128fcd7f6aa3852fea2bb9faeb8284bd6ba67b16e165")
   for t in ["Near","Far"]:proxy(st,st.get_node(t),8192 if t=="Near"else 16384)
   proxy(st,st.get_node("Core"),32768)
  var stats={}
  for j in range(dd.size()):
   var obj=dd[j];var body=obj.get_node("ActualStaticCollision")as StaticBody3D
   ck(id+" "+str(j)+" actual nominal deck box and separate exact art shapes",body.get_child_count()==g.collision_outputs.size()+1 and body.collision_layer==1 and body.collision_mask==0 and body.get_node("NominalDeck").shape.size.is_equal_approx(Vector3(a.width,.15,a.depth)))
   for k in g.roles:
    var m=obj.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[k]
    var l=(65536 if k=="Near"else(131072 if k=="Far"else(262144 if k=="Fascia"else 524288)))*(1 if j==0 else 16);proxy(obj,m,l)
    var ok=vv.size()==uv.size()and vv.size()==nn.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
    for q in vv.size():
     var p=Vector3(tan[q*4],tan[q*4+1],tan[q*4+2]);ok=ok and vv[q].is_finite()and uv[q].is_finite()and nn[q].is_finite()and p.is_finite();md=maxf(md,absf(p.dot(nn[q])))
    for q in range(0,ix.size(),3):
     var p=ix[q];var b=ix[q+1];var c=ix[q+2];ma=minf(ma,(vv[b]-vv[p]).cross(vv[c]-vv[p]).length()*.5);mu=minf(mu,absf((uv[b]-uv[p]).cross(uv[c]-uv[p]))*.5)
    ck(id+" "+str(j)+" "+k+" actual native source UV/normals/tangent",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"maxdot":md})
    var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
    for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
    var box=m.mesh.get_aabb();ck(id+" "+str(j)+" "+k+" exact native source bounds and independent actual footprint",box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006 and box.position.x>=-.00002 and box.end.x<=float(a.width)+.00002 and box.position.z>=-.00002 and box.end.z<=float(a.depth)+(.00902 if k=="Stone"else .00002)and box.position.y>=-.24002 and box.end.y<=.99002,[va(box.position),va(box.end)])
    var mat=m.material_override as StandardMaterial3D;var want={"cast":"MAT_URB_Concrete_Cast_001.tres","stone":"MAT_URB_Stone_Plinth_001.tres","coat":"MAT_Frame_Powder.tres"}[rec.material]
    ck(id+" "+str(j)+" "+k+" exact original PBR mapped role",mat.resource_path.ends_with(want)and mat.albedo_texture and mat.normal_texture and mat.roughness_texture)
    if k in g.collision_outputs:
     var sh=body.get_node(k).shape as ConcavePolygonShape3D;ck(id+" "+str(j)+" "+k+" actual native collision mesh faces",sh.backface_collision and sh.get_faces()==m.mesh.get_faces())
    if k in ["Near","Far"]:ck(id+" "+str(j)+" "+k+" actual LOD switch",m.visibility_range_end==10. if k=="Near"else m.visibility_range_begin==10.)
    if j==0:stats[k]={"triangles":int(ix.size()/3),"vertices":vv.size()}
  if a.kind=="gallery":
   for tk in ["LeftTerminal","RightTerminal"]:
    var obj=group.get_node(tk);var body=obj.get_node("ActualStaticCollision")as StaticBody3D;ck(id+" "+tk+" actual separate optional end return native shape count",body.get_child_count()==g.terminal.collision_outputs.size())
    for k in g.terminal.roles:
     var m=obj.get_node(k)as MeshInstance3D;var sh=body.get_node(k).shape as ConcavePolygonShape3D
     ck(id+" "+tk+" "+k+" exact optional terminal mesh-derived collider",sh.backface_collision and sh.get_faces()==m.mesh.get_faces())
     proxy(obj,m,16777216)
  metrics[id]=stats
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-BALCONY-00"+str(i+2);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var X=float(i-1)*16.;var x=X+float(a.x);var w=float(a.width);var dep=float(a.depth);var data={}
  for t in ["Near","Far"]:
   var fl=(1024 if t=="Near"else 2048)|4096;var l=65536 if t=="Near"else 131072;var gaps=[];var tops=[]
   for s in [.15,.35,.55,.75,1.05,1.25,1.45,1.65]:
    if s>=w-.12:continue
    var xx=x+s;var old=ray(Vector3(xx,.04,.249),Vector3(xx,-.10,.249),fl);var new=ray(Vector3(xx,.04,.251),Vector3(xx,-.10,.251),l)
    var a0=ray(Vector3(xx,-.05,.32),Vector3(xx,-.05,.18),fl);var b0=ray(Vector3(xx,-.05,.18),Vector3(xx,-.05,.32),l)
    var ok=not old.is_empty()and not new.is_empty()and not a0.is_empty()and not b0.is_empty();var h=(new.position.y-old.position.y)*1000. if ok else -10.;var z=(b0.position.z-a0.position.z)*1000. if ok else -10.;gaps.append(z);tops.append(h)
    ck(id+" "+t+" physical old depressed rim height matches new physical deck bevel "+str(s),ok and absf(h)<.15,h)
    ck(id+" "+t+" actual true deck-to-old complete slab end butt "+str(s),ok and absf(z)<.10,z)
   for xx in [.25,w*.5,w-.25]:
    for zz in [.15,dep*.5,dep-.15]:
     var h=ray(Vector3(x+xx,.03,.25+zz),Vector3(x+xx,-.2,.25+zz),l)
     ck(id+" "+t+" actual walkable source physical grade "+str([xx,zz]),not h.is_empty()and absf(h.position.y)<.002,null if h.is_empty()else h.position.y)
     var c=ray(Vector3(x+xx,.03,.25+zz),Vector3(x+xx,-.2,.25+zz),1)
     ck(id+" "+t+" exact nominal native walking floor independent visual relief "+str([xx,zz]),not c.is_empty()and absf(c.position.y)<.00008,null if c.is_empty()else c.position.y)
   if a.kind=="open":
    # Actual front first two source balusters and gap between them, use known exact source member spacing.
    var length=w-.054;var count=ceili(length/.125);var first=.027+.025;var second=first+(length-.05)/float(count-1);var zz=.25+dep-.027
    var solid=ray(Vector3(x+first,.5,zz+.15),Vector3(x+first,.5,zz-.15),524288)
    var gap=ray(Vector3(x+(first+second)/2,.5,zz+.15),Vector3(x+(first+second)/2,.5,zz-.15),524288)
    ck(id+" "+t+" actual source and collision open baluster gap not false wall",not solid.is_empty()and gap.is_empty())
   if a.kind=="stair":
    for zz in [.35,.55,.75,.95,1.15,1.35,1.55,1.75,1.95,2.15]:
     var st=(8192 if t=="Near"else 16384)|32768
     var old=ray(Vector3(X+3.251,.03,zz),Vector3(X+3.251,-.08,zz),st);var new=ray(Vector3(X+3.249,.03,zz),Vector3(X+3.249,-.08,zz),l)
     var e1=ray(Vector3(X+3.15,-.04,zz),Vector3(X+3.38,-.04,zz),st);var e2=ray(Vector3(X+3.38,-.04,zz),Vector3(X+3.15,-.04,zz),l)
     var ok=not old.is_empty()and not new.is_empty()and not e1.is_empty()and not e2.is_empty()
     ck(id+" "+t+" actual opened right deck to unchanged stair visual lip "+str(zz),ok and absf(new.position.y-old.position.y)<.00045 and absf(e1.position.x-e2.position.x)<.00010,[null if not ok else (new.position.y-old.position.y)*1000.,null if not ok else (e1.position.x-e2.position.x)*1000.])
     ck(id+" "+t+" physical side access no false collision panel "+str(zz),ray(Vector3(X+3.15,.68,zz),Vector3(X+3.38,.68,zz),524288).is_empty())
   data[t]={"actual_back_butt_gap_mm_minmax":[gaps.min(),gaps.max()],"actual_old_to_new_depressed_lip_height_mm_minmax":[tops.min(),tops.max()]}
  if a.kind=="gallery":
   for pair in [["Near","Near"],["Far","Far"],["Near","Far"],["Far","Near"]]:
    var l0=65536 if pair[0]=="Near"else 131072;var l1=1048576 if pair[1]=="Near"else 2097152
    for zz in [.40,.60,.8,1.0,1.25,1.5]:
     var a0=ray(Vector3(X+4.1,-.05,zz),Vector3(X+3.9,-.05,zz),l0);var b0=ray(Vector3(X+3.9,-.05,zz),Vector3(X+4.1,-.05,zz),l1)
     var ta=ray(Vector3(X+3.999,.03,zz),Vector3(X+3.999,-.05,zz),l0);var tb=ray(Vector3(X+4.001,.03,zz),Vector3(X+4.001,-.05,zz),l1)
     var ok=not a0.is_empty()and not b0.is_empty()and not ta.is_empty()and not tb.is_empty()
     ck(id+" "+str(pair)+" actual physical gallery continuous end seam "+str(zz),ok and absf(a0.position.x-b0.position.x)<.00010 and absf(ta.position.y-tb.position.y)<.00010)
   var sd=group.get_node("SecondDraft");var op=sd.position;sd.position.x+=.02;await physics_frame;await physics_frame
   ck(id+" deliberate +20mm gap actual second deck seam ray negative",ray(Vector3(X+4.01,.03,.9),Vector3(X+4.01,-.1,.9),65536|131072|1048576|2097152).is_empty());sd.position=op;await physics_frame;await physics_frame
   ck(id+" restored actual second deck seam",not ray(Vector3(X+4.01,.03,.9),Vector3(X+4.01,-.1,.9),65536|131072|1048576|2097152).is_empty())
  # Actual original unmodified movement controller from inside through doorway onto balcony; source only, no live map.
  var p=player(group,Vector3(2,.03,-1.2));await physics_frame;await physics_frame
  for j in range(10):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var targetz=1.25 if a.kind=="stair"else .95;var legs=[]
  legs.append(await step_to(p,Vector3(2,0,targetz)))
  if a.kind=="gallery":legs.append(await step_to(p,Vector3(6,0,targetz)));legs.append(await step_to(p,Vector3(2,0,targetz)))
  if a.kind=="stair":legs.append(await step_to(p,Vector3(6.60,-.5,targetz)));legs.append(await step_to(p,Vector3(2,0,targetz)))
  legs.append(await step_to(p,Vector3(2,0,-1.2)))
  for j in legs.size():ck(id+" actual original unmodified controller leg "+str(j),legs[j].pass,[legs[j].grounded,legs[j].ticks,legs[j].height_error,legs[j].horizontal_error])
  p.queue_free();await process_frame
  var b=player(group,Vector3(2,.03,targetz));await physics_frame;await physics_frame
  for j in range(110):b.step_motion(1./60.,Vector2(0,-1));await physics_frame
  ck(id+" actual outward controller negative stopped by physical perimeter artwork",b.position.z<.25+dep-.15 and absf(b.position.y)<.08,va(b.position))
  b.queue_free();await process_frame
  metrics[id]["fit"]=data;metrics[id]["actual_controller_legs"]=legs
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual detached original native receiver and unchanged original movement controller. Physical art/collision only; no native optical or real structural/guard engineering approval.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close();print("BALCONY_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
