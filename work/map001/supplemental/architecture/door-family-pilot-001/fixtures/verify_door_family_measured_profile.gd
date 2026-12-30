extends SceneTree
var checks={};var failures=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,v:Variant=null):
 checks[k]={"pass":ok,"value":v}
 if not ok:failures.append(k)
func proxy(n:Node3D,m:MeshInstance3D,layer:int):
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0;var c=CollisionShape3D.new()
 var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform;return b
func ray(a:Vector3,b:Vector3,layer:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func capsule(x:float,z:float,layer:int):
 var s=CapsuleShape3D.new();s.radius=.30;s.height=1.70
 var q=PhysicsShapeQueryParameters3D.new();q.shape=s;q.transform=Transform3D(Basis.IDENTITY,Vector3(x,.90,z));q.collision_mask=layer
 return not root.world_3d.direct_space_state.intersect_shape(q,8).is_empty()
func go():
 var expected=JSON.parse_string(FileAccess.get_file_as_string("res://door-family-expected.json"))
 var scene=load("res://PF_DoorFamilyActualOriginalFrameTest.tscn").instantiate();root.add_child(scene)
 var metrics={};var array_export={}
 for num in range(1,4):
  var id="A-DOOR-00"+str(num);var g=expected[id];var entry=scene.get_node("Test"+str(num));var old=entry.get_node("OriginalFrame");var draft=entry.get_node("Draft");var x=float(num-1)*3.
  ck(id+" exact original frame retained",old.scene_file_path.ends_with("PF_URB_Interior_Powder_Frame_002.tscn")and old.position==Vector3.ZERO)
  var b=draft.get_node("StaticClosedLeaf")as StaticBody3D;var c=b.get_node("ClosedLeaf")as CollisionShape3D;var sh=c.shape as BoxShape3D
  ck(id+" authored static closed nominal collider",b.collision_layer==1 and b.collision_mask==0 and sh.size.is_equal_approx(Vector3(1.225,2.206,.045))and c.position.is_equal_approx(Vector3(.624,1.109,.02882)))
  b.collision_layer=16384
  var data={}
  var raw={}
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near" else 2048;var bl=4096 if tier=="Near" else 8192;proxy(old,old.get_node(tier+"/Frame"),ol)
   proxy(draft,draft.get_node(tier+"/Body"),bl)
   for role in ["Body","Pull"]:
    var mesh=draft.get_node(tier+"/"+role)as MeshInstance3D;var a=mesh.mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var nrm=a[Mesh.ARRAY_NORMAL];var tan=a[Mesh.ARRAY_TANGENT];var ix=a[Mesh.ARRAY_INDEX]
    var spec=g.roles[tier][role];var finite=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(spec.triangles)
    var ma=INF;var mu=INF;var md=0.
    for j in vv.size():
     var q=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);finite=finite and vv[j].is_finite()and uv[j].is_finite()and nrm[j].is_finite()and q.is_finite()
     md=maxf(md,absf(q.dot(nrm[j])))
    for j in range(0,ix.size(),3):
     var p=ix[j];var q=ix[j+1];var r=ix[j+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
    ck(id+" native full geometry normals metric UV tangent "+tier+" "+role,finite and ma>1e-12 and mu>1e-12 and md<.003,{"triangles":int(ix.size()/3),"min_area":ma,"min_uv_area":mu,"max_normal_tangent_dot":md})
    var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF)
    for s in spec.components:
     lo=lo.min(v(s.bounds_m[0]));hi=hi.max(v(s.bounds_m[1]))
    var box=mesh.mesh.get_aabb()
    ck(id+" actual exact source envelope "+tier+" "+role,box.position.distance_to(lo)<.00004 and box.end.distance_to(hi)<.00004,{"lo":va(box.position),"hi":va(box.end)})
    var mat=mesh.material_override as StandardMaterial3D
    var mpath="res://MAT_URB_Zinc_Weathered_001.tres" if role=="Pull"else("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres" if num==3 else"res://assets/map001/architecture/A-INT-008/Briarwell/MAT_URB_BriarwellWood092Varnish_008.tres")
    ck(id+" existing actual material references "+tier+" "+role,mat.resource_path==mpath and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null,mpath)
    ck(id+" actual LOD switch "+tier+" "+role,mesh.visibility_range_end==9. if tier=="Near"else mesh.visibility_range_begin==9.)
    data[tier+"_"+role]={"triangles":int(ix.size()/3),"vertex_count":vv.size(),"min_geom_area":ma,"min_uv_area":mu}
    if role=="Body":raw[tier]={"vertices":Array(vv).map(func(p):return va(p)),"indices":Array(ix)}
  metrics[id]=data;array_export[id]=raw
 await physics_frame;await physics_frame
 for num in range(1,4):
  var id="A-DOOR-00"+str(num);var g=expected[id];var entry=scene.get_node("Test"+str(num));var draft=entry.get_node("Draft");var x=float(num-1)*3.
  var d={}
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near"else 2048;var bl=4096 if tier=="Near"else 8192
   var gaps=[];var depths=[]
   for y in [.15,.315,.7,1.1,1.5,1.895,2.1]:
    for z in [.010,.023,.040,.048]:
     var L=ray(Vector3(x+.624,y,z),Vector3(x-.06,y,z),ol);var R=ray(Vector3(x+.624,y,z),Vector3(x+1.3,y,z),ol)
     var ll=ray(Vector3(x-.06,y,z),Vector3(x+.624,y,z),bl);var rr=ray(Vector3(x+1.3,y,z),Vector3(x+.624,y,z),bl)
     var ok=not L.is_empty()and not R.is_empty()and not ll.is_empty()and not rr.is_empty()
     var gl=(ll.position.x-L.position.x)*1000. if ok else -1.;var gr=(R.position.x-rr.position.x)*1000. if ok else -1.;gaps.append(gl);gaps.append(gr)
     ck(id+" "+tier+" actual left/right jamb reveal "+str([y,z]),ok and absf(gl-3.8)<.06 and absf(gr-3.8)<.06,[gl,gr])
   # Native preflight pinned curved lip x=.0085 at z=.051; body front chamfer increases reveal. Exact straight profile is x=.0077 not lip maximum.
   for yy in [.15,.7,1.1,1.895,2.1]:
    var z=.051
    var L=ray(Vector3(x+.624,yy,z),Vector3(x-.06,yy,z),ol);var R=ray(Vector3(x+.624,yy,z),Vector3(x+1.3,yy,z),ol)
    var ll=ray(Vector3(x-.06,yy,z),Vector3(x+.624,yy,z),bl);var rr=ray(Vector3(x+1.3,yy,z),Vector3(x+.624,yy,z),bl)
    var ok=not L.is_empty()and not R.is_empty()and not ll.is_empty()and not rr.is_empty()
    var expected_x=.0115+(.0022-(.0022-.0009)*.00032/.00044 if tier=="Near"else .0022-.0022*.00032/.0018)
    var gl=(ll.position.x-L.position.x)*1000. if ok else -1.;var gr=(R.position.x-rr.position.x)*1000. if ok else -1.
    var want=(expected_x-.0085)*1000.
    ck(id+" "+tier+" exact curved lip and actual bevel reveal "+str(yy),ok and absf(gl-want)<.06 and absf(gr-want)<.06,[gl,gr,want])
   for z in [.010,.023,.04,.048]:
    for xx in [.12,.32,.62,.92,1.12]:
     var O=ray(Vector3(x+xx,1.5,z),Vector3(x+xx,2.3,z),ol)
     var D=ray(Vector3(x+xx,2.3,z),Vector3(x+xx,.2,z),bl)
     var gap=(O.position.y-D.position.y)*1000. if not O.is_empty()and not D.is_empty()else -1.
     ck(id+" "+tier+" actual head reveal "+str([xx,z]),absf(gap-4.3)<.06,gap)
   for y in [.15,.315,.7,1.1,1.5,1.895,2.1]:
    for xx in [.012,.020,1.228,1.236]:
     var O=ray(Vector3(x+xx,y,-.06),Vector3(x+xx,y,.16),ol)
     var D=ray(Vector3(x+xx,y,.12),Vector3(x+xx,y,-.08),bl)
     var gap=(O.position.z-D.position.z)*1000. if not O.is_empty()and not D.is_empty()else -1.
     # edge bevel opens a little extra at the extreme side, never an interference
     ck(id+" "+tier+" actual stop setback "+str([xx,y]),gap>1.90 and gap<4.3,gap)
   for xx in [.15,.40,.624,.83,1.10]:
    var h=ray(Vector3(x+xx,-.02,.02882),Vector3(x+xx,.15,.02882),bl)
    ck(id+" "+tier+" exact lower reveal "+str(xx),not h.is_empty()and absf(h.position.y-.006)<.00005)
   for q in g.recipe.recesses:
    var xx=(q[0]+q[2])/2.;var yy=(q[1]+q[3])/2.
    var face=ray(Vector3(x+xx,yy,.13),Vector3(x+xx,yy,-.08),bl);var back=ray(Vector3(x+xx,yy,-.08),Vector3(x+xx,yy,.13),bl)
    var rim=ray(Vector3(x+.07,yy,.13),Vector3(x+.07,yy,-.08),bl);var rback=ray(Vector3(x+.07,yy,-.08),Vector3(x+.07,yy,.13),bl)
    var deep=(rim.position.z-face.position.z)*1000. if not face.is_empty()and not rim.is_empty()else -1.
    var bdeep=(back.position.z-rback.position.z)*1000. if not back.is_empty()and not rback.is_empty()else -1.
    var want=14. if num==2 else 12.;depths.append([deep,bdeep])
    ck(id+" "+tier+" actual front and rear physical recess "+str(yy),absf(deep-want)<.05 and absf(bdeep-want)<.05,[deep,bdeep])
   if num==1:
    for xx in [.12,.4,.624,.9,1.12]:
     for yy in [.4,1.,1.6,2.]:
      var h=ray(Vector3(x+xx,yy,.13),Vector3(x+xx,yy,-.08),bl)
      ck(id+" "+tier+" actual flush planar veneer field "+str([xx,yy]),not h.is_empty()and absf(h.position.z-.05132)<.00003)
   d[tier]={"jamb_min_max_mm":[gaps.min(),gaps.max()],"depths_mm":depths}
  var clear=true
  for z in [-.30,-.2,0.,.02882,.15,.25,.4]:
   clear=clear and not capsule(x+.624,z,1)
  ck(id+" original frame-only static capsule clear",clear)
  ck(id+" stationary leaf collider blocks center in detached fixture",capsule(x+.624,.02882,16384))
  ck(id+" stationary leaf collider clear away",not capsule(x+.624,.5,16384))
  var op=draft.position;draft.position.x+=.008;await physics_frame;await physics_frame
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near"else 2048;var bl=4096 if tier=="Near"else 8192
   var R=ray(Vector3(x+.624,1.1,.028),Vector3(x+1.3,1.1,.028),ol);var rr=ray(Vector3(x+1.3,1.1,.028),Vector3(x+.624,1.1,.028),bl)
   var gap=(R.position.x-rr.position.x)*1000. if not R.is_empty()and not rr.is_empty()else 30.
   ck(id+" "+tier+" deliberately wrong +8mm placement overlaps actual jamb",absf(gap+4.2)<.06,gap)
  draft.position=op;await physics_frame;await physics_frame
  for tier in ["Near","Far"]:
   var ol=1024 if tier=="Near"else 2048;var bl=4096 if tier=="Near"else 8192
   var R=ray(Vector3(x+.624,1.1,.028),Vector3(x+1.3,1.1,.028),ol);var rr=ray(Vector3(x+1.3,1.1,.028),Vector3(x+.624,1.1,.028),bl)
   var gap=(R.position.x-rr.position.x)*1000. if not R.is_empty()and not rr.is_empty()else -30.
   ck(id+" "+tier+" restored actual jamb reveal",absf(gap-3.8)<.06,gap)
  metrics[id]["actual_interface"]=d
 var out=OS.get_cmdline_user_args();var f=FileAccess.open(out[0],FileAccess.WRITE)
 f.store_string(JSON.stringify({"scope":"Actual Godot 4.8 mesh arrays, static original frame fit and static closed collision, first-pass draft. No operating hardware or live map route.","metrics":metrics,"checks":checks,"failed":failures},"  ")+"\n");f.close()
 if out.size()>1:
  var g=FileAccess.open(out[1],FileAccess.WRITE);g.store_string(JSON.stringify(array_export));g.close()
 print("DOOR_DRAFT_ACTUAL ",checks.size()-failures.size(),"/",checks.size()," ",failures);quit(0 if failures.is_empty()else 6)
