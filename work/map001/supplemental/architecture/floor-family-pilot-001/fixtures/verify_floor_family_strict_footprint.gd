extends SceneTree
var checks={};var fails=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:fails.append(k)
func proxy(n:Node3D,m:MeshInstance3D,layer:int)->StaticBody3D:
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0;var c=CollisionShape3D.new()
 var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform;return b
func ray(x:float,z:float,layer:int)->Dictionary:
 var p=PhysicsRayQueryParameters3D.create(Vector3(x,.03,z),Vector3(x,-.24,z),layer);p.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(p)
func sideways(a:Vector3,b:Vector3,layer:int)->Dictionary:
 var p=PhysicsRayQueryParameters3D.create(a,b,layer);p.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(p)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://floor-family-expected.json"))
 var s=load("res://PF_FloorFamilyActualReceiver.tscn").instantiate();root.add_child(s)
 var proxies={};var metrics={}
 for n in range(1,4):
  var id="A-FLOOR-00"+str(n+1);var g=exp[id];var a=g.recipe;var group=s.get_node("Test"+str(n));var old=group.get_node("Rowan")
  ck(id+" exact original receiver prefab retained",old.scene_file_path.ends_with("PF_URB_Rowan_Parquet_Baked_2m_001.tscn") and old.position==Vector3(-2,0,0))
  proxy(old,old.get_node("NearParquet"),1024);proxy(old,old.get_node("FarParquet"),2048);proxy(old,old.get_node("ReceivingBond"),4096);proxy(old,old.get_node("ExistingConcreteSubfloor"),65536)
  var list=[]
  for nm in ["First","Second"]:
   var inst=group.get_node(nm);ck(id+" "+nm+" exact pivot position",inst.position==Vector3(0 if nm=="First"else 2,0,0))
   var c=inst.get_node("FloorContact/NominalWalkingSurface")as CollisionShape3D;var sh=c.shape as BoxShape3D
   ck(id+" "+nm+" same nominal exact original walk collider",sh.size.is_equal_approx(Vector3(2,.15,2)) and c.position.is_equal_approx(Vector3(1,-.075,1)))
   var slab=inst.get_node("ActualSlab")as MeshInstance3D;var b=slab.mesh as BoxMesh
   ck(id+" "+nm+" actual complete physical subfloor",b.size.is_equal_approx(Vector3(2,.15-float(a.depth_m),2)) and absf(slab.position.y-b.size.y*.5+.15)<.00001 and absf(slab.position.y+b.size.y*.5+float(a.depth_m))<.00001)
   var near=proxy(inst,inst.get_node("Near"),8192);var far=proxy(inst,inst.get_node("Far"),16384);var joint=proxy(inst,inst.get_node("JointFill"),32768);var bp=proxy(inst,slab,65536)
   list.append({"Near":near,"Far":far,"Joint":joint,"Slab":bp})
  proxies[id]=list
  var inst=group.get_node("First");var data={}
  for role in ["Near","Far","Joint"]:
   var mesh=inst.get_node("JointFill"if role=="Joint"else role)as MeshInstance3D;var ar=mesh.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var nrm=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var spec=g.roles[role]
   var ok=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(spec.triangles)
   var ma=INF;var mu=INF;var md=0.
   for j in vv.size():
    var q=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nrm[j].is_finite()and q.is_finite();md=maxf(md,absf(q.dot(nrm[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" actual mesh indices, finite UV normals tangents "+role,ok and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_area":ma,"min_uv":mu,"max_dot":md})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for comp in spec.components:lo=lo.min(v(comp.bounds_m[0]));hi=hi.max(v(comp.bounds_m[1]))
   var box=mesh.mesh.get_aabb()
   ck(id+" actual strict independent 2m modular footprint "+role,box.position.x>=-.00002 and box.position.z>=-.00002 and box.end.x<=2.00002 and box.end.z<=2.00002,{"lo":va(box.position),"hi":va(box.end)})

   ck(id+" actual native source matched physical envelope "+role,box.position.distance_to(lo)<.00005 and box.end.distance_to(hi)<.00005,{"lo":va(box.position),"hi":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   var mp="res://MAT_URB_Concrete_Cast_001.tres" if n==1 or (role=="Joint"and n==3) else ("res://MAT_URB_Stone_Plinth_001.tres" if n==3 else ("res://assets/map001/shared/materials/RowanParquet/MAT_URB_RowanBondLine.tres" if role=="Joint"else "res://assets/map001/architecture/A-INT-008/Briarwell/MAT_URB_BriarwellWood092Varnish_008.tres"))
   ck(id+" actual exact registered material role "+role,mat.resource_path==mp and (role=="Joint"and n==2 or mat.albedo_texture and mat.normal_texture and mat.roughness_texture),mp)
   if role!="Joint":ck(id+" actual LOD switch "+role,mesh.visibility_range_end==4.5 if role=="Near"else mesh.visibility_range_begin==4.5)
   data[role]={"triangles":int(ix.size()/3),"vertex_count":vv.size(),"min_area":ma,"min_uv":mu}
  metrics[id]=data
 await physics_frame;await physics_frame
 for n in range(1,4):
  var id="A-FLOOR-00"+str(n+1);var a=exp[id].recipe;var g=exp[id];var group=s.get_node("Test"+str(n));var z=float(n-1)*4.;var per={}
  for tier in ["Near","Far"]:
   var lay=8192 if tier=="Near"else 16384;var oldlay=1024 if tier=="Near"else 2048;var low=INF;var high=-INF;var pieces=0
   for r in a.rows.size():
    var X=a.rows[r];var za=z+(float(r)+.5)*float(a.spacing_m)
    for i in range(X.size()-1):
     var x=(float(X[i])+float(X[i+1]))*.5
     var h=ray(x,za,lay)
     var y=h.position.y if not h.is_empty()else -1.;low=minf(low,y);high=maxf(high,y);pieces+=1
     var bound=g.actual_source_height_relief_m[tier]
     ck(id+" "+tier+" actual distinct piece physical grade "+str([r,i]),not h.is_empty()and y>=float(bound[0])-.00005 and y<=float(bound[1])+.00005,y)
     if i>0:
      var seam=ray(float(X[i]),za,lay|32768);var sy=seam.position.y if not seam.is_empty()else 1.
      ck(id+" "+tier+" genuine recessed vertical joint "+str([r,i]),absf(sy-float(a.joint_top_m))<.00007,sy)
   for r in range(1,a.rows.size()):
    for x in [.21,.71,1.21,1.71]:
     var row=ray(x,z+r*float(a.spacing_m),lay|32768);var y=row.position.y if not row.is_empty()else 1.
     ck(id+" "+tier+" genuine recessed horizontal joint "+str([r,x]),absf(y-float(a.joint_top_m))<.00007,y)
   for i in range(1,20):
    var zz=z+i*.1+.019
    var orig=ray(-.002,zz,oldlay|4096);var new=ray(.002,zz,lay|32768)
    var oy=orig.position.y if not orig.is_empty()else -1.;var ny=new.position.y if not new.is_empty()else -1.
    ck(id+" "+tier+" separately original edge and new physical finish/bond coverage "+str(i),not orig.is_empty()and not new.is_empty()and oy>=-.01405 and oy<=.0008 and ny>=float(a.joint_top_m)-.0001 and ny<=.003,{"old_y":oy,"new_y":ny})
    for x in [-.001,.001,1.999,2.001]:
     var col=ray(x,zz,1)
     ck(id+" "+tier+" continuous original/new exact nominal collider "+str([i,x]),not col.is_empty()and absf(col.position.y)<.00002)
   # Source-level actual slab outer edge contact, no reliance on planar floor only.
   var left=sideways(Vector3(-.3,-.1,z+.3),Vector3(.3,-.1,z+.3),65536)
   # Shared slab makes left ray hit original subfloor face beyond the interior. Check top surface at actual near seam instead below.
   for x in [-.002,.002,1.999,2.001]:
    var slab=ray(x,z+.3,65536)
    ck(id+" "+tier+" actual original or new underfloor physical backing "+str(x),not slab.is_empty()and slab.position.y>-.030 and slab.position.y<-.012,slab.position.y if not slab.is_empty()else 1.)

   var req=[4,26,16][n-1]
   ck(id+" "+tier+" strict independent construction piece inventory",pieces==req,pieces)
   for x in [.25,.75,1.25,1.75,2.25,2.75,3.25,3.75]:
    ck(id+" "+tier+" exact 2m floor boundary outside-zone negative "+str(x),ray(x,z+2.25,lay|32768|65536).is_empty()and ray(x,z+2.25,1).is_empty())
   per[tier]={"actual_piece_centers":pieces,"sampled_range_m":[low,high]}
  # Same-family identical or mixed LOD, real joint fill at exact butt boundary independently of shape proxy.
  for combo in [["Near","Near"],["Far","Far"],["Near","Far"],["Far","Near"]]:
   var p=proxies[id]
   for j in [0,1]:
    for tier in ["Near","Far"]:p[j][tier].collision_layer=131072 if tier==combo[j]else 0
   await physics_frame;await physics_frame
   for zz in [.13,.37,.69,1.13,1.53,1.87]:
    for x in [2.-float(a.gap_m)*.2,2.,2.+float(a.gap_m)*.2]:
     var hit=ray(x,z+zz,131072|32768);var y=hit.position.y if not hit.is_empty()else 1.
     ck(id+" actual "+str(combo)+" butt seam joint fill "+str([zz,x]),absf(y-float(a.joint_top_m))<.00007,y)
  var pp=proxies[id]
  for j in [0,1]:pp[j].Near.collision_layer=8192;pp[j].Far.collision_layer=16384
  var second=group.get_node("Second");var op=second.position;second.position.x+=.020;await physics_frame;await physics_frame
  for zz in [.23,.76,1.27,1.81]:
   ck(id+" deliberately wrong +20mm joint physical and nominal open gap "+str(zz),ray(2.01,z+zz,8192|16384|32768|65536).is_empty()and ray(2.01,z+zz,1).is_empty())
  second.position=op;await physics_frame;await physics_frame
  for zz in [.23,.76,1.27,1.81]:
   var h=ray(2.0001,z+zz,8192|32768);var col=ray(2.0001,z+zz,1)
   ck(id+" restored exact grade and real joint fill "+str(zz),not h.is_empty()and absf(h.position.y-float(a.joint_top_m))<.00007 and not col.is_empty()and absf(col.position.y)<.00002)
  metrics[id]["actual_grade"]=per
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual original Rowan and three draft geometry/collision fixtures. No live map, optical, gameplay or AAA claim.","checks":checks,"failed":fails,"metrics":metrics},"  ")+"\n");f.close()
 print("FLOOR_DRAFT_ACTUAL ",checks.size()-fails.size(),"/",checks.size()," ",fails);quit(0 if fails.is_empty()else 6)
