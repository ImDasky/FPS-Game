extends SceneTree
var checks={};var failed=[]
func _initialize():go.call_deferred()
func ck(k:String,ok:bool,val:Variant=null):
 checks[k]={"pass":ok,"value":val}
 if not ok:failed.append(k)
func proxy(n:Node3D,m:MeshInstance3D,lay:int)->StaticBody3D:
 var b=StaticBody3D.new();b.collision_layer=lay;b.collision_mask=0;var c=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);n.add_child(b);b.global_transform=m.global_transform;return b
func ray(a:Vector3,b:Vector3,mask:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,mask);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func v(a:Array):return Vector3(a[0],a[1],a[2])
func va(a:Vector3):return [a.x,a.y,a.z]
func go():
 var exp=JSON.parse_string(FileAccess.get_file_as_string("res://column-family-expected.json"));var scene=load("res://PF_ColumnFamilyActualSeatReceiver.tscn").instantiate();root.add_child(scene);var metrics={}
 for i in range(1,4):
  var id="A-COLUMN_BEAM-00"+str(i);var g=exp[id];var spec=g.recipe;var group=scene.get_node("Test"+str(i));var floor=group.get_node("OriginalFloor");var ceil=group.get_node("OriginalCeiling");var d=group.get_node("Draft")
  ck(id+" exact source ceiling and floor instances",floor.scene_file_path.ends_with("PF_URB_HarecroftScoredScreed_002.tscn") and ceil.scene_file_path.ends_with("PF_URB_CairnwellExposedBeamSoffit_004.tscn"))
  ck(id+" actual independent datum placement",d.position.is_equal_approx(Vector3(float(spec.receiver_x),0,.5))and floor.position.is_equal_approx(Vector3(float(spec.receiver_x)-.5,0,0)) and ceil.position.y==3.)
  var body=d.get_node("ColumnCollision")as StaticBody3D
  ck(id+" actual static collider independent layer and number",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==g.colliders.size())
  body.collision_layer=65536
  for c in g.colliders:
   var sh=body.get_node(c.name)as CollisionShape3D
   if c.kind=="box":
    ck(id+" exact native collider "+c.name,sh.shape is BoxShape3D and sh.shape.size.is_equal_approx(v(c.size))and sh.position.is_equal_approx(v(c.center)))
   else:
    var ok=sh.shape is ConvexPolygonShape3D and sh.shape.margin==0. and sh.shape.points.size()==c.points.size()
    if ok:
     for j in c.points.size():ok=ok and sh.shape.points[j].is_equal_approx(v(c.points[j]))
    ck(id+" exact native convex segment "+c.name,ok)
  var m={}
  for t in ["Near","Far"]:
   var cl=1024 if t=="Near"else 2048;var fl=4096 if t=="Near"else 8192;var dl=16384 if t=="Near"else 32768
   for node in ["Beam","Slab"]:proxy(ceil,ceil.get_node(t+"/"+node),cl)
   proxy(floor,floor.get_node(t),fl);proxy(d,d.get_node(t),dl)
   var mesh=d.get_node(t)as MeshInstance3D;var a=mesh.mesh.surface_get_arrays(0);var vv=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var nrm=a[Mesh.ARRAY_NORMAL];var tan=a[Mesh.ARRAY_TANGENT];var ix=a[Mesh.ARRAY_INDEX];var rec=g.roles[t]
   var ok=vv.size()==uv.size()and vv.size()==nrm.size()and tan.size()==vv.size()*4 and int(ix.size()/3)==int(rec.triangles)
   var ma=INF;var mu=INF;var nd=0.
   for k in vv.size():
    var q=Vector3(tan[k*4],tan[k*4+1],tan[k*4+2]);ok=ok and vv[k].is_finite()and uv[k].is_finite()and nrm[k].is_finite()and q.is_finite();nd=maxf(nd,absf(q.dot(nrm[k])))
   for k in range(0,ix.size(),3):
    var p=ix[k];var q=ix[k+1];var r=ix[k+2];ma=minf(ma,(vv[q]-vv[p]).cross(vv[r]-vv[p]).length()*.5);mu=minf(mu,absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))*.5)
   ck(id+" actual "+t+" source UV, normals, tangent, indices",ok and ma>1e-12 and mu>1e-12 and nd<.003,{"tris":int(ix.size()/3),"min_geom":ma,"min_uv":mu,"max_normal_tangent_dot":nd})
   var minv=Vector3(INF,INF,INF);var maxv=Vector3(-INF,-INF,-INF)
   for c in rec.components:minv=minv.min(v(c.bounds_m[0]));maxv=maxv.max(v(c.bounds_m[1]))
   var box=mesh.mesh.get_aabb()
   ck(id+" "+t+" actual source envelope exact",box.position.distance_to(minv)<.00005 and box.end.distance_to(maxv)<.00005)
   # Independent hard footprint established before generation from actual receiver extent, not candidate metadata.
   ck(id+" "+t+" independent hard 320mm plan extent/vertical socket maximum",box.position.x>=-.16003 and box.position.z>=-.16003 and box.end.x<=.16003 and box.end.z<=.16003 and absf(box.position.y+.00045)<.00002 and absf(box.end.y-float(spec.visual_top))<.00002,{"min":va(box.position),"max":va(box.end)})
   var mat=mesh.material_override as StandardMaterial3D
   var want="res://MAT_URB_Concrete_Cast_001.tres" if i<3 else"res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres"
   ck(id+" "+t+" actual existing material role",mat.resource_path==want and mat.albedo_texture and mat.normal_texture and mat.roughness_texture,want)
   ck(id+" "+t+" actual LOD switch",mesh.visibility_range_end==10. if t=="Near"else mesh.visibility_range_begin==10.)
   m[t]={"triangles":int(ix.size()/3),"vertices":vv.size(),"min_geom":ma,"min_uv":mu}
  metrics[id]=m
 await physics_frame;await physics_frame
 for i in range(1,4):
  var id="A-COLUMN_BEAM-00"+str(i);var g=exp[id];var spec=g.recipe;var group=scene.get_node("Test"+str(i));var d=group.get_node("Draft");var x=float(spec.receiver_x);var z=float(i-1)*6.+.5;var top=float(spec.nominal_top);var stats={}
  for t in ["Near","Far"]:
   var cl=1024 if t=="Near"else 2048;var fl=4096 if t=="Near"else 8192;var dl=16384 if t=="Near"else 32768;var topdelta=[];var footdelta=[]
   for dx in [-.12,-.06,0.,.06,.12]:
    for dz in [-.12,-.06,0.,.06,.12]:
     if i==2 and Vector2(dx,dz).length()>.15:continue
     var p=Vector3(x+dx,0,z+dz);var o=ray(p+Vector3(0,.03,0),p+Vector3(0,-.18,0),fl)
     var b=ray(p+Vector3(0,-.05,0),p+Vector3(0,.15,0),dl)
     var c=ray(p+Vector3(0,2.60,0),p+Vector3(0,3.12,0),cl)
     var h=ray(p+Vector3(0,3.11,0),p+Vector3(0,2.60,0),dl)
     var ok=not o.is_empty()and not b.is_empty()and not c.is_empty()and not h.is_empty()
     var bot=(o.position.y-b.position.y)*1000. if ok else -10.;var up=(h.position.y-c.position.y)*1000. if ok else -10.;footdelta.append(bot);topdelta.append(up)
     ck(id+" "+t+" actual physical foot seat ±.7mm controlled tiny embed "+str([dx,dz]),ok and absf(bot)<.70,bot)
     ck(id+" "+t+" actual physical ceiling contact ±2.4mm measured source roughness "+str([dx,dz]),ok and absf(up)<2.4,up)
   for dx in [-.18,.18]:
    for dz in [-.18,0.,.18]:
     ck(id+" "+t+" outside independent plan extent no source or collider "+str([dx,dz]),ray(Vector3(x+dx,-.08,z+dz),Vector3(x+dx,3.15,z+dz),dl|65536).is_empty())
   for dz in [-.18,.18]:
    ck(id+" "+t+" outside independent z extent no source/collider "+str(dz),ray(Vector3(x,-.08,z+dz),Vector3(x,3.15,z+dz),dl|65536).is_empty())
   # Actual geometry in body middle; distinct cross-section open steel versus solid cast shaft.
   for y in [.5,1.1,1.75,2.45]:
    var o=ray(Vector3(x-.25,y,z),Vector3(x+.25,y,z),dl);var nc=ray(Vector3(x-.25,y,z),Vector3(x+.25,y,z),65536)
    var want=.135 if i==1 else(.12 if i==2 else .012)
    ck(id+" "+t+" actual distinct shaft profile and collision "+str(y),not o.is_empty()and not nc.is_empty()and absf(o.position.x-(x-want))<.003 and absf(nc.position.x-(x-want))<.003)
    if i==3:
     ck(id+" "+t+" real open H void remains empty (body and collider) "+str(y),ray(Vector3(x+.065,y-.12,z),Vector3(x+.065,y+.12,z),dl|65536).is_empty())
     var f=ray(Vector3(x+.065,y,z-.2),Vector3(x+.065,y,z+.15),dl);var fc=ray(Vector3(x+.065,y,z-.2),Vector3(x+.065,y,z+.15),65536)
     ck(id+" "+t+" actual material flange present and collider "+str(y),not f.is_empty()and not fc.is_empty()and absf(f.position.z-(z-.110))<.0002 and absf(fc.position.z-(z-.110))<.0002)
   var cap=ray(Vector3(x+.03,3.12,z+.02),Vector3(x+.03,2.60,z+.02),65536)
   var foot=ray(Vector3(x+.03,-.1,z+.02),Vector3(x+.03,.2,z+.02),65536)
   ck(id+" "+t+" nominal collider exact floor/top independent from slight visual embed",not cap.is_empty()and not foot.is_empty()and absf(cap.position.y-top)<.00008 and absf(foot.position.y)<.00008)
   stats[t]={"samples":topdelta.size(),"actual_foot_embed_mm_minmax":[footdelta.min(),footdelta.max()],"actual_top_embed_mm_minmax":[topdelta.min(),topdelta.max()]}
  # Deliberately displaced genuine visible geometry (not metadata). Lowering 20mm must break original ceiling contact.
  var op=d.position;d.position.y-=.02;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var cl=1024 if t=="Near"else 2048;var dl=16384 if t=="Near"else 32768
   var c=ray(Vector3(x+.05,2.6,z+.04),Vector3(x+.05,3.12,z+.04),cl);var h=ray(Vector3(x+.05,3.11,z+.04),Vector3(x+.05,2.6,z+.04),dl)
   var gap=(c.position.y-h.position.y)*1000. if not c.is_empty()and not h.is_empty()else -1.
   ck(id+" "+t+" deliberate 20mm lowered socket detects actual open gap",gap>17.5 and gap<22.5,gap)
  d.position=op;await physics_frame;await physics_frame
  for t in ["Near","Far"]:
   var cl=1024 if t=="Near"else 2048;var dl=16384 if t=="Near"else 32768
   var c=ray(Vector3(x+.05,2.6,z+.04),Vector3(x+.05,3.12,z+.04),cl);var h=ray(Vector3(x+.05,3.11,z+.04),Vector3(x+.05,2.6,z+.04),dl)
   var gap=(c.position.y-h.position.y)*1000. if not c.is_empty()and not h.is_empty()else 10.
   ck(id+" "+t+" restored actual socket",absf(gap)<2.4,gap)
  metrics[id]["actual_seat"]=stats
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual original floor/ceiling socket and three original game-art column bodies. Strict independent geometric footprint/nominal static collider; no real structural engineering or game movement/native GPU/AAA.","metrics":metrics,"checks":checks,"failed":failed},"  ")+"\n");f.close()
 print("COLUMN_DRAFT_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 6)
