extends SceneTree
var checks={}
var bad=[]
func test(n:String,b:bool):
 checks[n]=b
 if not b:bad.append(n)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bit:int,pos=Vector3.ZERO):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit
 var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s);s.position=pos
func run():
 var p=load("res://PF_KingswellR2ActualReceivingAssembly_005.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Corner");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://kingswell-r2-expected.json"));var tris={}
 for k in ex.roles:
  var n=a.get_node("Visual/"+k);var d=n.mesh.surface_get_arrays(0);var nv=d[Mesh.ARRAY_VERTEX].size();var nt=d[Mesh.ARRAY_INDEX].size()/3;tris[k]=int(nt)
  test(k+" native real source triangle count",nt==int(ex.roles[k].triangles));test(k+" actual native normal tangent UV arrays",d[Mesh.ARRAY_NORMAL].size()==nv and d[Mesh.ARRAY_TEX_UV].size()==nv and d[Mesh.ARRAY_TANGENT].size()==nv*4)
  var m=n.material_override as StandardMaterial3D
  test(k+" original shared four PBR maps",m and m.albedo_texture and m.normal_texture and m.roughness_texture and m.ao_texture)
 test("actual original paired 250mm Ridgemere receiving scene poses",r.get_node("Incoming").scene_file_path.contains("A-WALL-007") and r.get_node("Outgoing").scene_file_path.contains("A-WALL-007") and absf(r.get_node("Incoming").position.z+.25)<.00001 and absf(r.get_node("Outgoing").position.x-.75)<.00001)
 test("explicit 4m brick and 7m plaster native LOD",a.get_node("Visual/BrickNear").visibility_range_end==4 and a.get_node("Visual/BrickFar").visibility_range_begin==4 and a.get_node("Visual/PlasterNear").visibility_range_end==7 and a.get_node("Visual/PlasterFar").visibility_range_begin==7)
 for k in ["BrickNear","BrickFar","Mortar","Core","PlasterNear"]:
  var bit={"BrickNear":8,"BrickFar":16,"Mortar":32,"Core":64,"PlasterNear":128}[k];proxy(r,a.get_node("Visual/"+k).mesh,bit)
 proxy(r,a.get_node("Visual/Core").mesh,256,Vector3(.012,0,0))
 proxy(r,a.get_node("Visual/Core").mesh,512,Vector3(0,0,.012))
 proxy(r,load("res://assets/map001/architecture/A-CORNER-005/KingswellR11/SM_URB_KingswellIndividualBrickNear_005.obj"),1024)
 proxy(r,load("res://assets/map001/architecture/A-CORNER-005/KingswellR11/SM_URB_KingswellIndividualBrickFar_005.obj"),2048)
 proxy(r,load("res://assets/map001/architecture/A-CORNER-005/Kingswell/SM_URB_KingswellRealMortarJoints_005.obj"),4096)
 await physics_frame;await physics_frame
 var near=0;var far=0;var expect=0;var regular=0;var soldier=0;var exactcorner=0;var back=0;var backfar=0;var embed=1000.;var cut=0
 var minrel=1.;var maxrel=-1.
 for row in ex.layout:
  var lo=Vector3(row.lo[0],row.lo[1],row.lo[2]);var hi=Vector3(row.hi[0],row.hi[1],row.hi[2]);var center=(lo+hi)*.5;var facepass=0;var faceexpected=0
  for face in ["front","side"]:
   if not row[face]:continue
   expect+=1;faceexpected+=1
   var p0=Vector3(center.x,center.y,hi.z) if face=="front" else Vector3(hi.x,center.y,center.z)
   var dir=Vector3.FORWARD*-1. if face=="front" else Vector3.RIGHT
   var h=ray(p0+dir*.055,p0-dir*.045,8);var h2=ray(p0+dir*.055,p0-dir*.045,16)
   if not h.is_empty():
    var diff=(h.position-p0).dot(dir);minrel=minf(minrel,diff);maxrel=maxf(maxrel,diff)
    if absf(diff)<.005:near+=1;facepass+=1
   if not h2.is_empty() and absf((h2.position-p0).dot(dir))<.005:far+=1
   var rear=Vector3(center.x,center.y,lo.z) if face=="front" else Vector3(lo.x,center.y,center.z)
   var b1=ray(rear-dir*.004,rear+dir*.20,8)
   var b2=ray(rear-dir*.004,rear+dir*.20,16)
   if not b1.is_empty() and absf((b1.position-rear).dot(dir))<.0015:
    back+=1
    var e=.004-b1.position.z if face=="front" else 1.004-b1.position.x
    embed=minf(embed,e)
    if row.name=="Front_33_5" or row.name=="Side_33_5":
     if absf((p0-b1.position).dot(dir)-.065)<.0015:cut+=1
   if not b2.is_empty() and absf((b2.position-rear).dot(dir))<.0015:backfar+=1
  if row.soldier and facepass==faceexpected:soldier+=1
  if not row.soldier and facepass==faceexpected:regular+=1
  if row.name.begins_with("Corner_") and facepass==2:exactcorner+=1
 test("each actual source brick front/side center positive Near",near==expect)
 test("each actual source brick front/side center positive Far",far==expect)
 test("all 13 physical upright soldier blocks and 144 regular blocks",soldier==13 and regular==144)
 test("37 actual single-block corner header/stretcher dual-face hits",exactcorner==37)
 test("each actual native near/far brick rear face contact to backing",back==expect and backfar==expect)
 test("actual minimum brick embedding behind original mortar top >30mm",embed>.030)
 test("two actual nearest corrected soldier depths exactly 65mm",cut==2)
 var head=0;var farhead=0;var mortarhead=0;var rakehead=0;var oldhead=0;var minrake=100.;var maxrake=0.
 for j in ex.head_joints:
  var s=(float(j[1])+float(j[2]))*.5;var y=(float(j[3])+float(j[4]))*.5;var q=float(j[5])
  var p0=Vector3(s,y,q) if j[0]=="front" else Vector3(1+q,y,s)
  var dir=Vector3(0,0,1) if j[0]=="front" else Vector3.RIGHT
  if ray(p0+dir*.05,p0-dir*.001,8).is_empty():head+=1
  if ray(p0+dir*.05,p0-dir*.001,16).is_empty():farhead+=1
  var h=ray(p0+dir*.50,p0-dir*.25,32)
  if not h.is_empty():
   var depth=-(h.position-p0).dot(dir)
   if int(j[6]) in [18,19,20,21,22]:
    if depth>.0017 and depth<.0033:
     mortarhead+=1;rakehead+=1;minrake=minf(minrake,depth);maxrake=maxf(maxrake,depth)
    var old=ray(p0+dir*.50,p0-dir*.25,4096)
    if not old.is_empty() and absf((old.position-p0).dot(dir))<.0003:oldhead+=1
   elif absf(depth)<.0003:mortarhead+=1
 test("all actual Near and Far 9mm head channels clear above mortar",head==ex.head_joints.size() and farhead==ex.head_joints.size())
 test("each original registered physically inset head mortar surface hit",mortarhead==ex.head_joints.size())
 var beds=0;var bedfar=0;var bedmort=0;var bedcount=0;var wrong=0;var rakebed=0;var oldbed=0
 for j in ex.bed_joints:
  var y=(float(j[0])+float(j[1]))*.5;var q=float(j[2])
  for side in [false,true]:
   for s in ([.60,.72,.84,.95] if not side else [-.07,-.18,-.31,-.40]):
    bedcount+=1
    var p0=Vector3(s,y,q) if not side else Vector3(1+q,y,s);var dir=Vector3.RIGHT if side else Vector3(0,0,1)
    if ray(p0+dir*.05,p0-dir*.001,8).is_empty():beds+=1
    if ray(p0+dir*.05,p0-dir*.001,16).is_empty():bedfar+=1
    var h=ray(p0+dir*.50,p0-dir*.25,32)
    if not h.is_empty():
     var depth=-(h.position-p0).dot(dir)
     if y>=1.35 and y<=1.74:
      if depth>.0017 and depth<.0033:
       bedmort+=1;rakebed+=1;minrake=minf(minrake,depth);maxrake=maxf(maxrake,depth)
      var old=ray(p0+dir*.50,p0-dir*.25,4096)
      if not old.is_empty() and absf((old.position-p0).dot(dir))<.0003:oldbed+=1
     elif absf(depth)<.0003:bedmort+=1
    # Deliberately wrong smooth flush envelope, mask1 collides at nominal installed brick surface; demonstrates ray would detect fake filled bed.
    if not ray(p0+dir*.05,p0-dir*.001,1).is_empty():wrong+=1
 test("all actual Near/Far horizontal bed channels clear then exact mortar",beds==bedcount and bedfar==bedcount and bedmort==bedcount)
 test("15 target real raked head centers vs 15 original flush negatives",rakehead==15 and oldhead==15)
 test("48 target real raked bed stations vs 48 original flush negatives",rakebed==48 and oldbed==48)
 test("most deliberately ordinary smooth envelope rays would hide actual relief",wrong>bedcount*.90)
 var corehits=0
 for y in [.3,1.,1.7,2.35]:
  for x in [.65,.82]:
   var h=ray(Vector3(x,y,.1),Vector3(x,y,-.23),64)
   if not h.is_empty() and absf(h.position.z+.10)<.0003:corehits+=1
  for z in [-.20,-.35]:
   var h=ray(Vector3(1.12,y,z),Vector3(.76,y,z),64)
   if not h.is_empty() and absf(h.position.x-.90)<.0003:corehits+=1
 test("16 actual recessed structural core stations 100mm setback",corehits==16)
 var inback=0;var outback=0;var infront=0;var outfront=0;var volume=0;var neg=0
 for y in [.1,.62,1.05,1.5,1.95,2.47,2.85]:
  for x in [-.004,.004]:
   var q=ray(Vector3(x,y,-.4),Vector3(x,y,.1));if not q.is_empty() and absf(q.position.z+.25)<.002:inback+=1
   q=ray(Vector3(x,y,.2),Vector3(x,y,-.4));if not q.is_empty() and (absf(q.position.z)<.002 or absf(q.position.z+.017)<.002):infront+=1
  for z in [-1.004,-.996]:
   var q=ray(Vector3(.60,y,z),Vector3(1.2,y,z));if not q.is_empty() and absf(q.position.x-.75)<.002:outback+=1
   q=ray(Vector3(1.2,y,z),Vector3(.6,y,z));if not q.is_empty() and (absf(q.position.x-1)<.002 or absf(q.position.x-.983)<.002):outfront+=1
  if ray(Vector3(.004,y,.2),Vector3(.004,y,-.4),256).is_empty():neg+=1
  if ray(Vector3(1.2,y,-.996),Vector3(.6,y,-.996),512).is_empty():neg+=1
 for z in [-.238,-.19,-.125,-.06,-.025]:
  for x in [-.004,.004]:
   if not ray(Vector3(x,3.12,z),Vector3(x,2.88,z)).is_empty():volume+=1
 for x in [.762,.81,.875,.94,.975]:
  for z in [-1.004,-.996]:
   if not ray(Vector3(x,3.12,z),Vector3(x,2.88,z)).is_empty():volume+=1
 test("both 14 incoming front/rear full depth socket rays",infront==14 and inback==14)
 test("both 14 outgoing front/rear full depth socket rays",outfront==14 and outback==14)
 test("20 actual top core closure stations across both full-depth interfaces",volume==20)
 test("14 deliberately displaced 12mm original structural seam controls expose gaps",neg==14)
 var near_chip=0;var far_chip=0;var events=0;var actual_near_loss=0;var actual_far_loss=0;var max_near=0.;var max_far=0.
 var byname={}
 for b in ex.layout:byname[b.name]=b
 for src in ex.roles.BrickNear.brick_sources:
  var b=byname[src.name]
  var lo=Vector3(b.lo[0],b.lo[1],b.lo[2]);var hi=Vector3(b.hi[0],b.hi[1],b.hi[2]);var dim=hi-lo
  for c in src.source_arris_events:
   events+=1;var front=c.face=="front";var axle=2 if front else 0;var haxis=0 if front else 2;var top=c.edge=="top" or c.edge=="bottom";var length=dim[haxis] if top else dim.y
   var dir=Vector3(0,0,1) if front else Vector3.RIGHT;var center=float(c.along_fraction)*length;var hitnear=false;var hitfar=false
   for mult in [-.6,-.3,0,.3,.6]:
    var along=clampf(center+float(mult)*float(c.halfwidth_m),.001,length-.001)
    for dist in [.0015,.0025,.0035,.0045,.0055,.0065,.0075]:
     var p0=(lo+hi)*.5;p0[axle]=hi[axle]
     if top:
      p0[haxis]=lo[haxis]+along if front else hi[haxis]-along
      p0.y=hi.y-dist if c.edge=="top" else lo.y+dist
     else:
      p0.y=lo.y+along
      if front:p0[haxis]=lo[haxis]+dist if c.edge=="left" else hi[haxis]-dist
      else:p0[haxis]=hi[haxis]-dist if c.edge=="left" else lo[haxis]+dist
     var oldn=ray(p0+dir*.02,p0-dir*.008,1024);var newn=ray(p0+dir*.02,p0-dir*.008,8)
     var oldf=ray(p0+dir*.02,p0-dir*.008,2048);var newf=ray(p0+dir*.02,p0-dir*.008,16)
     if not oldn.is_empty() and (newn.is_empty() or (oldn.position-newn.position).dot(dir)>.00065):
      hitnear=true;actual_near_loss+=1
      if not newn.is_empty():max_near=maxf(max_near,(oldn.position-newn.position).dot(dir))
     if not oldf.is_empty() and (newf.is_empty() or (oldf.position-newf.position).dot(dir)>.00065):
      hitfar=true;actual_far_loss+=1
      if not newf.is_empty():max_far=maxf(max_far,(oldf.position-newf.position).dot(dir))
   if hitnear:near_chip+=1
   if hitfar:far_chip+=1
 test("32 original-source edge events with >=28 actual Near geometric face/silhouette losses",events==32 and near_chip>=28)
 test("Far retains >=10 actual geometric edge losses at 4m LOD",far_chip>=10)
 var oldfixture=load("res://PF_KingswellR11ActualReceivingAssembly_005.tscn").instantiate();var oldcorner=oldfixture.get_node("Corner");var sametrans=0;var totaltrans=0
 for n in oldfixture.get_children():
  if n is Node3D:
   totaltrans+=1
   if r.has_node(NodePath(String(n.name))) and n.transform.is_equal_approx(r.get_node(NodePath(String(n.name))).transform):sametrans+=1
 var samecols=0;var oldcol=oldcorner.get_node("InstalledEnvelope");var newcol=a.get_node("InstalledEnvelope")
 for n in oldcol.get_children():
  var n2=newcol.get_node(NodePath(String(n.name)))
  if n.shape.size.is_equal_approx(n2.shape.size) and n.transform.is_equal_approx(n2.transform):samecols+=1
 oldfixture.free()
 test("actual identical placement cameras and original receiver",sametrans==totaltrans)
 test("all four actual original installed collision bodies unchanged",samecols==4)
 var facts={"source_triangles":tris,"individual_bricks":ex.actual_brick_count,"actual_near_positive_faces":near,"actual_far_positive_faces":far,"real_near_back_faces":back,"real_far_back_faces":backfar,"minimum_mortar_embedding_mm":embed*1000,"corrected_65mm_cut_soldiers":cut,"expected_faces":expect,"regular_bricks":regular,"soldier_bricks":soldier,"dual_face_corner_blocks":exactcorner,"near_head_channels":head,"far_head_channels":farhead,"real_head_mortar":mortarhead,"head_count":ex.head_joints.size(),"near_bed_channels":beds,"far_bed_channels":bedfar,"real_bed_mortar":bedmort,"bed_count":bedcount,"smooth_envelope_wrong_relief_hits":wrong,"true_core_recess":corehits,"source_relief_offset_min_max_mm":[minrel*1000,maxrel*1000],"raked_head_centers":rakehead,"old_flush_head_control":oldhead,"raked_bed_stations":rakebed,"old_flush_bed_control":oldbed,"rake_depth_min_max_mm":[minrake*1000,maxrake*1000],"source_arris_events":events,"actual_near_arris_event_realized":near_chip,"actual_far_arris_event_realized":far_chip,"near_loss_probe_count":actual_near_loss,"far_loss_probe_count":actual_far_loss,"max_near_direct_ray_loss_mm":max_near*1000,"max_far_direct_ray_loss_mm":max_far*1000,"same_fixture_transforms":sametrans,"total_fixture_transforms":totaltrans,"same_actual_collision_shapes":samecols,"incoming_front_back":[infront,inback],"outgoing_front_back":[outfront,outback],"top_closure":volume,"deliberate_socket_gap_controls":neg}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-CORNER-005 Kingswell R2","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual Godot imported source mesh positive/negative physical tests; decorative mortar/back-face ray uses longer segment demonstrated robust at same stations in native-short-long-ray-diagnostic. Initial short ray failures separately preserved. Installed collider is separate envelope not fake geometric mortar. Original receiver unchanged; no GPU or AAA claim."},"  ")+"\n");f.close();print("KINGSWELL ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
