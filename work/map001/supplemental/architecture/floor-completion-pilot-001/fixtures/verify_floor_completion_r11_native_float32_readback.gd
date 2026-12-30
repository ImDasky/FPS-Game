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
 for i in range(240):
  var q=Vector2(target.x-b.position.x,target.z-b.position.z);var dist=q.length();var d=q.normalized()*minf(1.,dist*1.85)if dist>.012 else Vector2.ZERO
  b.step_motion(1./60.,Vector2(d.x,-d.y));ticks+=1
  if b.is_on_floor():ground+=1
  if i%10==0:samples.append([i,b.position.x,b.position.y,b.position.z,b.is_on_floor()])
  await physics_frame
  if dist<.03 and Vector2(b.velocity.x,b.velocity.z).length()<.08:break
 var e=Vector2(target.x-b.position.x,target.z-b.position.z).length();var h=absf(target.y-b.position.y)
 return {"target":va(target),"end":va(b.position),"ticks":ticks,"grounded":ground,"horizontal_error":e,"height_error":h,"pass":e<.035 and h<.025 and ground>=ticks-6 and ticks<240,"route_samples":samples}
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://floor-completion-expected-r11.json"));var scene=load("res://PF_FloorCompletionActualReceiverR11.tscn").instantiate();root.add_child(scene);var metrics={};var edges={}
 ck("actual original unchanged controller",FileAccess.get_sha256("res://player/relay_player.gd")=="1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"and FileAccess.get_sha256("res://player/relay_player.tscn")=="6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6")
 for i in range(1,3):
  var id="A-FLOOR-00"+str(i+4);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var stats={}
  for k in ["OldLeft","OldBack"]:
   var old=group.get_node(k);ck(id+" "+k+" exact original Harecroft receiver",FileAccess.get_sha256(old.scene_file_path)=="892864dad8dce7afe82b128fcd7f6aa3852fea2bb9faeb8284bd6ba67b16e165")
   for t in ["Near","Far"]:proxy(old,old.get_node(t),1024 if t=="Near"else 2048)
   for t in ["ActualSlab","JointFill"]:proxy(old,old.get_node(t),4096)
  for j in range(2):
   var d=group.get_node("Draft"if j==0 else "SecondDraft");var body=d.get_node("FloorContact")as StaticBody3D;var col=body.get_node("NominalWalkingSurface")as CollisionShape3D
   ck(id+" "+str(j)+" exact nominal collision independent physical art",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==1 and col.shape.size.is_equal_approx(Vector3(2,.15,2)) and col.position.is_equal_approx(Vector3(1,-.075,1)))
   var backing=d.get_node("ActualBacking");ck(id+" "+str(j)+" true recessed substrate not hidden relief",backing.mesh.size.is_equal_approx(Vector3(2,.138,2))and absf(backing.position.y+backing.mesh.size.y/2.+.012)<.00001)
   proxy(d,backing,8192*(1 if j==0 else 32))
   for k in g.roles:
    var m=d.get_node(k)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nn=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var rec=g.roles[k]
    var l=(16384 if k in ["Collar","Plates"]else(32768 if k in ["DistantCollar","Treads"]else 65536))*(1 if j==0 else 32);proxy(d,m,l)
    var ok=vv.size()==uv.size()and vv.size()==nn.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles);var ma=INF;var mu=INF;var md=0.
    for q in vv.size():
     var p=Vector3(tan[q*4],tan[q*4+1],tan[q*4+2]);ok=ok and vv[q].is_finite()and uv[q].is_finite()and nn[q].is_finite()and p.is_finite();md=maxf(md,absf(p.dot(nn[q])))
    for q in range(0,ix.size(),3):
     var p=ix[q];var b=ix[q+1];var c=ix[q+2];ma=minf(ma,(vv[b]-vv[p]).cross(vv[c]-vv[p]).length()*.5);mu=minf(mu,absf((uv[b]-uv[p]).cross(uv[c]-uv[p]))*.5)
    ck(id+" "+str(j)+" "+k+" actual native source UV/normals/tangents",ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"maxdot":md})
    var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
    for c in rec.components:lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
    var box=m.mesh.get_aabb();ck(id+" "+str(j)+" "+k+" exact actual source bounds and hard 2m footprint",box.position.distance_to(lo)<.00006 and box.end.distance_to(hi)<.00006 and box.position.x>=-.00002 and box.end.x<=2.00002 and box.position.z>=-.00002 and box.end.z<=2.00002 and box.position.y>=-.01202 and box.end.y<=.00202,[va(box.position),va(box.end)])
    var mat=m.material_override as StandardMaterial3D;var want={"stone":"MAT_URB_Stone_Plinth_001.tres","metal":"MAT_URB_Zinc_Weathered_001.tres","tile_far":"MAT_Bramridge_FlatFallback.tres"}[rec.material]
    ck(id+" "+str(j)+" "+k+" actual existing PBR role",mat.resource_path.ends_with(want)and mat.albedo_texture and mat.normal_texture and mat.roughness_texture)
    if k=="Collar":ck(id+" actual shared dense collar visible through Far cutoff "+str(j),m.visibility_range_end==26.)
    if k.begins_with("Distant"):ck(id+" actual distant replacement range "+str(j)+k,m.visibility_range_begin==26. and m.visibility_range_end==0.)
    if k=="Treads":ck(id+" actual near-only physically modeled tread "+str(j),m.visibility_range_end==4.5)
    if k=="Plates":ck(id+" actual shared plate body visible at all distances "+str(j),m.visibility_range_begin==0. and m.visibility_range_end==0.)
    if j==0:stats[k]={"triangles":int(ix.size()/3),"native_vertices":vv.size()}
    if j==0 and k in ["Collar","DistantCollar","DistantTile"]:
     var raw=[]
     for q in vv.size():
      if vv[q].y>-.006 and (absf(vv[q].x-.1525)<.000002 or absf(vv[q].x-1.8475)<.000002 or absf(vv[q].z-.1525)<.000002 or absf(vv[q].z-1.8475)<.000002):raw.append({"position":va(vv[q]),"uv":[uv[q].x,uv[q].y]})
     edges[k]=raw
   if a.kind=="tile":
    var sums={"Near":0,"Far":0}
    for r in g.reused_original_source:
     var m=d.get_node(r.node)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var ix=ar[Mesh.ARRAY_INDEX];sums[r.tier]+=int(ix.size()/3);var tier=r.tier
     var ok=FileAccess.get_sha256("res://"+r.runtime_source)==r.actual_source_sha256 and m.position.is_equal_approx(Vector3(.1525,0,.1525)) and m.mesh.resource_path=="res://"+r.runtime_source
     var want="MAT_Bramridge_Physical.tres" if tier=="Near"else "MAT_Bramridge_FlatFallback.tres"
     ck(id+" "+str(j)+" "+r.node+" original exact source and correct tier material/placement",ok and m.material_override.resource_path.ends_with(want) and m.material_override.albedo_texture and m.material_override.normal_texture)
     ck(id+" "+str(j)+" "+r.node+" exact original near/far versus distant LOD range",m.visibility_range_end==PackedFloat32Array([2.2])[0] if tier=="Near"else(m.visibility_range_begin==PackedFloat32Array([2.2])[0] and m.visibility_range_end==26.))
     proxy(d,m,(131072 if tier=="Near"else 262144)*(1 if j==0 else 32))
     if j==0:
      if not edges.has(tier):edges[tier]=[]
      for q in vv.size():
       if absf(vv[q].x)<.000002 or absf(vv[q].x-1.695)<.000002 or absf(vv[q].z)<.000002 or absf(vv[q].z-1.695)<.000002:
        edges[tier].append({"position":va(vv[q]+m.position),"uv":[uv[q].x,uv[q].y]})
    ck(id+" "+str(j)+" actual exact original reused mesh triangle counts",sums.Near==30940 and sums.Far==6156,sums)
  metrics[id]=stats
 await physics_frame;await physics_frame
 for i in range(1,3):
  var id="A-FLOOR-00"+str(i+4);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var X=(i-1)*8.;var d=group.get_node("Draft");var d2=group.get_node("SecondDraft");var data={}
  for t in ["Near","Far"]:
   var old=(1024 if t=="Near"else 2048)|4096;var l=16384;var vals=[]
   for p in [.125,.25,.375,.625,.75,.875,1.125,1.25,1.375,1.625,1.75,1.875]:
    for ax in ["X","Z"]:
     var p0=Vector3(X-.001,.03,p)if ax=="X"else Vector3(X+p,.03,-.001);var p1=Vector3(X+.001,.03,p)if ax=="X"else Vector3(X+p,.03,.001)
     var a0=ray(p0,p0-Vector3(0,.13,0),old);var b0=ray(p1,p1-Vector3(0,.13,0),l);var ok=not a0.is_empty()and not b0.is_empty();var h=(b0.position.y-a0.position.y)*1000. if ok else -10.;vals.append(h)
     ck(id+" "+t+" actual same frozen old depressed edge "+ax+" "+str(p),ok and absf(h)<.15,h)
     var in0=Vector3(X-.08,-.08,p)if ax=="X"else Vector3(X+p,-.08,-.08);var out0=Vector3(X+.08,-.08,p)if ax=="X"else Vector3(X+p,-.08,.08)
     var o=ray(out0,in0,old);var n=ray(in0,out0,8192);var gap=(n.position.x-o.position.x)*1000. if ax=="X"and not o.is_empty()and not n.is_empty()else((n.position.z-o.position.z)*1000. if not o.is_empty()and not n.is_empty()else 10.)
     ck(id+" "+t+" actual backing physical end plane butt "+ax+" "+str(p),absf(gap)<.10,gap)
   data[t]={"actual_outer_depressed_rim_delta_mm_minmax":[vals.min(),vals.max()]}
  for t in ["Near","Far"]:
   var l=131072 if t=="Near"else 262144
   if a.kind=="tile":
    # Actual separate original registered relief remains visible above true substrate; no source geometry rescaled or cap hiding grooves.
    for xx in [.19,.32,.55,.78,1.01,1.24,1.47,1.70]:
     for zz in [.21,.43,.65,.87,1.09,1.31,1.53,1.75]:
      var h=ray(Vector3(X+xx,.03,zz),Vector3(X+xx,-.02,zz),l);var b=ray(Vector3(X+xx,.03,zz),Vector3(X+xx,-.02,zz),8192);var ok=not h.is_empty()and not b.is_empty()
      ck(id+" "+t+" actual original relief above recessed backing "+str([xx,zz]),ok and h.position.y-b.position.y>.008 and h.position.y-b.position.y<.015,[null if h.is_empty()else h.position.y,null if b.is_empty()else b.position.y])
   else:
    for z in [.125,.375,.625,.875,1.125,1.375,1.625,1.875]:
     for x0 in [.5,1.0,1.5]:
      var gap=ray(Vector3(X+x0,.03,z),Vector3(X+x0,-.02,z),16384);var plate=ray(Vector3(X+x0+.02,.03,z),Vector3(X+x0+.02,-.02,z),16384);var sub=ray(Vector3(X+x0,.03,z),Vector3(X+x0,-.02,z),8192)
      ck(id+" "+t+" real 3mm plate joint no flat painted fill "+str([x0,z]),gap.is_empty()and not plate.is_empty()and not sub.is_empty()and absf(plate.position.y)<.0001 and absf(sub.position.y+.012)<.0001)
    for xx in [.085,.195,.585,.695,1.085,1.195,1.585,1.695]:
     for zz in [.085,.195,.585,.695,1.085,1.195,1.585,1.695]:
      var h=ray(Vector3(X+xx,.03,zz),Vector3(X+xx,-.01,zz),32768);var b=ray(Vector3(X+xx,.03,zz),Vector3(X+xx,-.01,zz),16384)
      ck(id+" "+t+" genuine manufactured raised geometry not just normal "+str([xx,zz]),not h.is_empty()and not b.is_empty()and absf(h.position.y-b.position.y-.0018)<.0001)
  # Complete old nominal floor -> two new modules physically connected, no footprint beyond original exact 2m design.
  for z in [.15,.35,.65,.85,1.15,1.35,1.65,1.85]:
   var l0=16384|8192;var l1=(16384|8192)*32
   var a0=ray(Vector3(X+2.08,-.08,z),Vector3(X+1.92,-.08,z),l0);var b0=ray(Vector3(X+1.92,-.08,z),Vector3(X+2.08,-.08,z),l1)
   var q0=ray(Vector3(X+1.999,.03,z),Vector3(X+1.999,-.02,z),16384);var q1=ray(Vector3(X+2.001,.03,z),Vector3(X+2.001,-.02,z),16384*32)
   ck(id+" actual pair module physical rim and backing seam "+str(z),not a0.is_empty()and not b0.is_empty()and not q0.is_empty()and not q1.is_empty()and absf(a0.position.x-b0.position.x)<.0001 and absf(q0.position.y-q1.position.y)<.00015)
  var op=d2.position;d2.position.x+=.020;await physics_frame;await physics_frame
  ck(id+" actual deliberate +20mm module gap negative",ray(Vector3(X+2.01,.03,.8),Vector3(X+2.01,-.1,.8),16384|8192|(16384|8192)*32).is_empty());d2.position=op;await physics_frame;await physics_frame
  ck(id+" actual restored physical module seam",not ray(Vector3(X+2.01,.03,.8),Vector3(X+2.01,-.1,.8),16384|8192|(16384|8192)*32).is_empty())
  var p=player(group,Vector3(-1.2,.03,1.));await physics_frame;await physics_frame
  for j in range(10):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
  var legs=[]
  for target in [Vector3(.8,0,1.),Vector3(3.2,0,1.),Vector3(-1.2,0,1.)]:legs.append(await step_to(p,target))
  for j in legs.size():ck(id+" actual original unchanged controller crossing leg "+str(j),legs[j].pass,[legs[j].grounded,legs[j].ticks,legs[j].height_error])
  p.queue_free();await process_frame
  metrics[id]["fit"]=data;metrics[id]["actual_controller_legs"]=legs
 var file=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);file.store_string(JSON.stringify({"scope":"Actual original floor receiver, native physical source and original unchanged detached player controller. Final optics/GPU/whole art not approved.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");file.close()
 var edgefile=FileAccess.open(OS.get_cmdline_user_args()[1],FileAccess.WRITE);edgefile.store_string(JSON.stringify(edges)+"\n");edgefile.close()
 print("FLOOR_FINAL_NATIVE ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
