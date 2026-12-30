extends SceneTree
var checks:Array=[]
var results:Array=[]
func verdict(name:String, ok:bool, observed:Variant) -> void:
 checks.append({"name":name,"pass":ok,"observed":observed})
func hits(v:PackedVector3Array,ix:PackedInt32Array,x:float,z:float)->Array:
 var y:Array=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]]
  var b=v[ix[i+1]]
  var c=v[ix[i+2]]
  var ab=Vector2(b.x-a.x,b.z-a.z)
  var ac=Vector2(c.x-a.x,c.z-a.z)
  var q=Vector2(x-a.x,z-a.z)
  var d=ab.cross(ac)
  if abs(d)<1e-12:continue
  var u=q.cross(ac)/d
  var w=ab.cross(q)/d
  if u>=-1e-6 and w>=-1e-6 and u+w<=1.000001:
   y.append(a.y+u*(b.y-a.y)+w*(c.y-a.y))
 y.sort()
 return y
func _initialize()->void:
 call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json")).specs
 var material=load("res://Map001/Props/C-BATHROOM_FIXTURE-001/FenCivicCeramic.tres")
 verdict("Exact one shared inherited ceramic material",material is StandardMaterial3D,material.resource_path)
 verdict("Actual four PBR texture roles",material.albedo_texture!=null and material.normal_texture!=null and material.roughness_texture!=null and material.metallic_texture!=null,[material.albedo_texture.resource_path,material.normal_texture.resource_path,material.roughness_texture.resource_path,material.metallic_texture.resource_path])
 for id in cfg:
  var p:Dictionary=cfg[id]
  var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" PackedScene original",packed is PackedScene,packed.resource_path)
  var node:Node3D=packed.instantiate()
  root.add_child(node)
  var body:StaticBody3D=node.get_node("StaticFixtureEnvelope")
  verdict(id+" explicit intended static proxy body",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==p.collision.size(),body.get_child_count())
  for q in p.collision:
   var sh:CollisionShape3D=body.get_node(q[0])
   var pos=Vector3(q[1][0],q[1][1],q[1][2])
   var size=Vector3(q[2][0],q[2][1],q[2][2])
   verdict(id+"/"+q[0]+" actual proxy pose and dimensions",sh.shape is BoxShape3D and sh.position.is_equal_approx(pos) and sh.shape.size.is_equal_approx(size),[str(sh.position),str(sh.shape.size)])
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/"
   var mi:MeshInstance3D=node.get_node(lod)
   var m=mi.mesh
   verdict(pref+" actual shared material identical",mi.material_override==material,mi.material_override.resource_path)
   var vv=PackedVector3Array()
   var ii=PackedInt32Array()
   var normal_bad=0
   var uv_deg=0
   var mesh_deg=0
   var bad=0
   var surface_n=m.get_surface_count()
   verdict(pref+" one actual consolidated shared material surface",surface_n==1,surface_n)
   for s in range(surface_n):
    var ar=m.surface_get_arrays(s)
    var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
    var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV]
    var no:PackedVector3Array=ar[Mesh.ARRAY_NORMAL]
    var ta:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT]
    var idx:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if idx.is_empty():
     idx.resize(v.size())
     for j in range(v.size()):idx[j]=j
    if uv.size()!=v.size() or no.size()!=v.size() or ta.size()!=v.size()*4:bad+=1
    for j in range(v.size()):
     if not v[j].is_finite() or not uv[j].is_finite():bad+=1
     if not no[j].is_finite() or abs(no[j].length()-1.)>.005:normal_bad+=1
    for a in ta:
     if not is_finite(a):bad+=1
    for j in range(0,idx.size(),3):
     var a=idx[j]
     var b=idx[j+1]
     var c=idx[j+2]
     if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-10:mesh_deg+=1
     if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-10:uv_deg+=1
    var start=vv.size()
    vv.append_array(v)
    for x in idx:ii.append(x+start)
   verdict(pref+" source face count exact",ii.size()/3==p.triangles[lod],ii.size()/3)
   verdict(pref+" actual finite indexed native UV/tangent/normal data",bad==0 and normal_bad==0,{"bad":bad,"normal":normal_bad})
   verdict(pref+" actual nondegenerate native triangles and UV",mesh_deg==0 and uv_deg==0,{"geom":mesh_deg,"UV":uv_deg})
   var aabb=m.get_aabb()
   verdict(pref+" foot pivot zero and expected source height",abs(aabb.position.y)<.0001 and abs(aabb.end.y-float(p.probe.bounds_h))<.0002,[str(aabb.position),str(aabb.end)])
   var h: Array=[]
   var badseat=0
   var wrongbad=0
   for q in p.probe.seat:
    var y=hits(vv,ii,q[0],q[1])
    if y.is_empty():
     badseat+=1;continue
    h.append(y[0])
    if abs(y[0])>.001:badseat+=1
    if abs(y[0]+.005)<=.001:wrongbad+=1
   verdict(pref+" actual source seat vertical samples",badseat==0 and h.size()==p.probe.seat.size(),h)
   verdict(pref+" +5mm lifted source control rejected",wrongbad==0 and h.size()==p.probe.seat.size(),wrongbad)
   var cv=p.probe.cavity
   var hg:Array=[]
   var wrongcap=0
   var badcavity=0
   for q in [Vector2.ZERO,Vector2(.002,.001),Vector2(-.002,.001),Vector2(.002,-.001),Vector2(-.002,-.001)]:
    var x=float(cv[0])+q.x
    var z=float(cv[1])+q.y
    var y=hits(vv,ii,x,z)
    if y.is_empty():
     badcavity+=1;continue
    var top:float=y[-1]
    hg.append(top)
    if abs(top-float(cv[2]))>float(cv[3]):badcavity+=1
    var tv=vv.duplicate()
    var ti=ii.duplicate()
    var n=tv.size()
    tv.append(Vector3(x-.007,aabb.end.y,z-.007))
    tv.append(Vector3(x+.013,aabb.end.y,z-.007))
    tv.append(Vector3(x-.007,aabb.end.y,z+.013))
    ti.append(n);ti.append(n+1);ti.append(n+2)
    var yy=hits(tv,ti,x,z)
    if yy.is_empty() or abs(yy[-1]-float(cv[2]))<=float(cv[3]):wrongcap+=1
   verdict(pref+" actual visible modeled cavity floor",badcavity==0 and hg.size()==5,hg)
   verdict(pref+" deliberately inserted cap rejects cavity contract",wrongcap==0 and hg.size()==5,wrongcap)
   if id.ends_with("004"):
    var g:Array=[]
    for z in [-.035,-.021,-.007,.007,.021,.035]:
     var t=hits(vv,ii,0,z)
     g.append(t[-1] if not t.is_empty() else -1.)
    var ok=true
    for t in g:
     if abs(t-.025)>.0003:ok=false
    verdict(pref+" six actual individual decorative raised grille bars",ok,g)
    var openings:Array=[]
    for z in [-.028,-.014,0.,.014,.028]:
     var t=hits(vv,ii,0,z)
     openings.append(t[-1] if not t.is_empty() else -1.)
    ok=true
    for t in openings:
     if abs(t-.0115)>.001:ok=false
    verdict(pref+" true gaps between bars to blind ceramic depression",ok,openings)
   verdict(pref+" authored LOD transition/cull",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-32)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
   results.append({"asset_id":id,"lod":lod,"triangles":ii.size()/3,"surfaces":surface_n,"bounds":[str(aabb.position),str(aabb.end)],"vertex_attributes":vv.size(),"shared_material":mi.material_override.resource_path})
  await physics_frame
  await physics_frame
  var pc=p.collision_probe.inside
  var space=node.get_world_3d().direct_space_state
  var a=Vector3(pc[0],pc[2],pc[1])
  var b=Vector3(pc[0],-.05,pc[1])
  var ray=PhysicsRayQueryParameters3D.create(a,b,1)
  var h=space.intersect_ray(ray)
  var actual=h.position.y if not h.is_empty() else -9.
  verdict(id+" actual native Jolt intended coarse envelope ray",not h.is_empty() and h.collider==body and abs(actual-float(pc[3]))<.0005,actual)
  var po=p.collision_probe.outside
  var outside=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(po[0],1.,po[2]),Vector3(po[0],-.05,po[2]),1))
  verdict(id+" actual native Jolt exterior no phantom proxy",outside.is_empty(),outside.is_empty())
  node.queue_free()
  await process_frame
 var fails=checks.filter(func(x):return not x.pass)
 var record={"engine":Engine.get_version_info().string,"scope":"Actual detached source-native geometry, authored LOD, material roles, Jolt envelope and wrong controls only; all art/actual receiving performance and acceptance held.","checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"results":results}
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(record,"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fails.size(),"failures":fails,"results":results}))
 quit(0 if fails.is_empty() else 1)
