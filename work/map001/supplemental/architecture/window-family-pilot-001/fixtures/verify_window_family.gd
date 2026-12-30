extends SceneTree
var checks={};var failed=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failed.append(k)
func proxy(n:Node3D,m:MeshInstance3D,l:int)->StaticBody3D:
 var b=StaticBody3D.new();b.collision_layer=l;b.collision_mask=0;var c=CollisionShape3D.new();var sh=m.mesh.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform;return b
func ray(a:Vector3,b:Vector3,l:int):
 var p=PhysicsRayQueryParameters3D.create(a,b,l);p.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(p)
func depth(x:float,y:float,l:int):
 return ray(Vector3(x,y,.12),Vector3(x,y,-.33),l)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://window-family-expected.json"));var scene=load("res://PF_WindowFamilyActualOriginalSocket.tscn").instantiate();root.add_child(scene);var metrics={}
 for i in range(1,4):
  var id="A-WINDOW_FRAME-00"+str(i+4);var g=exp[id];var group=scene.get_node("Test"+str(i));var old=group.get_node("ExistingMasonry")as MeshInstance3D;var d=group.get_node("Draft")
  ck(id+" actual exact original Holbeck rough-opening source",old.mesh.resource_path.ends_with("SM_URB_HolbeckFixtureReceiverMasonry_003.obj"))
  proxy(group,old,1024)
  var c=d.get_node("ActualOpenFrameCollision/ActualFarShape")as CollisionShape3D;var sh=c.shape as ConcavePolygonShape3D
  var fu=d.get_node("Far").mesh.get_faces();var faces=sh.get_faces()
  ck(id+" physical actual Far mesh exact native collision resource",sh.backface_collision and faces==fu and faces.size()/3==int(g.roles.Far.triangles)and sh.resource_path.ends_with(g.collision_output))
  var m={}
  for t in ["Near","Far","Seal"]:
   var role="MountSeal"if t=="Seal"else t;var mesh=d.get_node(role)as MeshInstance3D;proxy(d,mesh,2048 if t=="Near"else (4096 if t=="Far"else 8192))
   var a=mesh.mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var nrm=a[Mesh.ARRAY_NORMAL];var tan=a[Mesh.ARRAY_TANGENT];var ix=a[Mesh.ARRAY_INDEX];var rec=g.roles[t]
   var ok=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles)
   var ma=INF;var mu=INF;var nd=0.
   for j in vv.size():
    var q=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);ok=ok and vv[j].is_finite()and uv[j].is_finite()and nrm[j].is_finite()and q.is_finite();nd=maxf(nd,absf(q.dot(nrm[j])))
   for j in range(0,ix.size(),3):
    var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" "+t+" actual source UV normal tangent topology",ok and ma>1e-12 and mu>1e-12 and nd<.003,{"triangles":int(ix.size()/3),"min_area":ma,"min_uv":mu,"max_dot":nd})
   var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
   for p in rec.components:lo=lo.min(v(p.bounds_m[0]));hi=hi.max(v(p.bounds_m[1]))
   var box=mesh.mesh.get_aabb()
   ck(id+" "+t+" actual native bounds source matching",box.position.distance_to(lo)<.00004 and box.end.distance_to(hi)<.00004)
   ck(id+" "+t+" independent socket hard bound x/y/depth",box.position.x>=-.00002 and box.position.y>=-.00002 and box.position.z>=-.17602 and box.end.x<=1.20002 and box.end.y<=1.35002 and box.end.z<=-.03498,{"lo":va(box.position),"hi":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   var p="res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres" if t=="Seal"else ("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres" if i==2 else "res://assets/map001/architecture/A-INT-008/Briarwell/MAT_URB_BriarwellWood092Varnish_008.tres")
   ck(id+" "+t+" actual original material reference",mat.resource_path==p and (t=="Seal"or(mat.albedo_texture and mat.normal_texture and mat.roughness_texture)),p)
   if t!="Seal":ck(id+" "+t+" actual 9m LOD threshold",mesh.visibility_range_end==9. if t=="Near"else mesh.visibility_range_begin==9.)
   m[t]={"tris":int(ix.size()/3),"min_geom":ma,"min_uv":mu}
  metrics[id]=m
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-WINDOW_FRAME-00"+str(i+4);var g=exp[id];var a=g.recipe;var group=scene.get_node("Test"+str(i));var d=group.get_node("Draft");var x=float(i-1)*3.;var data={}
  for y in [.12,.33,.55,.8,1.1,1.22]:
   var z=-.1045;var o=ray(Vector3(x+.6,y,z),Vector3(x-.3,y,z),1024);var q=ray(Vector3(x+.6,y,z),Vector3(x+1.5,y,z),1024)
   var l=ray(Vector3(x-.2,y,z),Vector3(x+.25,y,z),8192);var r=ray(Vector3(x+1.4,y,z),Vector3(x+.95,y,z),8192)
   var ok=not o.is_empty()and not q.is_empty()and not l.is_empty()and not r.is_empty()
   var gl=(l.position.x-o.position.x)*1000. if ok else -1.;var gr=(q.position.x-r.position.x)*1000. if ok else -1.
   ck(id+" actual source mount seal side setback "+str(y),ok and gl>.10 and gl<.35 and gr>.10 and gr<.35,[gl,gr])
  for xx in [.12,.35,.6,.85,1.08]:
   var z=-.1045;var o=ray(Vector3(x+xx,.6,z),Vector3(x+xx,-.3,z),1024);var q=ray(Vector3(x+xx,.6,z),Vector3(x+xx,1.6,z),1024)
   var l=ray(Vector3(x+xx,-.2,z),Vector3(x+xx,.2,z),8192);var r=ray(Vector3(x+xx,1.5,z),Vector3(x+xx,1.15,z),8192)
   var ok=not o.is_empty()and not q.is_empty()and not l.is_empty()and not r.is_empty()
   var gl=(l.position.y-o.position.y)*1000. if ok else -1.;var gr=(q.position.y-r.position.y)*1000. if ok else -1.
   ck(id+" actual source mount seal bottom/head setback "+str(xx),ok and gl>.10 and gl<.35 and gr>.10 and gr<.35,[gl,gr])
  for t in ["Near","Far"]:
   var lay=2048 if t=="Near"else 4096;var dd=float(a.frame_inset_m)
   for y in [.22,.40,.56]:
    var central_x=x+.25
    var lo=ray(Vector3(central_x,y,-.1),Vector3(x-.1,y,-.1),lay)
    var front=ray(Vector3(central_x,y,-.075),Vector3(x-.1,y,-.075),lay)
    var ok=not lo.is_empty()and not front.is_empty();var diff=(lo.position.x-front.position.x)*1000. if ok else -1.
    ck(id+" "+t+" true actual inner rebate step "+str(y),ok and absf(lo.position.x-x-dd)<.00012 and absf(diff-17.)<.12,diff)
   for o in [-.025,1.225]:
    for yy in [.18,.6,1.18]:ck(id+" "+t+" independent outside aperture frame geometry clear "+str([o,yy]),depth(x+o,yy,lay|8192|1).is_empty())
   for yy in [-.025,1.375]:
    ck(id+" "+t+" independent vertical outside frame negative "+str(yy),depth(x+.4,yy,lay|8192|1).is_empty())
   var clear=0
   if i==1:
    for xx in [.11,.3,.6,.9,1.09]:
     for yy in [.14,.4,.7,1.,1.2]:
      var ok=depth(x+xx,yy,lay|1).is_empty();if ok:clear+=1
      ck(id+" "+t+" true single open unglazed light "+str([xx,yy]),ok)
   elif i==2:
    for xx in [.18,.35,.8,1.02]:
     for yy in [.17,.42,.88,1.15]:
      var ok=depth(x+xx,yy,lay|1).is_empty();if ok:clear+=1
      ck(id+" "+t+" true four separate lights clear "+str([xx,yy]),ok)
    for yy in [.12,.32,.55,.85,1.1,1.22]:
     ck(id+" "+t+" real vertical mullion and native collision "+str(yy),not depth(x+.6,yy,lay).is_empty()and not depth(x+.6,yy,1).is_empty())
    for xx in [.12,.32,.5,.7,.91,1.09]:
     ck(id+" "+t+" real horizontal crossrail and native collision "+str(xx),not depth(x+xx,.675,lay).is_empty()and not depth(x+xx,.675,1).is_empty())
   else:
    for xx in [.15,.3,.45,.6,.75,.9,1.05]:
     for yy in [.18,.42,.7]:
      var ok=depth(x+xx,yy,lay|1).is_empty();if ok:clear+=1
      ck(id+" "+t+" true lower arch opening clear "+str([xx,yy]),ok)
    for xx in [.17,.25,.35,.45,.6,.75,.85,.95,1.03]:
     var yy=.79+.435*sqrt(1.-pow((xx-.6)/.528,2))
     var ok=depth(x+xx,yy-.025,lay|1).is_empty();if ok:clear+=1
     ck(id+" "+t+" physical rounded arch below real curve clear "+str(xx),ok)
     ck(id+" "+t+" physical rounded head above curve solid "+str(xx),not depth(x+xx,yy+.025,lay).is_empty()and not depth(x+xx,yy+.025,1).is_empty())
   data[t]={"actual_clear_unfilled_aperture_samples":clear}
  var op=d.position;d.position.x+=.008;await physics_frame;await physics_frame
  var orig=ray(Vector3(x+.6,.4,-.1045),Vector3(x+1.5,.4,-.1045),1024);var changed=ray(Vector3(x+1.4,.4,-.1045),Vector3(x+.9,.4,-.1045),8192)
  var gap=(orig.position.x-changed.position.x)*1000. if not orig.is_empty()and not changed.is_empty()else 9.
  ck(id+" deliberate +8mm mount shift real source overlap",gap<-7.6,gap)
  d.position=op;await physics_frame;await physics_frame
  var restored=ray(Vector3(x+1.4,.4,-.1045),Vector3(x+.9,.4,-.1045),8192)
  var gr=(orig.position.x-restored.position.x)*1000. if not orig.is_empty()and not restored.is_empty()else 9.
  ck(id+" restored actual exterior seal gap",gr>.10 and gr<.35,gr)
  metrics[id]["actual_fit"]=data
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual original detached masonry receptor, actual fixed unglazed frame meshes and separate native exact Far collision. No glazing, operation, real security, optical, live map or AAA.","checks":checks,"failed":failed,"metrics":metrics},"  ")+"\n");f.close()
 print("WINDOW_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
