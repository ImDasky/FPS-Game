extends SceneTree
var checks:Array=[]
var results:Array=[]
var receiver_records:Array=[]
func verdict(n:String,ok:bool,obs:Variant)->void:checks.append({"name":n,"pass":ok,"observed":obs})
func mesh_arrays(mesh:Mesh)->Dictionary:
 var v=PackedVector3Array();var ix=PackedInt32Array()
 for s in range(mesh.get_surface_count()):
  var a=mesh.surface_get_arrays(s);var v0:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var i0:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  if i0.is_empty():
   i0.resize(v0.size())
   for i in range(v0.size()):i0[i]=i
  var st=v.size();v.append_array(v0)
  for i in i0:ix.append(st+i)
 return {"v":v,"i":ix}
func hits(v:PackedVector3Array,ix:PackedInt32Array,axis:int,x:float,y:float)->Array:
 var oth=[0,1,2];oth.erase(axis);var out:Array=[]
 for k in range(0,ix.size(),3):
  var a=v[ix[k]];var b=v[ix[k+1]];var c=v[ix[k+2]]
  var j=oth[0];var h=oth[1]
  if x<minf(a[j],minf(b[j],c[j]))-1e-7 or x>maxf(a[j],maxf(b[j],c[j]))+1e-7 or y<minf(a[h],minf(b[h],c[h]))-1e-7 or y>maxf(a[h],maxf(b[h],c[h]))+1e-7:continue
  var u=Vector2(b[j]-a[j],b[h]-a[h]);var w=Vector2(c[j]-a[j],c[h]-a[h]);var q=Vector2(x-a[j],y-a[h]);var d=u.cross(w)
  if abs(d)<1e-12:continue
  var m=q.cross(w)/d;var z=u.cross(q)/d
  if m>=-1e-6 and z>=-1e-6 and m+z<=1.000001:out.append(a[axis]+m*(b[axis]-a[axis])+z*(c[axis]-a[axis]))
 out.sort();return out
