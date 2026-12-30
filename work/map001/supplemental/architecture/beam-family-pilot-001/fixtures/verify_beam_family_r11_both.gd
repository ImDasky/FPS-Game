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
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://beam-family-expected-r11-both.json"));var s=load("res://PF_BeamFamilyActualDetachedReceiverR11Both.tscn").instantiate();root.add_child(s);var metrics={}
 for i in range(1,4):
  var id="A-COLUMN_BEAM-00"+str(i+3);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var stats={}
  for j in range(2):
   var c=group.get_node("Ceiling"+str(j));ck(id+" exact original Cairnwell ceiling "+str(j),FileAccess.get_sha256(c.scene_file_path)=="045a27718d1595bd723349076bc02c432cada2d7e25088a55e784b62a0185ecb")
   for t in ["Near","Far"]:proxy(c,c.get_node(t+"/Slab"),1024 if t=="Near"else 2048)
  for j in range(4):
   var p=group.get_node("Pier"+str(j));ck(id+" exact original Ravenford pier "+str(j),FileAccess.get_sha256(p.scene_file_path)=="50e066e80640ee01bd6fe9684b4911602a896441d35b011e3845216de66e1ab5")
   for t in ["Near","Far"]:proxy(p,p.get_node(t),4096 if t=="Near"else 8192)
   var f=group.get_node("Floor"+str(j));ck(id+" exact original Harecroft floor "+str(j),FileAccess.get_sha256(f.scene_file_path)=="892864dad8dce7afe82b128fcd7f6aa3852fea2bb9faeb8284bd6ba67b16e165")
  for j in range(2):
   var d=group.get_node("Span"+str(j));var body=d.get_node("ActualMeshCollision")as StaticBody3D
   ck(id+" exact actual span datum "+str(j),d.position.is_equal_approx(Vector3(.65,2.819,j*4.)))
   ck(id+" actual static mesh collision count/layer "+str(j),body.get_child_count()==g.collision_outputs.size() and body.collision_layer==1 and body.collision_mask==0)
   for k in g.roles:
    var m=d.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[k]
    var l=(16384 if k=="Near"else(32768 if k=="Far"else 65536))*(1 if j==0 else 8)
    if k=="Shared":
     proxy(d,m,16384*(1 if j==0 else 8));proxy(d,m,32768*(1 if j==0 else 8))
    else:proxy(d,m,l)
    var ok=vv.size()==uv.size()and vv.size()==nn.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
    for n in vv.size():
     var pt=Vector3(tan[n*4],tan[n*4+1],tan[n*4+2]);ok=ok and vv[n].is_finite()and uv[n].is_finite()and nn[n].is_finite()and pt.is_finite();md=maxf(md,absf(pt.dot(nn[n])))
    for n in range(0,ix.size(),3):
     var p=ix[n];var q=ix[n+1];var r=ix[n+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
    ck(id+" "+str(j)+" "+k+" native source arrays",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"max_dot":md})
    var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
    for cc in rec.components:lo=lo.min(v(cc.bounds_m[0]));hi=hi.max(v(cc.bounds_m[1]))
    var box=m.mesh.get_aabb();ck(id+" "+str(j)+" "+k+" physical source bounds and hard 4m envelope",box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006 and box.position.x>=-.16002 and box.end.x<=.16002 and box.position.y>=-.00002 and box.end.y<=.18282 and box.position.z>=-.00002 and box.end.z<=4.00002,[va(box.position),va(box.end)])
    var mat=m.material_override as StandardMaterial3D;var want={"cast":"MAT_URB_Concrete_Cast_001.tres","wood":"MAT_URB_BriarwellWood092Varnish_008.tres","coat":"MAT_Frame_Powder.tres"}[rec.material]
    ck(id+" "+str(j)+" "+k+" exact original PBR maps",mat.resource_path.ends_with(want) and mat.albedo_texture and mat.normal_texture and mat.roughness_texture)
    if k in g.collision_outputs:
     var sh=body.get_node(k).shape as ConcavePolygonShape3D;ck(id+" "+str(j)+" "+k+" actual native collision exact Mesh.get_faces arrays",sh.backface_collision and sh.get_faces()==m.mesh.get_faces())
    if k in ["Near","Far"]:ck(id+" "+str(j)+" "+k+" LOD range",m.visibility_range_end==12. if k=="Near"else m.visibility_range_begin==12.)
    if k=="Shared":ck(id+" "+str(j)+" actual one shared 28 triangle mesh no unhelpful switch",m.visibility_range_begin==0. and m.visibility_range_end==0. and not d.has_node("Near") and not d.has_node("Far") and int(ix.size()/3)==28)
    if j==0:stats[k]={"triangles":int(ix.size()/3),"vertices":vv.size()}
  metrics[id]=stats
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-COLUMN_BEAM-00"+str(i+3);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(i));var x=(i-1)*8.+.65;var y=2.819;var s0=group.get_node("Span0");var s1=group.get_node("Span1");var data={}
  for t in ["Near","Far"]:
   var cl=1024 if t=="Near"else 2048;var pl=4096 if t=="Near"else 8192;var l=(16384 if t=="Near"else 32768)|65536;var top=[];var foot=[]
   for z in [.12,.20,.40,.8,1.2,1.6,2.,2.4,2.8,3.2,3.6,3.80,3.88]:
    for dx in [-.11,-.06,0.,.06,.11]:
     var c=ray(Vector3(x+dx,2.85,z),Vector3(x+dx,3.12,z),cl);var b=ray(Vector3(x+dx,3.1,z),Vector3(x+dx,2.77,z),l);var ok=not c.is_empty()and not b.is_empty();var delta=(b.position.y-c.position.y)*1000. if ok else -10.;top.append(delta)
     ck(id+" "+t+" physical span-to-original-soffit embed "+str([dx,z]),ok and delta>=-.10 and delta<2.4,delta)
   for z in [.20,3.80]:
    for dx in [-.09,0.,.09]:
     for dz in [-.08,0.,.08]:
      var p=ray(Vector3(x+dx,2.9,z+dz),Vector3(x+dx,2.7,z+dz),pl);var b=ray(Vector3(x+dx,2.7,z+dz),Vector3(x+dx,2.9,z+dz),l)
      var ok=not p.is_empty()and not b.is_empty();var delta=(p.position.y-b.position.y)*1000. if ok else -10.;foot.append(delta)
      ck(id+" "+t+" precise physical span-to-existing-pier top seat "+str([dx,z,dz]),ok and delta>=-.10 and delta<.70,delta)
   for z in [.2,1.,2.,3.,3.8]:
    for dx in [-.18,.18]:
     ck(id+" "+t+" hard outside 320mm span width "+str([dx,z]),ray(Vector3(x+dx,2.7,z),Vector3(x+dx,3.1,z),l).is_empty())
    if a.kind=="steel":
     ck(id+" "+t+" real open side-flange recess void "+str(z),ray(Vector3(x+.09,y+.06,z),Vector3(x+.09,y+.13,z),l).is_empty())
     var web=ray(Vector3(x+.18,y+.09,z),Vector3(x-.18,y+.09,z),l);ck(id+" "+t+" actual central web not false filled box "+str(z),not web.is_empty()and absf(web.position.x-x-.024)<.00025,null if web.is_empty()else web.position.x-x)
    if a.kind=="wood":
     var w=ray(Vector3(x,y-.05,z),Vector3(x,y+.07,z),l);var want=.0001 if z<.4 or z>3.6 else .020
     ck(id+" "+t+" actual separate lower shoe vs raised timber span "+str(z),not w.is_empty()and absf(w.position.y-y-want)<.00015,null if w.is_empty()else w.position.y-y)
   if a.kind=="cast":
    var side=[]
    for z in [.43,.83,1.23,1.63,2.03,2.43,2.83,3.23,3.63]:
     var h=ray(Vector3(x+.25,y+.082,z),Vector3(x,y+.082,z),l)
     if not h.is_empty():side.append((h.position.x-x)*1000.)
    ck(id+" "+t+" actual broad side physically modeled scan variation vs far macro",side.size()==9 and ((side.max()-side.min()>.05)if t=="Near"else(side.max()-side.min()<.05)),side)
   data[t]={"actual_soffit_embed_mm_minmax":[top.min(),top.max()],"actual_pier_embed_mm_minmax":[foot.min(),foot.max()]}
  # Same LOD and all mixed configurations, directly prove physical endpoint coverage with independent grids including timber edge near bevel.
  var samples=[Vector2(0,.04),Vector2(.04,.04),Vector2(-.04,.04),Vector2(0,.09),Vector2(.08,.16),Vector2(-.08,.16),Vector2(0,.175)]
  if a.kind=="wood":samples.append_array([Vector2(.132,.0215),Vector2(-.132,.0215),Vector2(.132,.181),Vector2(-.132,.181)])
  if a.kind=="steel":samples.append_array([Vector2(.09,.09),Vector2(-.09,.09),Vector2(.145,.09)])
  for tt in [["Near","Near"],["Far","Far"],["Near","Far"],["Far","Near"]]:
   var l0=(16384 if tt[0]=="Near"else 32768)|65536;var l1=(131072 if tt[1]=="Near"else 262144)|524288
   for p in samples:
    var a0=ray(Vector3(x+p.x,y+p.y,4.10),Vector3(x+p.x,y+p.y,3.90),l0)
    var a1=ray(Vector3(x+p.x,y+p.y,3.90),Vector3(x+p.x,y+p.y,4.10),l1)
    var ok=(a0.is_empty()and a1.is_empty())or(not a0.is_empty()and not a1.is_empty()and absf(a0.position.z-a1.position.z)<.00008)
    ck(id+" "+str(tt)+" actual same/mixed LOD end-profile continuity "+str(p),ok,[null if a0.is_empty()else a0.position.z,null if a1.is_empty()else a1.position.z])
  var op=s1.position;s1.position.z+=.020;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var l0=(16384 if t=="Near"else 32768)|65536;var l1=(131072 if t=="Near"else 262144)|524288
   var a0=ray(Vector3(x,y+.16,4.10),Vector3(x,y+.16,3.90),l0);var a1=ray(Vector3(x,y+.16,3.90),Vector3(x,y+.16,4.10),l1)
   ck(id+" "+t+" deliberate 20mm longitudinal gap actual source detects seam",not a0.is_empty()and not a1.is_empty()and absf(a1.position.z-a0.position.z-.020)<.00015)
  s1.position=op;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var l0=(16384 if t=="Near"else 32768)|65536;var l1=(131072 if t=="Near"else 262144)|524288
   var a0=ray(Vector3(x,y+.16,4.10),Vector3(x,y+.16,3.90),l0);var a1=ray(Vector3(x,y+.16,3.90),Vector3(x,y+.16,4.10),l1)
   ck(id+" "+t+" restored actual end seam",not a0.is_empty()and not a1.is_empty()and absf(a1.position.z-a0.position.z)<.00008)
  metrics[id]["fit"]=data
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Detached exact original visual/game-art modular receivers, physical source and collision validation only, not real engineering, native GPU art, live map or AAA.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close();print("BEAM_FAMILY_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
