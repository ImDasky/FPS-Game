extends SceneTree
var checks:Array=[]
var native_arrays:Dictionary={}
func rec(n:String,ok:bool,v:Variant)->void: checks.append({"name":n,"pass":ok,"observed":v})
func arrays(m:Mesh)->Dictionary:
 var v=PackedVector3Array();var ix=PackedInt32Array();var uv=PackedVector2Array();var no=PackedVector3Array();var ta=PackedFloat32Array()
 for s in range(m.get_surface_count()):
  var a=m.surface_get_arrays(s);var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  if ii.is_empty():
   ii.resize(vv.size())
   for i in range(vv.size()):ii[i]=i
  var st=v.size();v.append_array(vv)
  for i in ii:ix.append(st+i)
  uv.append_array(a[Mesh.ARRAY_TEX_UV]);no.append_array(a[Mesh.ARRAY_NORMAL]);ta.append_array(a[Mesh.ARRAY_TANGENT])
 return {"v":v,"i":ix,"uv":uv,"n":no,"t":ta}
func hits(v:PackedVector3Array,ix:PackedInt32Array,ax:int,p:Vector2)->Array:
 var oth=[0,1,2];oth.erase(ax);var out:Array=[]
 for k in range(0,ix.size(),3):
  var a=v[ix[k]];var b=v[ix[k+1]];var c=v[ix[k+2]];var j=oth[0];var h=oth[1]
  if p.x<minf(a[j],minf(b[j],c[j]))-1e-7 or p.x>maxf(a[j],maxf(b[j],c[j]))+1e-7 or p.y<minf(a[h],minf(b[h],c[h]))-1e-7 or p.y>maxf(a[h],maxf(b[h],c[h]))+1e-7:continue
  var u=Vector2(b[j]-a[j],b[h]-a[h]);var w=Vector2(c[j]-a[j],c[h]-a[h]);var q=p-Vector2(a[j],a[h]);var d=u.cross(w)
  if absf(d)<1e-12:continue
  var m=q.cross(w)/d;var z=u.cross(q)/d
  if m>=-1e-6 and z>=-1e-6 and m+z<=1.000001:out.append(a[ax]+m*(b[ax]-a[ax])+z*(c[ax]-a[ax]))
 out.sort();return out
func ray(space:PhysicsDirectSpaceState3D,inst:Node3D,fr:Vector3,to:Vector3,mask:int)->Dictionary:
 return space.intersect_ray(PhysicsRayQueryParameters3D.create(inst.to_global(fr),inst.to_global(to),mask))
