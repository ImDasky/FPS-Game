extends SceneTree
var tests:Dictionary={}
var bad:Array=[]
func ck(n:String,k:bool):
 tests[n]=k
 if not k:bad.append(n)
func _initialize():run.call_deferred()
func proxy(r:Node3D,m:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0
 var s=CollisionShape3D.new();var q=m.mesh.create_trimesh_shape();q.backface_collision=true;s.shape=q;b.add_child(s);r.add_child(b);b.global_transform=m.global_transform
func ray(a:Vector3,b:Vector3,bit:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func line(new:Node3D,a:Vector3,b:Vector3,bit:int):return ray(new.to_global(a),new.to_global(b),bit)
func local(new:Node3D,q:Dictionary):return new.to_local(q.position)
func mm(a:float,b:float):return absf(a-b)*1000.
func rg(a:Array):return [a.min(),a.max()] if a.size()else []
func run():
 var r=load("res://PF_BrackenwellOriginalBriarwellReceiver_006.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var n=r.get_node("Brackenwell");var i=r.get_node("Incoming");var o=r.get_node("Outgoing")
 ck("actual original 2m wings preserve exact source and world transform",i.scene_file_path==o.scene_file_path and i.scene_file_path.contains("Briarwell")and n.position.distance_to(i.to_global(Vector3(2,0,0)))<.000001 and o.position.distance_to(n.to_global(Vector3(.5,0,.5)))<.000001 and o.rotation.y< -1.57)
 var counts={}
 for t in range(2):
  var g="Near"if t==0 else"Far";var ct=0
  for q in ["Wood","Plaster","Core"]:
   var nd=n.get_node(q if q=="Core"else g+"/"+q)as MeshInstance3D;var arr=nd.mesh.surface_get_arrays(0);var v=arr[Mesh.ARRAY_VERTEX];var u=arr[Mesh.ARRAY_TEX_UV];var nn=arr[Mesh.ARRAY_NORMAL];var ix=arr[Mesh.ARRAY_INDEX];var good=v.size()==u.size()and nn.size()==v.size()and arr[Mesh.ARRAY_TANGENT].size()==v.size()*4
   for k in v.size():good=good and v[k].is_finite()and nn[k].is_finite()and u[k].is_finite()and nn[k].length()>.99
   ck("actual new authored indexed geometry finite and UV/normal/tangent %s%s"%[q,g],good);ct+=ix.size()/3
   var mat=nd.material_override;ck("actual unchanged original PBR material refs %s%s"%[q,g],mat is StandardMaterial3D and mat.albedo_texture and mat.normal_enabled and mat.normal_texture and mat.roughness_texture and mat==i.get_node("Visual/Core"if q=="Core"else"Visual/"+q+g).material_override)
   if q!="Core":ck("existing 5m visibility range convention %s%s"%[q,g],nd.visibility_range_end==5. if t==0 else nd.visibility_range_begin==5.)
  counts[g]=ct
  proxy(r,n.get_node(g+"/Wood"),2<<t);proxy(r,n.get_node(g+"/Plaster"),8<<t)
  proxy(r,i.get_node("Visual/Wood"+g),64<<t);proxy(r,i.get_node("Visual/Plaster"+g),256<<t)
  proxy(r,o.get_node("Visual/Wood"+g),2048<<t);proxy(r,o.get_node("Visual/Plaster"+g),8192<<t)
 ck("new asset near/far triangle count matches authored actual native arrays",counts.Near==9308 and counts.Far==1976)
 proxy(r,n.get_node("Core"),32);proxy(r,i.get_node("Visual/Core"),1024);proxy(r,o.get_node("Visual/Core"),32768)
 proxy(r,r.get_node("ExistingRoof/Common/Base"),65536)
 r.get_node("ExistingRoof/StructuralStatic").collision_layer=131072
 for a in range(2):
  for b in range(2):
   var f=r.get_node("Floor%d_%d"%[a,b]);f.get_node("FloorContact").collision_layer=262144
 n.get_node("StaticCorner").collision_layer=524288;i.get_node("Collision").collision_layer=1048576;o.get_node("Collision").collision_layer=2097152
 await physics_frame;await physics_frame
 var axes=[0,1];var seam=[]
 # At the precise actual source mating plane, the two separately closed solids share contact but no beyond-socket geometry.
 for holder in axes:
  for role in ["Core","Plaster","Wood"]:
   var positions=[[.40,.06],[1.81,.06],[2.62,.09]] if role=="Core"else [[.45,.004],[1.42,.004],[2.25,.004],[1.42,.125],[1.81,.125],[2.62,.125]] if role=="Plaster" else [[.04,.139],[.12,.135],[.51,.135],[.93,.136],[.995,.157],[1.005,.161]]
   for p in positions:
    var y=p[0];var d=p[1]
    var a=Vector3(-.012,y,d)if holder==0 else Vector3(.5-d,y,.488)
    var b=Vector3(.012,y,d)if holder==0 else Vector3(.5-d,y,.512)
    for lt in [0,1]:
     for rt in [0,1]:
      var newbit=32 if role=="Core"else (8<<rt)if role=="Plaster"else(2<<rt)
      var oldbit=(1024 if role=="Core"else(256<<lt)if role=="Plaster"else(64<<lt))if holder==0 else (32768 if role=="Core"else(8192<<lt)if role=="Plaster"else(2048<<lt))
      var g=line(n,a,b,newbit) if holder==0 else line(n,b,a,newbit);var w=line(n,b,a,oldbit) if holder==0 else line(n,a,b,oldbit)
      var good=not g.is_empty()and not w.is_empty()
      if good:
       var aa=local(n,g);var bb=local(n,w);seam.append(aa.distance_to(bb)*1000.);good=aa.distance_to(bb)<.0004 and (absf(aa.x)<.0004 if holder==0 else absf(aa.z-.5)<.0004)
      if not good and holder==0:print("SOCKET_DIAGNOSTIC ",role," ",y," ",d," ",lt,rt," new ",local(n,g)if not g.is_empty()else "none"," old ",local(n,w)if not w.is_empty()else "none")
      ck("actual true shared closed socket %d %s %.3f %.3f %d%d"%[holder,role,y,d,lt,rt],good)
 # Real, tactile separate modeled cap/skirt and actual field relief at reentrant inside corner.
 var actual_miter=[]
 for t in [0,1]:
  for p in [[.04,.154],[.12,.151],[.51,.151],[.93,.151],[1.005,.176],[1.014,.174]]:
   var y=p[0];var d=p[1]
   var q=line(n,Vector3(.18,y,.32),Vector3(.47,y,.03),2<<t)
   var good=not q.is_empty()
   if good:
    var v=local(n,q);actual_miter.append(mm(v.z,d));good=absf(v.z-d)<.001 and absf(v.x-(.5-d))<.001
   ck("actual physical wrapped wood profile at interior miter %.3f tier %d"%[y,t],good)
 for j in [0,1]:
  for xx in [.11,.22,.28]:
   for y in [.35,.53,.72]:
    # Measure same molded panel inner field, distinct from true surrounding half-stile.
    var a=Vector3(xx,y,.24)if j==0 else Vector3(.26,y,.5-xx)
    var b=Vector3(xx,y,.10)if j==0 else Vector3(.43,y,.5-xx)
    for t in [0,1]:
     var q=line(n,a,b,2<<t)
     var ok=not q.is_empty()
     if ok:
      var z=local(n,q);var d=z.z if j==0 else .5-z.x;ok=d>.135 and d<.153
     ck("actual separately molded physical field in leg %d %.2f %.2f tier%d"%[j,xx,y,t],ok)
 # Actual exact nominal collision sockets with both original wall bodies.
 for j in [0,1]:
  for p in [[.6,.1],[1.7,.1],[.03,.157],[.994,.167]]:
   var y=p[0];var d=p[1];var a=Vector3(-.012,y,d)if j==0 else Vector3(.5-d,y,.488);var b=Vector3(.012,y,d)if j==0 else Vector3(.5-d,y,.512)
   var q=line(n,a,b,524288)if j==0 else line(n,b,a,524288);var w=line(n,b,a,1048576)if j==0 else line(n,a,b,2097152)
   ck("actual original static collision continuity %d %.3f %.3f"%[j,y,d],not q.is_empty()and not w.is_empty()and q.position.distance_to(w.position)<.0004)
 # Actual roof underside and floor footprint contact for the new L module only; no claim of complete room/other wings.
 var contact=[]
 for p in [[.03,.06],[.11,.06],[.23,.06],[.38,.06],[.44,.18],[.44,.29],[.44,.40],[.44,.46]]:
  var x=p[0];var z=p[1]
  var a=line(n,Vector3(x,3.1,z),Vector3(x,2.8,z),32);var b=line(n,Vector3(x,2.8,z),Vector3(x,3.1,z),65536);var c=line(n,Vector3(x,-.1,z),Vector3(x,.1,z),524288);var d=line(n,Vector3(x,.15,z),Vector3(x,-.2,z),262144)
  var good=not a.is_empty()and not b.is_empty()and not c.is_empty()and not d.is_empty()
  if good:contact.append(a.position.distance_to(b.position)*1000.);good=absf(a.position.y-b.position.y)<.0005 and absf(c.position.y-d.position.y)<.0005
  ck("actual original roof and floor support new L core %.2f %.2f"%[x,z],good)
 ck("real concave room interior remains clear and no generic corner box fills it",line(n,Vector3(.23,2.7,.30),Vector3(.23,.1,.30),32|524288|8|16|2|4).is_empty())
 ck("intentional wrong side across incoming/outgoing socket new core does not overlap old core",line(n,Vector3(-.008,2.5,.06),Vector3(-.008,.1,.06),32).is_empty()and line(n,Vector3(.44,2.5,.508),Vector3(.44,.1,.508),32).is_empty())
 var result={"asset":"A-CORNER-006 Brackenwell","scope":"New actual 0.5m source reentrant corner fitted to two existing intact Briarwell walls on original roof and floor. Isolated native exact visual geometry/collision; not previous room correction, complete room, gameplay, structural or GPU proof.","engine":Engine.get_version_info().string,"checks":tests,"failed":bad,"metrics":{"visible_triangles":counts,"actual_socket_contact_mm_minmax":rg(seam),"actual_wrapped_miter_profile_error_mm_minmax":rg(actual_miter),"actual_original_roof_contact_mm_minmax":rg(contact)}}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("BRACKENWELL_NATIVE ",tests.size()-bad.size(),"/",tests.size()," ",bad," ",result.metrics);quit(0 if bad.is_empty()else 6)