func _initialize()->void:call_deferred("run")
func run()->void:
 var config=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json"));var cfg=config.specs;var ranges=config.guarded_atlas_regions
 var material=load("res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres")
 verdict("Actual one original Fenside native four role PBR material",material is StandardMaterial3D and material.normal_enabled and material.albedo_texture!=null and material.roughness_texture!=null and material.normal_texture!=null and material.metallic_texture!=null,material.resource_path)
 for q in ["BaseColor","Roughness","NormalGL","Metallic"]:
  var path="res://Map001/Props/B-MAILBOX-001/textures/Fenside47_"+q+".png"
  var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(path));var native=load(path).get_image();var m=native.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8);native.convert(Image.FORMAT_RGB8)
  var a=src.get_data();var b=native.get_data().slice(0,1024*1024*3)
  verdict("Actual exact existing original "+q+" 1024 native RGB role, mip count 10",e==OK and m==10 and a==b and a.size()==3145728,[m,a.size(),a==b])
 var ground_scene=load("res://receiver/threshold/D-SIDEWALK-003.tscn")
 var ground:Node3D=ground_scene.instantiate();ground.position=Vector3(0,-.10,0);root.add_child(ground)
 await process_frame
 await physics_frame
 var gn:MeshInstance3D=ground.get_node("Near")
 var gdata=mesh_arrays(gn.mesh)
 verdict("Exact existing actual generated D-SIDEWALK-003 Near native source faces and original grade y.1 transform -.1",gdata.i.size()/3==4700,[gdata.i.size()/3,str(ground.position)])
 var gb:StaticBody3D=ground.get_node("WalkGrade");gb.collision_layer=2
 var gc:CollisionShape3D=gb.get_node("ContinuousDetachedGrade")
 verdict("Same original detached ground grade shape/pivot",gc.shape is BoxShape3D and gc.shape.size.is_equal_approx(Vector3(1.8,.13,4.)) and gc.position.is_equal_approx(Vector3(1.1,.035,-2.)),[str(gc.shape.size),str(gc.position)])
 var wall=load("res://assets/map001/architecture/A-WALL-007/SM_URB_RidgemerePiercedRenderedShell_007.obj")
 var wd=mesh_arrays(wall)
 verdict("Actual exact native Ridgemere near visual shell source loaded",wall is ArrayMesh and wd.i.size()>10000,[wall.resource_path,wd.i.size()/3])
 await physics_frame
 for id in cfg:
  var p:Dictionary=cfg[id]
  var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" native PackedScene actual",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate();root.add_child(inst)
  var body:StaticBody3D=inst.get_node("OpaqueStaticBody");var col:CollisionShape3D=body.get_node("BodyEnvelope");var cr=p.collision
  verdict(id+" intentional static coarse body box exact from authored source",body.collision_layer==1 and body.collision_mask==0 and col.shape is BoxShape3D and col.position.is_equal_approx(Vector3(cr[0],cr[1],cr[2])) and col.shape.size.is_equal_approx(Vector3(cr[3],cr[4],cr[5])),[str(col.position),str(col.shape.size)])
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/"
   var mi:MeshInstance3D=inst.get_node(lod);var mesh=mi.mesh
   verdict(pref+" one shared exact original PBR material surface",mi.material_override==material and mesh.get_surface_count()==1,[mi.material_override.resource_path,mesh.get_surface_count()])
   var ar=mesh.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var ta:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
   if ix.is_empty():
    ix.resize(v.size())
    for i in range(v.size()):ix[i]=i
   var dg=0;var du=0;var nf=0;var nt=0;var unauthorized=0;var rolecounts={"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
   for i in range(v.size()):
    if not v[i].is_finite() or not uv[i].is_finite():nf+=1
    if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:nt+=1
   for t in ta:
    if not is_finite(t):nf+=1
   for j in range(0,ix.size(),3):
    var a=ix[j];var b=ix[j+1];var c=ix[j+2]
    if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-12:dg+=1
    if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-12:du+=1
    var role=""
    for r in ranges:
     var rr=ranges[r]
     if minf(uv[a].x,minf(uv[b].x,uv[c].x))>=rr[0]-.00015 and maxf(uv[a].x,maxf(uv[b].x,uv[c].x))<=rr[1]+.00015:role=r;break
    if role=="":unauthorized+=1
    else:rolecounts[role]+=1
   verdict(pref+" exact actual source triangles",ix.size()/3==p.triangles[lod],ix.size()/3)
   verdict(pref+" actual native finite complete normal UV tangent arrays",nf==0 and nt==0 and uv.size()==v.size() and nor.size()==v.size() and ta.size()==v.size()*4,[nf,nt,v.size()])
   verdict(pref+" no actual native geometric or UV degeneracy",dg==0 and du==0,{"geometry":dg,"UV":du})
   var roles_good=unauthorized==0
   for r in rolecounts:
    if rolecounts[r]!=int(p.role_counts[lod][r]):roles_good=false
   verdict(pref+" exact guarded original unprinted atlas material role membership; no unauthorized printed field",roles_good,{"counts":rolecounts,"unexpected":unauthorized,"expected":p.role_counts[lod]})
   verdict(pref+" authored LOD transition/cull",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near"else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-42.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
   var recess:Array=[];var adj:Array=[];var missing=0
   for q in p.recess_samples:
    var y=hits(v,ix,int(p.recess_axis),q[0],q[1])
    if y.is_empty():missing+=1
    else:recess.append(y[-1])
   for q in p.adjacent_samples:
    var y=hits(v,ix,int(p.recess_axis),q[0],q[1])
    if y.is_empty():missing+=1
    else:adj.append(y[-1])
   var depth=adj.min()-recess.max() if not adj.is_empty() and not recess.is_empty() else -1.
   verdict(pref+" actual physical blind recess openings behind adjacent raised front surfaces",missing==0 and depth>=float(p.recess_min_depth),{"actual_depth":depth,"back_hits":recess,"adjacent_front_hits":adj})
   var badcap=0
   for q in p.recess_samples:
    var vv=v.duplicate();var ii=ix.duplicate();var z=vv.size();var x=float(q[0]);var y=float(q[1]);var zz=adj.max()+.003 if not adj.is_empty() else .25
    if int(p.recess_axis)==1:
     vv.append(Vector3(x-.011,zz,y-.011));vv.append(Vector3(x+.033,zz,y-.011));vv.append(Vector3(x-.011,zz,y+.033))
    else:
     vv.append(Vector3(x-.011,y-.011,zz));vv.append(Vector3(x+.033,y-.011,zz));vv.append(Vector3(x-.011,y+.033,zz))
    ii.append(z);ii.append(z+1);ii.append(z+2)
    var h=hits(vv,ii,int(p.recess_axis),x,y)
    if h.is_empty() or adj.min()-h[-1]>=float(p.recess_min_depth):badcap+=1
   verdict(pref+" deliberate actual solid cap negative invalidates recess depth",badcap==0,badcap)
   var loc:Array=[];var seat_src_bad=0
   for q in p.native_seat:
    var h=hits(v,ix,1 if p.seat_mode=="floor" else 2,q[0],q[1])
    if h.is_empty():seat_src_bad+=1
    else:
     loc.append(h[0])
     if abs(h[0])>.00015:seat_src_bad+=1
   verdict(pref+" actual local base or wall pad source rear/min reaches grade zero",seat_src_bad==0 and loc.size()==p.native_seat.size(),loc)
   var rc=p.receiver
   var ws:Array=[];var missed=0
   if p.seat_mode=="wall":
    for q in p.native_seat:
     var h=hits(wd.v,wd.i,2,float(rc[0])+q[0],float(rc[1])+q[1])
     if h.is_empty():missed+=1
     else:ws.append(h[-1])
    var seat_z=ws.max() if not ws.is_empty() else -10.
    inst.position=Vector3(rc[0],rc[1],seat_z)
    var gap:Array=[];var wrong:Array=[];var bad=0
    for i in range(mini(ws.size(),loc.size())):
     var q=p.native_seat[i];var h=inst.to_global(Vector3(q[0],q[1],loc[i])).z-ws[i];gap.append(h)
     if h<-.00015 or h>.0012:bad+=1
     inst.position.z=seat_z+.005;wrong.append(inst.to_global(Vector3(q[0],q[1],loc[i])).z-ws[i]);inst.position.z=seat_z
    verdict(pref+" selected exact Ridgemere original native visual shell pier pads real wall surface fit",missed==0 and seat_src_bad==0 and bad==0 and gap.size()==p.native_seat.size() and abs(seat_z-.25)<.0015,{"actual_source_first_contact_world_z":seat_z,"source_shell_hits":ws,"actual_gap":gap})
    verdict(pref+" real scene +5mm away wall wrong-control rejected",wrong.size()==p.native_seat.size() and wrong.all(func(x):return x>.0012),wrong)
    var bb=mesh.get_aabb()
    verdict(pref+" whole native wall-mounted visual envelope does not extend behind local seat datum",bb.position.z>=-.0001,bb.position.z)
    var envelope_samples=0;var envelope_fail=0
    var env:Array=[]
    for i in range(7):
     for j in range(7):
      var xx=lerpf(bb.position.x+.019,bb.end.x-.019,float(i)/6.)
      var yy=lerpf(bb.position.y+.020,bb.end.y-.020,float(j)/6.)
      var native_rear=hits(v,ix,2,xx,yy)
      if native_rear.is_empty():continue
      var actual_wall=hits(wd.v,wd.i,2,float(rc[0])+xx,float(rc[1])+yy)
      if actual_wall.is_empty():
       envelope_fail+=1;continue
      envelope_samples+=1
      var actual_gap=inst.to_global(Vector3(xx,yy,native_rear[0])).z-actual_wall[-1]
      env.append(actual_gap)
      if actual_gap<-.0003:envelope_fail+=1
    verdict(pref+" direct selected original native visual wall shell source has no body penetration beyond contact tolerance",envelope_fail==0 and envelope_samples>=28,{"actual_body_source_samples":envelope_samples,"failed":envelope_fail,"minimum_actual_body_gap":env.min() if not env.is_empty()else null})
    receiver_records.append({"id":id,"lod":lod,"receiver":"original exact native Ridgemere near visual shell; selected solid-pier site only","declared_max_gap_m":.0012,"actual_origin":[rc[0],rc[1],seat_z],"source_actual_hits":ws,"actual_gaps":gap,"wrong_away_gaps":wrong,"actual_body_nonpenetration_samples":envelope_samples,"actual_body_min_gap":env.min() if not env.is_empty()else null})
   else:
    inst.position=Vector3(rc[0],0.,rc[2])
    var gap:Array=[];var wrong:Array=[];var grade_ok=0
    for i in range(p.native_seat.size()):
     var q=p.native_seat[i];var xx=float(rc[0])+q[0];var zz=float(rc[2])+q[1]
     var h=hits(gdata.v,gdata.i,1,xx,zz)
     if h.is_empty() or i>=loc.size():
      missed+=1;continue
     var actual=h[-1]+ground.position.y;ws.append(actual);gap.append(inst.to_global(Vector3(q[0],loc[i],q[1])).y-actual)
     inst.position.y=.005;wrong.append(inst.to_global(Vector3(q[0],loc[i],q[1])).y-actual);inst.position.y=0.
     var hit=ground.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(xx,.10,zz),Vector3(xx,-.03,zz),2))
     if not hit.is_empty() and abs(hit.position.y)<.00015:grade_ok+=1
    verdict(pref+" actual selected exact D-SIDEWALK-003 generated Near visual source and original grade ground seat",missed==0 and grade_ok==p.native_seat.size() and gap.size()==p.native_seat.size() and gap.all(func(x):return abs(x)<.0005),{"actual_visual_hit":ws,"gap":gap,"original_grade_hits":grade_ok})
    verdict(pref+" actual raised +5mm pedestal negative rejected grade",wrong.size()==p.native_seat.size() and wrong.all(func(x):return x>.0005),wrong)
    var bb=mesh.get_aabb()
    verdict(pref+" whole native ground visual envelope does not extend below local seat datum",bb.position.y>=-.0001,bb.position.y)
    var body_n=0;var body_fail=0;var bodygap:Array=[]
    for i in range(7):
     for j in range(7):
      var xx=lerpf(bb.position.x+.018,bb.end.x-.018,float(i)/6.)
      var zz=lerpf(bb.position.z+.018,bb.end.z-.018,float(j)/6.)
      var source=hits(v,ix,1,xx,zz)
      if source.is_empty():continue
      var point=inst.to_global(Vector3(xx,source[0],zz))
      var floor=hits(gdata.v,gdata.i,1,point.x,point.z)
      if floor.is_empty():
       body_fail+=1;continue
      body_n+=1
      var g=point.y-(floor[-1]+ground.position.y);bodygap.append(g)
      if g<-.0003:body_fail+=1
    verdict(pref+" whole selected original sidewalk Near visual source body footprint nonpenetration",body_fail==0 and body_n>=28,{"samples":body_n,"failed":body_fail,"min_body_gap":bodygap.min() if not bodygap.is_empty()else null})
    receiver_records.append({"id":id,"lod":lod,"receiver":"exact generated original D-SIDEWALK-003 Near concrete panel, chosen local station","declared_abs_gap_m":.0005,"actual_origin":[rc[0],0.,rc[2]],"source_visual_hits":ws,"actual_gaps":gap,"wrong_raised_gaps":wrong,"original_grade_hits":grade_ok,"actual_ground_body_samples":body_n,"min_actual_ground_body_gap":bodygap.min() if not bodygap.is_empty()else null})
   results.append({"id":id,"lod":lod,"actual_triangles":ix.size()/3,"native_vertices":v.size(),"actual_source_role_counts":rolecounts,"depth_m":depth,"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)]})
  # Player proxy is purely coarse, not slot hardware collision.
  inst.position=Vector3.ZERO
  await physics_frame
  await physics_frame
  var space=inst.get_world_3d().direct_space_state
  var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(cr[0],cr[1],.75),Vector3(cr[0],cr[1],-.6),1))
  verdict(id+" actual native Jolt coarse body hit only, not operational access",not hit.is_empty() and hit.collider==body,hit.get("position"))
  inst.queue_free();await process_frame
 var fails=checks.filter(func(x):return not x.pass)
 var out={"engine":Engine.get_version_info().string,"scope":"Actual detached native original decorative utility enclosure data/PBR role and blind source recesses, exact selected original source ground visual geometry and Ridgemere near shell pad fit. No target map receiving, visual, operational systems or AAA acceptance.","checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"results":results,"receiver_records":receiver_records}
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fails.size(),"failures":fails,"results":results}))
 quit(0 if fails.is_empty() else 1)