func _initialize()->void:call_deferred("run")
func run()->void:
 var cfg:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://counter-cfg.json"))
 var p:Dictionary=cfg.source_profile;var policy:Dictionary=cfg.receiver_policy
 var wood=load("res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres");var laminate=load("res://Map001/Props/C-TABLE-006/materials/MAT_Linton_laminate.tres")
 rec("Original actual native separate source Wood092 ShaderMaterial and Linton registered laminate StandardMaterial",wood is ShaderMaterial and wood.shader!=null and laminate is StandardMaterial3D,[wood.resource_path,laminate.resource_path])
 var tex=[wood.get_shader_parameter("face_color"),wood.get_shader_parameter("face_normal"),wood.get_shader_parameter("face_rough"),wood.get_shader_parameter("end_color"),laminate.albedo_texture,laminate.normal_texture,laminate.roughness_texture,laminate.ao_texture]
 for t in tex:
  var im=Image.new();var e=im.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var native=t.get_image()
  var mip=native.get_mipmap_count();var sz=Vector2i(native.get_width(),native.get_height())
  # Original source import may use compression for some exact raw bodies; distinguish actual native resource identity/size from lossless level zero.
  var same_size=sz==Vector2i(im.get_width(),im.get_height());var readable=native!=null and not native.is_empty()
  rec("Actual exact source path and readable native PBR texture "+t.resource_path,e==OK and readable and same_size,[t.resource_path,str(sz),mip,native.get_format()])
 rec("Actual Linton four-channel nonmetallic pressed laminate native settings",laminate.normal_enabled and laminate.ao_enabled and absf(laminate.normal_scale-.42)<1e-5 and absf(laminate.roughness-.94)<1e-5 and absf(laminate.metallic)<1e-7,[laminate.normal_scale,laminate.roughness,laminate.metallic])
 var floor_scene=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn")
 var fv=PackedVector3Array();var fi=PackedInt32Array()
 for z in [-2.,0.]:
  var floor:Node3D=floor_scene.instantiate();floor.position=Vector3(-1.,0.,z);root.add_child(floor);var st=fi.size()
  for nm in ["Near","JointFill"]:
   var part:MeshInstance3D=floor.get_node(nm);var m=arrays(part.mesh);var base=fv.size()
   for v in m.v:fv.append(floor.position+part.position+v)
   for i in m.i:fi.append(base+i)
  rec("Exact original native Harecroft Near and JointFill source "+str(z),(fi.size()-st)/3==1516,(fi.size()-st)/3)
  var b:StaticBody3D=floor.get_node("FloorContact");b.collision_layer=2;var col:CollisionShape3D=b.get_node("NominalWalkingSurface")
  rec("Actual original source nominal grade shape "+str(z),col.shape is BoxShape3D and col.shape.size.is_equal_approx(Vector3(2,.15,2)) and col.position.is_equal_approx(Vector3(1,-.075,1)),[str(col.shape.size),str(col.position)])
 var ps=load("res://"+cfg.runtime_scene_path);var inst:Node3D=ps.instantiate();root.add_child(inst);inst.position=Vector3(cfg.receiver_position[0],0.,cfg.receiver_position[1])
 var col:StaticBody3D=inst.get_node("StaticFurnitureProxy");var cok=col.collision_layer==1 and col.collision_mask==0 and col.get_child_count()==p.collision.size()
 for q in p.collision:
  var c:CollisionShape3D=col.get_node(q.name);cok=cok and c.shape is BoxShape3D and c.position.is_equal_approx(Vector3(q.center[0],q.center[1],q.center[2])) and c.shape.size.is_equal_approx(Vector3(q.size[0],q.size[1],q.size[2]))
 rec("Actual original source-aligned static furniture collision all independent boxes",cok,col.get_child_count())
 await physics_frame
 await physics_frame
 var space=inst.get_world_3d().direct_space_state
 var records:Array=[]
 for lod in ["Near","Far"]:
  var allv=PackedVector3Array();var alli=PackedInt32Array();native_arrays[lod]={}
  for r in cfg.actual_source_meshes:
   if r.lod!=lod:continue
   var role=r.role;var mi:MeshInstance3D=inst.get_node(lod+"_"+role);var m=arrays(mi.mesh)
   rec(lod+"/"+role+" actual expected role resource/native ArrayMesh",(mi.material_override==wood if role=="wood" else mi.material_override==laminate) and mi.mesh.get_surface_count()==1,[mi.material_override.resource_path,mi.mesh.get_surface_count()])
   rec(lod+"/"+role+" exact actual native source triangle count",m.i.size()/3==r.triangles,m.i.size()/3)
   var dg=0;var du=0;var bad=0;var cut=0;var mixed=0
   for i in range(m.v.size()):
    if not m.v[i].is_finite() or not m.uv[i].is_finite() or not m.n[i].is_finite() or absf(m.n[i].length()-1.)>.006:bad+=1
   for t in m.t:
    if not is_finite(t):bad+=1
   for i in range(0,m.i.size(),3):
    var x=m.i[i];var y=m.i[i+1];var z=m.i[i+2]
    if (m.v[y]-m.v[x]).cross(m.v[z]-m.v[x]).length()<1e-12:dg+=1
    if absf((m.uv[y]-m.uv[x]).cross(m.uv[z]-m.uv[x]))<1e-12:du+=1
    if role=="wood":
     var k=int(absf(m.uv[x].y)>90.)+int(absf(m.uv[y].y)>90.)+int(absf(m.uv[z].y)>90.)
     if k==3:cut+=1
     elif k!=0:mixed+=1
   rec(lod+"/"+role+" finite complete actual native UV normals tangents and nondegenerate indexed triangles",dg==0 and du==0 and bad==0 and m.v.size()==m.uv.size() and m.v.size()==m.n.size() and m.t.size()==m.v.size()*4,[dg,du,bad,m.v.size()])
   if role=="wood":
    var expected=0
    for r0 in r.components:expected+=int(r0.source_cut_end_triangles)
    rec(lod+" real exact authored native Sella endcut UV shader branches",expected==cut and mixed==0,[cut,expected,mixed])
   rec(lod+"/"+role+" actual explicit authored LOD range",absf(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else absf(mi.visibility_range_begin-float(p.lod))<1e-5 and absf(mi.visibility_range_end-38.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
   var start=allv.size();allv.append_array(m.v)
   for i in m.i:alli.append(start+i)
   var nv=[]
   for v in m.v:nv.append([v.x,v.y,v.z])
   var ni=[]
   for j in range(0,m.i.size(),3):ni.append([m.i[j],m.i[j+1],m.i[j+2]])
   native_arrays[lod][role]={"native_vertices":nv,"native_indices":ni}
  var foot_bad=0;var gap_bad=0;var wrong_bad=0;var missing=0;var grade_bad=0;var samples:Array=[]
  for q in cfg.sole_points:
   var hh=hits(allv,alli,1,Vector2(q[0],q[1]));var world=inst.to_global(Vector3(q[0],0.,q[1]));var ff=hits(fv,fi,1,Vector2(world.x,world.z))
   var gp=ray(space,inst,Vector3(q[0],.04,q[1]),Vector3(q[0],-.03,q[1]),2)
   if gp.is_empty() or absf(gp.position.y)>policy.native_foot_abs_m:grade_bad+=1
   if hh.is_empty() or ff.is_empty():missing+=1;continue
   var gap=inst.to_global(Vector3(q[0],hh[0],q[1])).y-ff[-1]
   if absf(hh[0])>policy.native_foot_abs_m:foot_bad+=1
   if gap < -policy.actual_penetration_max_m or gap>policy.actual_visual_foot_max_gap_m:gap_bad+=1
   inst.position.y=policy.negative_lift_m;var wrong=inst.to_global(Vector3(q[0],hh[0],q[1])).y-ff[-1];inst.position.y=0.
   if wrong<=policy.actual_visual_foot_max_gap_m:wrong_bad+=1
   samples.append({"point":q,"actual_native_bottom":hh[0],"floor_top":ff[-1],"gap_m":gap,"raised_wrong_gap_m":wrong})
  rec(lod+" real native soles, original source static grade and selected original floor source relief",foot_bad==0 and gap_bad==0 and missing==0 and grade_bad==0,[foot_bad,gap_bad,missing,grade_bad,samples.size()])
  rec(lod+" actual +5mm raised wrong placement rejected",wrong_bad==0 and missing==0,wrong_bad)
  var bounds=AABB(allv[0],Vector3.ZERO)
  for v in allv:bounds=bounds.expand(v)
  var body_bad=0;var body_n=0;var body_min=99.;var body_miss=0
  for x in range(11):
   for z in range(11):
    var px=lerpf(bounds.position.x+.015,bounds.end.x-.015,float(x)/10.);var pz=lerpf(bounds.position.z+.015,bounds.end.z-.015,float(z)/10.);var hh=hits(allv,alli,1,Vector2(px,pz))
    if hh.is_empty():continue
    var world=inst.to_global(Vector3(px,hh[0],pz));var ff=hits(fv,fi,1,Vector2(world.x,world.z))
    if ff.is_empty():body_miss+=1;continue
    var gap=world.y-ff[-1];body_min=minf(body_min,gap);body_n+=1
    if gap< -policy.actual_penetration_max_m:body_bad+=1
  rec(lod+" whole sampled original native footprint nonpenetration",body_n>=50 and body_bad==0 and body_miss==0 and bounds.position.y>=-.00015,[body_n,body_bad,body_miss,body_min])
  for y in [.24,.62]:
   var a=hits(allv,alli,2,Vector2(-.25,y));rec(lod+" real left open bay front access and actual independent back "+str(y),not a.is_empty() and absf(a[-1]+.246)<.00015,a)
  var toe=hits(allv,alli,2,Vector2(0,.055));rec(lod+" true front toe undercut unobstructed between actual side runners",toe.is_empty(),toe)
  var top=hits(allv,alli,1,Vector2(-.25,.08));rec(lod+" actual worktop and separate .003m top cap thickness",top.size()>=4 and absf(top[-1]-.897)<.00015 and top.any(func(h):return absf(h-.894)<.00015),top)
  var face1=hits(allv,alli,2,Vector2(.32,.675));var seam=hits(allv,alli,2,Vector2(.32,.683));var face2=hits(allv,alli,2,Vector2(.32,.69))
  rec(lod+" actual independent fixed lower/upper faces with recessed center reveal",not face1.is_empty() and not face2.is_empty() and not seam.is_empty() and absf(face1[-1]-.258)<.00015 and absf(face2[-1]-.258)<.00015 and absf(seam[-1]+.246)<.00015,[face1,seam,face2])
  records.append({"lod":lod,"actual_bounds_m":[str(bounds.position),str(bounds.end)],"selected_receiver_source_samples":samples,"whole_sampled_count":body_n,"whole_min_gap_m":body_min})
 var toe=ray(space,inst,Vector3(0,.055,.7),Vector3(0,.055,-.4),1);rec("Actual native static proxy retains real center undercut",toe.is_empty(),toe.get("position"))
 for q in [[-.25,.24],[-.25,.62],[.32,.675],[.32,.683],[.32,.69]]:
  var g=ray(space,inst,Vector3(q[0],q[1],.65),Vector3(q[0],q[1],-.4),1);var want=-.246 if q[0]<0. or absf(q[1]-.683)<.0001 else .258
  rec("Actual static proxy access/reveal against actual source profile "+str(q),not g.is_empty() and g.collider==col and absf(inst.to_local(g.position).z-want)<.0002,str(g.get("position")))
 var top=ray(space,inst,Vector3(-.25,1.2,.08),Vector3(-.25,.65,.08),1);rec("Actual native source worktop static contact",not top.is_empty() and top.collider==col and absf(top.position.y-.897)<.0002,top.get("position"))
 # Actual engine negative: move whole original scene and independently test source floor / native body query separation, then restore.
 inst.position.y=.025;await physics_frame;await physics_frame
 var g=ray(space,inst,Vector3(-.25,1.2,.08),Vector3(-.25,.65,.08),1);rec("Native +25mm wrong moved static contact observed",not g.is_empty() and absf(g.position.y-.922)<.0002,g.get("position"))
 inst.position.y=0.;await physics_frame;await physics_frame
 var r=ray(space,inst,Vector3(-.25,1.2,.08),Vector3(-.25,.65,.08),1);rec("Original native collision pose restored",not r.is_empty() and absf(r.position.y-.897)<.0002,r.get("position"))
 var a=FileAccess.open(OS.get_environment("COUNTER_ARRAYS"),FileAccess.WRITE);a.store_string(JSON.stringify(native_arrays));a.close()
 var failed=checks.filter(func(x):return not x.pass);var report={"engine":Engine.get_version_info().string,"scope":"Actual native detached original static decorative counter and original Harecroft source receiver. Whole visuals, operational appliances/plumbing/doors, game, performance and integration not verified.","checks_total":checks.size(),"checks_failed":failed.size(),"checks":checks,"records":records,"predeclared_receiver_policy":policy}
 var f=FileAccess.open(OS.get_environment("COUNTER_REPORT"),FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close();print(JSON.stringify({"total":checks.size(),"failed":failed}))
 quit(0 if failed.is_empty() else 1)
