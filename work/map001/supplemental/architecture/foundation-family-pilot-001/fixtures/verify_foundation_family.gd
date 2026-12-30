extends SceneTree
var checks={};var failures=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failures.append(k)
func proxy(p:Node3D,m:MeshInstance3D,layer:int)->StaticBody3D:
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0
 var c=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);p.add_child(b);b.global_transform=m.global_transform;return b
func ray(a:Vector3,b:Vector3,layer:int)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func v(a:Array)->Vector3:return Vector3(a[0],a[1],a[2])
func va(a:Vector3)->Array:return [a.x,a.y,a.z]
func capsule(x:float,z:float,mask:int)->bool:
 var s=CapsuleShape3D.new();s.radius=.30;s.height=1.70
 var q=PhysicsShapeQueryParameters3D.new();q.shape=s;q.transform=Transform3D(Basis.IDENTITY,Vector3(x,.90,z));q.collision_mask=mask
 return not root.world_3d.direct_space_state.intersect_shape(q,8).is_empty()
func go():
 var a=OS.get_cmdline_user_args()
 var expected=JSON.parse_string(FileAccess.get_file_as_string("res://foundation-family-expected.json"))
 var samples=JSON.parse_string(FileAccess.get_file_as_string(a[0]))
 var scene=load("res://PF_FoundationDraftActualReceiver.tscn").instantiate();root.add_child(scene)
 for name in ["StraightWall","CornerFront","CornerSide"]:
  var n=scene.get_node(name);proxy(n,n.get_node("Near/PiercedRenderedShell"),1024)
 var entry=scene.get_node("EntryWall");proxy(entry,entry.get_node("Near/SplayedOpeningShell"),1024)
 for m in entry.find_children("*","MeshInstance3D",true,false):
  if m.mesh and m.mesh.resource_path.contains("WicklowThreeWeatherstones_008.obj"):proxy(entry,m,8192)
 for name in ["StraightWalk","EntryWalk","CornerWalk"]:
  var n=scene.get_node(name)
  for m in n.get_node("Near").find_children("*","MeshInstance3D",true,false):
   if m.mesh:proxy(n,m,32768)
 var metrics={};var nominal=[];var proxyby={}
 for id in expected:
  var g=expected[id];var spec=g.recipe;var key=id.right(3);var instances=[];var proxies=[]
  for i in range(spec.installations.size()):
   var n=scene.get_node(key+"_"+str(i));instances.append(n)
   ck(id+" installed exact draft position "+str(i),n.position.is_equal_approx(v(spec.installations[i])))
   var b=n.get_node("NominalBelowGrade")as StaticBody3D
   ck(id+" original authored static nominal layer "+str(i),b.collision_layer==1 and b.collision_mask==0)
   for j in spec.colliders.size():
    var c=b.get_node("Support"+str(j))as CollisionShape3D;var s=c.shape as BoxShape3D
    var want=spec.colliders[j]
    ck(id+" actual nominal below-grade shape "+str(i)+" "+str(j),s and s.size.is_equal_approx(v(want.size))and c.position.is_equal_approx(v(want.center))and absf(c.position.y+s.size.y*.5)<.00002)
   nominal.append(b);b.collision_layer=16384
   proxies.append({"Near":proxy(n,n.get_node("Near"),2048),"Far":proxy(n,n.get_node("Far"),4096)})
  proxyby[key]=proxies
  var n=instances[0];var tiers={}
  for tier in ["Near","Far"]:
   var mesh=n.get_node(tier)as MeshInstance3D;var ar=mesh.mesh.surface_get_arrays(0);var vv=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var norm=ar[Mesh.ARRAY_NORMAL];var tan=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX]
   var finite=vv.size()==uv.size()and vv.size()==norm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(g.roles[tier].triangles)
   var mina=INF;var minu=INF;var maxdot=0.
   for k in vv.size():
    var t=Vector3(tan[k*4],tan[k*4+1],tan[k*4+2]);finite=finite and vv[k].is_finite()and norm[k].is_finite()and uv[k].is_finite()and t.is_finite()
    maxdot=maxf(maxdot,absf(t.dot(norm[k])))
   for i in range(0,ix.size(),3):
    var x=ix[i];var y=ix[i+1];var z=ix[i+2]
    mina=minf(mina,(vv[y]-vv[x]).cross(vv[z]-vv[x]).length()*.5);minu=minf(minu,absf((uv[y]-uv[x]).cross(uv[z]-uv[x]))*.5)
   ck(id+" actual native finite indices, normals and metric UV "+tier,finite and mina>1e-12 and minu>1e-12 and maxdot<.003)
   var box=mesh.mesh.get_aabb();var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for c in g.roles[tier].components:
    lo=lo.min(v(c.bounds_m[0]));hi=hi.max(v(c.bounds_m[1]))
   ck(id+" actual source envelope and exact grade top "+tier,(box.position-lo).length()<.00008 and (box.end-hi).length()<.00008 and absf(box.end.y)<.00001,{"lo":va(box.position),"hi":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   ck(id+" existing CC0 cast all role native paths "+tier,mat.resource_path=="res://MAT_URB_Concrete_Cast_001.tres" and mat.albedo_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_BaseColor.png") and mat.normal_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_NormalGL.png")and mat.roughness_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_Roughness.png")and mat.ao_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_AO.png"))
   ck(id+" actual LOD threshold "+tier,mesh.visibility_range_end==12. if tier=="Near"else mesh.visibility_range_begin==12.)
   tiers[tier]={"triangles":int(ix.size()/3),"actual_vertex_count":vv.size(),"minimum_geometric_triangle_area":mina,"minimum_UV_triangle_area":minu,"normal_tangent_max_dot":maxdot}
  metrics[id]={"tiers":tiers}
 await physics_frame;await physics_frame
 var qs=[
  {"id":"A-FND-002","group":"corner_front_wing","x":16.,"layer":1024},{"id":"A-FND-002","group":"corner_side_wing","x":16.,"layer":1024},
  {"id":"A-FND-003","group":"straight_wall_underside","x":0.,"layer":1024},
  {"id":"A-FND-004","group":"entry_left_wing","x":8.,"layer":1024},{"id":"A-FND-004","group":"entry_right_wing","x":8.,"layer":1024},
  {"id":"A-FND-004","group":"threshold_left","x":8.,"layer":8192},{"id":"A-FND-004","group":"threshold_walk","x":8.,"layer":8192},{"id":"A-FND-004","group":"threshold_right","x":8.,"layer":8192}
 ]
 var maxcontact={};var counts={}
 for q in qs:
  for tier in ["Near","Far"]:
   var layer=2048 if tier=="Near"else 4096;var k=q.id+" "+tier
   if not maxcontact.has(k):maxcontact[k]=0.;counts[k]=0
   for i in samples[q.group].rows.size():
    var pt=samples[q.group].rows[i];var xy=Vector3(q.x+pt[0],0,pt[1])
    var orig=ray(xy+Vector3(0,-.5,0),xy+Vector3(0,.12,0),q.layer)
    var top=ray(xy+Vector3(0,.12,0),xy+Vector3(0,-.5,0),layer)
    var ok=not orig.is_empty()and not top.is_empty();var delta=1.
    if ok:delta=absf(orig.position.y-top.position.y);maxcontact[k]=maxf(maxcontact[k],delta);counts[k]+=1
    ck(q.id+" actual "+tier+" foundation supports exact "+q.group+" "+str(i),ok and delta<.0002 and absf(orig.position.y-pt[2])<.00005,delta*1000.)
 for id in expected:
  metrics[id]["bearing_samples"]={}
  for tier in ["Near","Far"]:
   var k=id+" "+tier;metrics[id].bearing_samples[tier]={"count":counts[k],"max_actual_contact_error_mm":maxcontact[k]*1000.}
 # Actual original adjacent sidewalk side plane at y in original slab, native foundation face must be contiguous with z=.25.
 for tier in ["Near","Far"]:
  var layer=2048 if tier=="Near"else 4096
  for group in [{"id":"A-FND-003","x":0.,"range":[0.,4.]},{"id":"A-FND-004","x":8.,"range":[0.,4.]},{"id":"A-FND-002","x":16.,"range":[3.55,3.99]}]:
   var dif=0.;var count=0
   for i in samples.sidewalk_inner_face.samples.size():
    var r=samples.sidewalk_inner_face.samples[i]
    if r[0]<group.range[0]or r[0]>group.range[1]:continue
    var x=group.x+r[0];var y=r[1]
    var side=ray(Vector3(x,y,.15),Vector3(x,y,.5),32768)
    var fnd=ray(Vector3(x,y,.5),Vector3(x,y,-.1),layer)
    var ok=not side.is_empty()and not fnd.is_empty();var delta=1.
    if ok:delta=absf(side.position.z-fnd.position.z);dif=maxf(dif,delta);count+=1
    ck(group.id+" "+tier+" actual contiguous sidewalk side "+str(i),ok and delta<.0002,delta*1000.)
   if not metrics[group.id].has("sidewalk_side_samples"):metrics[group.id].sidewalk_side_samples={}
   metrics[group.id].sidewalk_side_samples[tier]={"count":count,"max_mating_error_mm":dif*1000.}
  # Corner outer patch: actual originally empty above-grade source, now support top y0 only, no claim closed old wall corner.
  for i in samples.corner_outer_patch_empty_observation.rows.size():
   var p=samples.corner_outer_patch_empty_observation.rows[i];var xy=Vector3(16+p[0],0,p[1])
   var old=ray(xy+Vector3(0,-.5,0),xy+Vector3(0,.12,0),1024);var new=ray(xy+Vector3(0,.12,0),xy+Vector3(0,-.5,0),layer)
   ck("A-FND-002 "+tier+" original outer patch remains empty above actual grade support "+str(i),old.is_empty()and not new.is_empty()and absf(new.position.y)<.00002)
  ck("A-FND-002 "+tier+" intentional L inner quadrant clear, not a box",ray(Vector3(19.75,.12,-.25),Vector3(19.75,-.5,-.25),layer).is_empty())
  var lip=ray(Vector3(.9,-.10,.8),Vector3(.9,-.10,-.1),layer);var recess=ray(Vector3(.9,-.22,.8),Vector3(.9,-.22,-.1),layer)
  var depth=(lip.position.z-recess.position.z)*1000. if not lip.is_empty()and not recess.is_empty()else -1.
  ck("A-FND-003 "+tier+" actual below-sidewalk formed rebate",depth>55.,depth)
  for x in [1.999,2.,2.001]:
   var h=ray(Vector3(x,.1,.12),Vector3(x,-.4,.12),layer)
   ck("A-FND-003 "+tier+" exact butt grade "+str(x),not h.is_empty()and absf(h.position.y)<.00002)
  # Actual specific threshold center rear deeper than wings by 3mm.
  var center=ray(Vector3(10.02,.1,-.0215),Vector3(10.02,-.3,-.0215),layer)
  var left=ray(Vector3(9.1,.1,-.0215),Vector3(9.1,-.3,-.0215),layer)
  var right=ray(Vector3(10.93,.1,-.0215),Vector3(10.93,-.3,-.0215),layer)
  ck("A-FND-004 "+tier+" specific center saddle deeper than left/right supports",not center.is_empty()and absf(center.position.y)<.00002 and left.is_empty()and right.is_empty())
 # Deliberate gap control at same tier and mixed LOD paired A-FND-003 join.
 var second=scene.get_node("003_1");var old=second.position;second.position.x+=.012;await physics_frame;await physics_frame
 for layer in [2048,4096]:
  ck("A-FND-003 deliberately wrong 12mm support seam gap "+str(layer),ray(Vector3(2.006,.1,.12),Vector3(2.006,-.4,.12),layer).is_empty())
 second.position=old;await physics_frame;await physics_frame
 for layer in [2048,4096]:
  ck("A-FND-003 restored butt support "+str(layer),not ray(Vector3(2.006,.1,.12),Vector3(2.006,-.4,.12),layer).is_empty())
 for combo in [["Near","Far"],["Far","Near"]]:
  var p=proxyby["003"]
  for i in [0,1]:
   for tier in ["Near","Far"]:p[i][tier].collision_layer=65536 if tier==combo[i] else 0
  await physics_frame;await physics_frame
  for x in [1.999,2.,2.001]:
   var h=ray(Vector3(x,.1,.12),Vector3(x,-.4,.12),65536)
   ck("A-FND-003 actual mixed LOD support join "+str(combo)+" "+str(x),not h.is_empty()and absf(h.position.y)<.00002)
 for p in proxyby["003"]:p["Near"].collision_layer=2048;p["Far"].collision_layer=4096
 await physics_frame;await physics_frame
 # Matched original and candidate static capsule-overlap check only; not a full CharacterBody traversal or multiplayer test.
 var c0=0;var c1=0
 for i in range(23):
  var z=lerpf(.7,-.4,i/22.)
  var oldhit=capsule(10.022,z,1);var newhit=capsule(10.022,z,1|16384)
  if not oldhit:c0+=1
  if not newhit:c1+=1
  ck("A-FND-004 original and new static threshold clear capsule "+str(i),not oldhit and not newhit,{"old_hit":oldhit,"new_hit":newhit})
 var saddle=scene.get_node("004_0");var op=saddle.position;saddle.position.y+=.12;await physics_frame;await physics_frame
 ck("A-FND-004 deliberately raised wrong foundation obstructs capsule",capsule(10.022,.12,16384))
 saddle.position=op;await physics_frame;await physics_frame
 ck("A-FND-004 restored original plane clear capsule",not capsule(10.022,.12,1|16384))
 metrics["A-FND-004"]["static_capsule_samples"]={"original_clear":c0,"combined_clear":c1,"count":23,"negative_raised_rejected":true}
 var report={"scope":"Actual three distinct first-pass original foundation bodies, original shell/threshold/walk contacts, static capsule overlap and negative controls, actual native geometry/UV/LOD. No live map, load engineering, physical movement simulation or art approval.","checks":checks,"failed":failures,"metrics":metrics}
 var f=FileAccess.open(a[1],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close();print("FOUNDATION_DRAFT ",checks.size()-failures.size(),"/",checks.size()," ",failures)
 quit(0 if failures.is_empty()else 6)
