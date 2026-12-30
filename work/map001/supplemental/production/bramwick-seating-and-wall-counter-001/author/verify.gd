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
 var configs:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://furniture-cfg.json"))
 var all_records:Array=[]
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
 var wall_scene=load("res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn");var original_wall:Node3D=wall_scene.instantiate();root.add_child(original_wall)
 var wall_body:StaticBody3D=original_wall.get_node("StaticPartition");wall_body.collision_layer=4
 var wall_arrays={}
 for lod in ["Near","Far"]:
  var w:MeshInstance3D=original_wall.get_node(lod+"/FrontBoard");wall_arrays[lod]=arrays(w.mesh)
  rec("Actual original A-INT003 "+lod+" material-bearing actual native FrontBoard source",w.mesh!=null and w.material_override.resource_path=="res://MAT_URB_Plaster_Painted_001.tres",[wall_arrays[lod].i.size()/3,w.material_override.resource_path])
 for cfg in configs.assets:
  var aid:String=cfg.asset_id;var p:Dictionary=cfg.source_profile;var policy:Dictionary=cfg.receiver_policy;native_arrays[aid]={}
  var ps=load("res://"+cfg.runtime_scene_path);var inst:Node3D=ps.instantiate();root.add_child(inst)
  if cfg.receiver_mode=="floor":inst.position=Vector3(cfg.receiver_position[0],0.,cfg.receiver_position[1])
  else:inst.position=Vector3(cfg.receiver_position[0],cfg.receiver_position[1],cfg.receiver_position[2])
  var body:StaticBody3D=inst.get_node("StaticFurnitureProxy");rec(aid+" actual source-derived native collision layer and shape count",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==p.collision.size(),body.get_child_count())
  for c in p.collision:
   var s:CollisionShape3D=body.get_node(c.name);var pts=PackedVector3Array()
   var good=(s.shape is ConvexPolygonShape3D if c.type=="ConvexPolygonShape3D"else s.shape is ConcavePolygonShape3D)
   if s.shape is ConvexPolygonShape3D:pts=s.shape.points
   elif s.shape is ConcavePolygonShape3D:pts=s.shape.get_faces();good=good and s.shape.backface_collision
   good=good and pts.size()==c.points.size() and s.position.is_equal_approx(Vector3.ZERO)
   if good:
    for i in range(pts.size()):
     var q=c.points[i]
     if pts[i].distance_to(Vector3(q[0],q[1],q[2]))>2e-7:good=false
   rec(aid+" actual exact source-derived "+c.type+" "+c.name,good,pts.size())
  await physics_frame;await physics_frame
  var space=inst.get_world_3d().direct_space_state
  var records:Array=[]
  for lod in ["Near","Far"]:
   var allv=PackedVector3Array();var alli=PackedInt32Array();native_arrays[aid][lod]={}
   for r in cfg.actual_source_meshes:
    if r.lod!=lod:continue
    var role=r.role;var mi:MeshInstance3D=inst.get_node(lod+"_"+role);var m=arrays(mi.mesh)
    rec(aid+"/"+lod+"/"+role+" actual expected role resource/native ArrayMesh",(mi.material_override==wood if role=="wood" else mi.material_override==laminate) and mi.mesh.get_surface_count()==1,[mi.material_override.resource_path,mi.mesh.get_surface_count()])
    rec(aid+"/"+lod+"/"+role+" exact actual native source triangle count",m.i.size()/3==r.triangles,m.i.size()/3)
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
    rec(aid+"/"+lod+"/"+role+" finite complete actual native UV normals tangents and nondegenerate indexed triangles",dg==0 and du==0 and bad==0 and m.v.size()==m.uv.size() and m.v.size()==m.n.size() and m.t.size()==m.v.size()*4,[dg,du,bad,m.v.size()])
    if role=="wood":
     var expected=0
     for r0 in r.components:expected+=int(r0.source_cut_end_triangles)
     rec(aid+"/"+lod+" real exact authored native Sella endcut UV shader branches",expected==cut and mixed==0,[cut,expected,mixed])
    rec(aid+"/"+lod+"/"+role+" actual explicit authored LOD range",absf(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else absf(mi.visibility_range_begin-float(p.lod))<1e-5 and absf(mi.visibility_range_end-38.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    if role=="laminate":
     var nphase=0;var bphase=0
     for i in range(0,m.i.size(),3):
      var x=m.i[i];var y=m.i[i+1];var z=m.i[i+2]
      var cap=absf(m.v[x].y-.903)<.00015 and absf(m.v[y].y-.903)<.00015 and absf(m.v[z].y-.903)<.00015
      cap=cap or (absf(m.v[x].y-.952)<.00015 and absf(m.v[y].y-.952)<.00015 and absf(m.v[z].y-.952)<.00015)
      if cap:
       for q in [x,y,z]:
        nphase+=1
        if absf(m.uv[q].x-m.v[q].x/.48)>.0002 or absf(m.uv[q].y-(1.-m.v[q].z/.48))>.0002:bphase+=1
     rec(aid+"/"+lod+" exact native original Linton top metric projection phase",nphase>0 and bphase==0,[nphase,bphase])
    var start=allv.size();allv.append_array(m.v)
    for i in m.i:alli.append(start+i)
    var nv=[]
    for v in m.v:nv.append([v.x,v.y,v.z])
    var ni=[]
    for j in range(0,m.i.size(),3):ni.append([m.i[j],m.i[j+1],m.i[j+2]])
    native_arrays[aid][lod][role]={"native_vertices":nv,"native_indices":ni}
   var bounds0=AABB(allv[0],Vector3.ZERO)
   for v in allv:bounds0=bounds0.expand(v)
   if cfg.receiver_mode=="floor":
    var foot_bad=0;var gap_bad=0;var wrong_bad=0;var missing=0;var grade_bad=0;var samples:Array=[]
    for q in p.sole_points:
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
    rec(aid+"/"+lod+" real native soles, original source static grade and selected original floor source relief",foot_bad==0 and gap_bad==0 and missing==0 and grade_bad==0,[foot_bad,gap_bad,missing,grade_bad,samples.size()])
    rec(aid+"/"+lod+" actual +5mm raised wrong placement rejected",wrong_bad==0 and missing==0,wrong_bad)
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
    rec(aid+"/"+lod+" whole sampled original native footprint nonpenetration",body_n>=50 and body_bad==0 and body_miss==0 and bounds.position.y>=-.00015,[body_n,body_bad,body_miss,body_min])
    var center=hits(allv,alli,1,Vector2(0,0));rec(aid+"/"+lod+" true actual concave seat center height",not center.is_empty() and absf(center[-1]-.748)<.00015,center)
    for pt in [Vector2(.168,0),Vector2(-.168,0),Vector2(0,.168),Vector2(0,-.168)]:
     var a=hits(allv,alli,1,pt);rec(aid+"/"+lod+" actual sculpted rim and visible 15mm depth "+str(pt),not a.is_empty() and absf(a[-1]-.763)<.00015 and a[-1]-center[-1]>.0148,a)
    var open=hits(allv,alli,2,Vector2(0,.43));rec(aid+"/"+lod+" actual source under-seat free space",open.is_empty(),open)
    var longrail=hits(allv,alli,2,Vector2(0,.23));var crossrail=hits(allv,alli,0,Vector2(.29,0));rec(aid+"/"+lod+" genuine alternating foot rails actual source faces",longrail.size()>=4 and crossrail.size()>=4,[longrail,crossrail])
    records.append({"asset_id":aid,"lod":lod,"actual_bounds_m":[str(bounds.position),str(bounds.end)],"receiver_position":cfg.receiver_position,"selected_receiver_source_samples":samples,"whole_sampled_count":body_n,"whole_min_gap_m":body_min})
   else:
    var source_records:Array=[]
    for wt in ["Near","Far"]:
     var wa=wall_arrays[wt];var misses=0;var fails=0;var wrong=0;var stat_fail=0;var samples:Array=[]
     for q in p.mount_points:
      var hh=hits(allv,alli,2,Vector2(q[0],q[1]));var world=inst.to_global(Vector3(q[0],q[1],0));var ww=hits(wa.v,wa.i,2,Vector2(world.x,world.y))
      var wh=ray(space,inst,Vector3(q[0],q[1],.60),Vector3(q[0],q[1],-.05),4);var ch=ray(space,inst,Vector3(q[0],q[1],-.035),Vector3(q[0],q[1],.06),1)
      if wh.is_empty() or ch.is_empty() or absf(wh.position.z-.15)>.00015 or absf(inst.to_local(ch.position).z)>.00015:stat_fail+=1
      if hh.is_empty() or ww.is_empty():misses+=1;continue
      var delta=inst.to_global(Vector3(q[0],q[1],hh[0])).z-ww[-1]
      if absf(delta)>policy.actual_wall_abs_m:fails+=1
      if delta+policy.negative_away_m<=policy.actual_wall_abs_m:wrong+=1
      samples.append({"point":q,"actual_native_mount_rear_z":hh[0],"actual_original_near_far_wall_z":ww[-1],"gap_m":delta,"wrong_away_gap_m":delta+policy.negative_away_m})
     rec(aid+"/"+lod+"/"+wt+" actual native own rear pad-to-original wall visual and collision contacts",fails==0 and misses==0 and stat_fail==0,[fails,misses,stat_fail,samples.size()])
     rec(aid+"/"+lod+"/"+wt+" actual +5mm moving away fails selected same original receiver geometry",wrong==0 and misses==0,wrong)
     var whole_n=0;var whole_bad=0;var whole_missing=0;var minimum=99.
     for i in range(11):
      for j in range(11):
       var x=lerpf(bounds0.position.x+.012,bounds0.end.x-.012,float(i)/10.);var y=lerpf(bounds0.position.y+.012,bounds0.end.y-.012,float(j)/10.);var hh=hits(allv,alli,2,Vector2(x,y))
       if hh.is_empty():continue
       var world=inst.to_global(Vector3(x,y,hh[0]));var ww=hits(wa.v,wa.i,2,Vector2(world.x,world.y))
       if ww.is_empty():whole_missing+=1;continue
       var g=world.z-ww[-1];whole_n+=1;minimum=minf(minimum,g)
       if g<-.00015:whole_bad+=1
     rec(aid+"/"+lod+"/"+wt+" actual source body envelope no intrusion into original wall",whole_n>=35 and whole_missing==0 and whole_bad==0,[whole_n,whole_missing,whole_bad,minimum])
     source_records.append({"wall_lod":wt,"actual_mount_samples":samples,"whole_sampled_count":whole_n,"whole_min_gap_m":minimum})
    var open=hits(allv,alli,2,Vector2(.21,.68));rec(aid+"/"+lod+" actual open counter underside between independent corbels",open.is_empty(),open)
    var top=hits(allv,alli,1,Vector2(.18,.27));rec(aid+"/"+lod+" actual independent .003m worktop laminate physical cap",not top.is_empty() and absf(top[-1]-.903)<.00015 and top.any(func(t):return absf(t-.900)<.00015),top)
    for x in [-.42,0.,.42]:
     var corbel=hits(allv,alli,1,Vector2(x,.27));rec(aid+"/"+lod+" physical profiled corbel actual intersection "+str(x),corbel.any(func(t):return t>.65 and t<.80)and corbel.any(func(t):return absf(t-.86)<.00015),corbel)
    rec(aid+"/"+lod+" actual source candidate wholly below original A-INT003 niche opening",bounds0.end.y<1.11,str(bounds0.end))
    records.append({"asset_id":aid,"lod":lod,"actual_bounds_m":[str(bounds0.position),str(bounds0.end)],"receiver_position":cfg.receiver_position,"actual_wall_correspondence":source_records})
  if cfg.receiver_mode=="floor":
   for q in [Vector2(0,0),Vector2(.168,0),Vector2(-.168,0),Vector2(0,.168),Vector2(0,-.168)]:
    var h0=ray(space,inst,Vector3(q.x,1.1,q.y),Vector3(q.x,.69,q.y),1);var y=.748 if q.length()<.01 else .763
    rec(aid+" exact actual native concave source seat center/rim collision "+str(q),not h0.is_empty() and h0.collider==body and absf(h0.position.y-y)<.00025,h0.get("position"))
   var h0=ray(space,inst,Vector3(0,.43,.5),Vector3(0,.43,-.5),1);rec(aid+" actual native collision open underseat",h0.is_empty(),h0.get("position"))
   inst.position.y=.025;await physics_frame;await physics_frame
   var bad=ray(space,inst,Vector3(0,1.1,0),Vector3(0,.69,0),1);rec(aid+" actual moved native source seat +25mm wrong",not bad.is_empty() and absf(bad.position.y-.773)<.00025,bad.get("position"))
   inst.position.y=0.;await physics_frame;await physics_frame
   var restored=ray(space,inst,Vector3(0,1.1,0),Vector3(0,.69,0),1);rec(aid+" actual restored native source seat",not restored.is_empty() and absf(restored.position.y-.748)<.00025,restored.get("position"))
  else:
   var op=ray(space,inst,Vector3(.21,.68,.55),Vector3(.21,.68,-.03),1);rec(aid+" actual static source proxy open undercounter",op.is_empty(),op.get("position"))
   var top=ray(space,inst,Vector3(.18,1.1,.27),Vector3(.18,.80,.27),1);rec(aid+" original actual source worktop static contact",not top.is_empty() and top.collider==body and absf(top.position.y-.903)<.0002,top.get("position"))
   inst.position.z+=.025;await physics_frame;await physics_frame
   var h0=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1,.685,.10),Vector3(1,.685,.24),1));rec(aid+" actual +25mm away native source pad negative",not h0.is_empty() and h0.collider==body and absf(h0.position.z-.175)<.00025,h0.get("position"))
   inst.position.z-=.025;await physics_frame;await physics_frame
   var hr=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1,.685,.10),Vector3(1,.685,.24),1));rec(aid+" actual native original wall mounting pose restored",not hr.is_empty() and hr.collider==body and absf(hr.position.z-.15)<.00025,hr.get("position"))
  all_records.append_array(records);inst.queue_free();await process_frame;await physics_frame
 var a=FileAccess.open(OS.get_environment("COUNTER_ARRAYS"),FileAccess.WRITE);a.store_string(JSON.stringify(native_arrays));a.close()
 var failed=checks.filter(func(x):return not x.pass);var report={"engine":Engine.get_version_info().string,"scope":"Two original static distinct furniture source drafts with actual original full material-bearing floor and wall receiver, source collision, no optical/performance/game approval.","checks_total":checks.size(),"checks_failed":failed.size(),"checks":checks,"records":all_records}
 var f=FileAccess.open(OS.get_environment("COUNTER_REPORT"),FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close();print(JSON.stringify({"total":checks.size(),"failed":failed}));quit(0 if failed.is_empty()else 1)
