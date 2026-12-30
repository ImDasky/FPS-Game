extends SceneTree
var checks:Array=[]
var results:Array=[]
func verdict(name:String,ok:bool,observed:Variant)->void:
 checks.append({"name":name,"pass":ok,"observed":observed})
func ray_axis(v:PackedVector3Array,ix:PackedInt32Array,axis:int,a0:float,a1:float)->Array:
 var oth=[0,1,2]
 oth.erase(axis)
 var out:Array=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]]
  var b=v[ix[i+1]]
  var c=v[ix[i+2]]
  var u=Vector2(b[oth[0]]-a[oth[0]],b[oth[1]]-a[oth[1]])
  var w=Vector2(c[oth[0]]-a[oth[0]],c[oth[1]]-a[oth[1]])
  var q=Vector2(a0-a[oth[0]],a1-a[oth[1]])
  var d=u.cross(w)
  if abs(d)<1e-12:continue
  var k=q.cross(w)/d
  var m=u.cross(q)/d
  if k>=-1e-6 and m>=-1e-6 and k+m<=1.000001:out.append(a[axis]+k*(b[axis]-a[axis])+m*(c[axis]-a[axis]))
 out.sort()
 return out
func _initialize()->void:
 call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json")).specs
 var wood=load("res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres")
 var fitting=load("res://Map001/Props/C-TABLE-003/MAT_SellaFittings.tres")
 verdict("Exact existing native Wood092 ShaderMaterial and resource shader",wood is ShaderMaterial and wood.shader!=null,[wood.resource_path,wood.shader.resource_path])
 var roles:Array=[]
 for q in ["face_color","face_rough","face_normal","end_color"]:
  var t=wood.get_shader_parameter(q)
  if t!=null:roles.append(t.resource_path)
 verdict("Actual four native wood face/cut role source links",roles.size()==4,roles)
 verdict("Exact original fitting native PBR atlas links",fitting is StandardMaterial3D and fitting.albedo_texture!=null and fitting.normal_texture!=null and fitting.roughness_texture!=null and fitting.metallic_texture!=null,fitting.resource_path)
 for id in cfg:
  var p:Dictionary=cfg[id]
  var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual loaded PackedScene",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate()
  root.add_child(inst)
  var body:StaticBody3D=inst.get_node("StaticFurnitureProxy")
  verdict(id+" explicit native static collision layer/mask count",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==p.collision.size(),body.get_child_count())
  for q in p.collision:
   var sh:CollisionShape3D=body.get_node(q.name)
   if q.kind=="box":
    var pos=Vector3(q.center[0],q.center[1],q.center[2])
    var siz=Vector3(q.size[0],q.size[1],q.size[2])
    verdict(id+"/"+q.name+" actual native box position/size",sh.shape is BoxShape3D and sh.position.is_equal_approx(pos) and sh.shape.size.is_equal_approx(siz),[str(sh.position),str(sh.shape.size)])
   else:
    var pts=sh.shape.points if sh.shape is ConvexPolygonShape3D else PackedVector3Array()
    var good=pts.size()==q.points.size()
    if good:
     for j in range(pts.size()):
      if not pts[j].is_equal_approx(Vector3(q.points[j][0],q.points[j][1],q.points[j][2])):good=false
    verdict(id+"/"+q.name+" actual native fan-board convex envelope points",good,pts.size())
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/"
   var whole_v=PackedVector3Array()
   var whole_i=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var role:String=r.role
    var mi:MeshInstance3D=inst.get_node(lod+"_"+role)
    var mat=wood if role=="wood" else fitting
    var mesh=mi.mesh
    verdict(pref+role+" actual shared material and one role surface",mi.material_override==mat and mesh.get_surface_count()==1,[mi.material_override.resource_path,mesh.get_surface_count()])
    var ar=mesh.surface_get_arrays(0)
    var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
    var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV]
    var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL]
    var tan:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT]
    var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for j in range(v.size()):ix[j]=j
    var geom_bad=0
    var uv_bad=0
    var normal_bad=0
    var nonfinite=0
    var mixed_cut=0
    var ct=0
    for j in range(v.size()):
     if not v[j].is_finite() or not uv[j].is_finite():nonfinite+=1
     if not nor[j].is_finite() or abs(nor[j].length()-1.)>.006:normal_bad+=1
    for q in tan:
     if not is_finite(q):nonfinite+=1
    for j in range(0,ix.size(),3):
     var a=ix[j]
     var b=ix[j+1]
     var c=ix[j+2]
     if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-11:geom_bad+=1
     if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-11:uv_bad+=1
     var count=int(abs(uv[a].y)>90.)+int(abs(uv[b].y)>90.)+int(abs(uv[c].y)>90.)
     if count==3:ct+=1
     elif count>0:mixed_cut+=1
    var source_ct=0
    for q in r.components:source_ct+=int(q.source_cut_end_triangles)
    verdict(pref+role+" exact actual source triangle count",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+role+" actual complete native finite UV/normal/tangent",nonfinite==0 and normal_bad==0 and uv.size()==v.size() and nor.size()==v.size() and tan.size()==v.size()*4,{"nonfinite":nonfinite,"normal_bad":normal_bad,"verts":v.size(),"tangents":tan.size()})
    verdict(pref+role+" actual mesh/UV nondegenerate",geom_bad==0 and uv_bad==0,{"geom":geom_bad,"uv":uv_bad})
    verdict(pref+role+" actual true original cut-end UV branch, no mixed-marker face",mixed_cut==0 and ct==source_ct,{"expected":source_ct,"observed":ct,"mixed":mixed_cut})
    verdict(pref+role+" native authored LOD switch/no extra role cull",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-38.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    var offset=whole_v.size()
    whole_v.append_array(v)
    for x in ix:whole_i.append(x+offset)
    results.append({"id":id,"lod":lod,"role":role,"triangles":ix.size()/3,"surface_count":mesh.get_surface_count(),"native_vertices":v.size(),"source_cut_end_triangles":source_ct,"actual_cut_end_triangles":ct,"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)]})
   var ax=1 if p.seat_mode=="floor" else 2
   var seats:Array=[]
   var seat_bad=0
   var wrong=0
   for q in p.seat_points:
    var h=ray_axis(whole_v,whole_i,ax,q[0],q[1])
    if h.is_empty():
     seat_bad+=1;continue
    var v:float=h[0]
    seats.append(v)
    if abs(v)>.00012:seat_bad+=1
    if abs(v+.005)<=.00012:wrong+=1
   verdict(pref+" actual floor or wall datum ray seats",seat_bad==0 and seats.size()==p.seat_points.size(),seats)
   verdict(pref+" actual wrong +5mm float control fails seat",wrong==0 and seats.size()==p.seat_points.size(),wrong)
   var pp=p.native_ray.probe_xy
   var h=ray_axis(whole_v,whole_i,1,pp[0],pp[1])
   var matched:Array=[]
   var bad_top=0
   for target in p.native_ray.tops:
    var d=100.
    var seen=-1.
    for q in h:
     if abs(q-float(target))<d:
      d=abs(q-float(target));seen=q
    matched.append(seen)
    if d>.0003:bad_top+=1
   verdict(pref+" actual multiple usable shelf top surface datums",bad_top==0,matched)
   var zc=p.native_ray.clear_z
   var h2=ray_axis(whole_v,whole_i,2,zc[0],zc[1])
   var obstructed=0
   for q in h2:
    if q>=min(zc[2],zc[3]) and q<=max(zc[2],zc[3]):obstructed+=1
   verdict(pref+" actual front open bay no phantom geometry",obstructed==0,obstructed)
  await physics_frame
  await physics_frame
  var space=inst.get_world_3d().direct_space_state
  var zc=p.native_ray.clear_z
  var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(zc[0],zc[1],zc[2]),Vector3(zc[0],zc[1],zc[3]),1))
  verdict(id+" actual native Jolt open bay does not have solid rectangular blocker",h.is_empty(),h.is_empty())
  var q=p.native_ray.probe_xy
  h=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q[0],2.3,q[1]),Vector3(q[0],-.03,q[1]),1))
  var target:float=p.native_ray.tops[-1]
  var height=h.position.y if not h.is_empty() else -10.
  verdict(id+" actual native Jolt top support proxy near authored top plane",not h.is_empty() and h.collider==body and abs(height-target)<.004,[height,target])
  inst.queue_free()
  await process_frame
 var fails=checks.filter(func(x):return not x.pass)
 var output={"engine":Engine.get_version_info().string,"scope":"Actual Godot native source role mesh import/UV/datum/top/open bay and Jolt proxy checks only; no graphics or final visual acceptance.","checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"results":results}
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(output,"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fails.size(),"failures":fails,"results":results}))
 quit(0 if fails.is_empty() else 1)
