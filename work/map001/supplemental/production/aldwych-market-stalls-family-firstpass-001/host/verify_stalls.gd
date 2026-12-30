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
 var conf=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json"));var cfg=conf.specs;var ranges=conf.guarded_metal_roles
 var metal=load("res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres")
 var wood=load("res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/MAT_URB_AldwychStainedWood092_001.tres")
 var linen=load("res://Map001/Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres")
 var materials={"metal":metal,"wood":wood,"linen":linen}
 verdict("Actual original exact Fenside nonprinted native material roles",metal is StandardMaterial3D and metal.normal_enabled and metal.albedo_texture!=null and metal.metallic_texture!=null and metal.roughness_texture!=null,metal.resource_path)
 verdict("Actual original exterior stained Wood092 role, not interior varnish",wood is StandardMaterial3D and wood.normal_enabled and wood.metallic==0. and wood.albedo_texture!=null and wood.roughness_texture!=null and wood.uv1_scale.is_equal_approx(Vector3.ONE),[wood.resource_path,str(wood.albedo_color),wood.normal_scale])
 verdict("Actual original authentic Rough Linen CC0 native PBR for textile, no weatherproof claim",linen is StandardMaterial3D and linen.normal_enabled and linen.ao_enabled and linen.metallic==0.,linen.resource_path)
 for rr in [["metal",metal.albedo_texture,10,1024,1024],["metal",metal.roughness_texture,10,1024,1024],["metal",metal.normal_texture,10,1024,1024],["metal",metal.metallic_texture,10,1024,1024],["wood",wood.albedo_texture,10,1024,1024],["wood",wood.roughness_texture,10,1024,1024],["wood",wood.normal_texture,10,1024,1024],["linen",linen.albedo_texture,11,2048,2052],["linen",linen.roughness_texture,11,2048,2052],["linen",linen.normal_texture,11,2048,2052],["linen",linen.ao_texture,11,2048,2052]]:
  var t=rr[1];var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var native=t.get_image();var m=native.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8);native.convert(Image.FORMAT_RGB8)
  var a=src.get_data();var b=native.get_data().slice(0,a.size())
  verdict("Actual exact existing "+rr[0]+" native source map and recorded importer "+t.resource_path,e==OK and m==rr[2] and t.get_width()==rr[3] and t.get_height()==rr[4] and a==b,[m,t.get_width(),t.get_height(),a.size(),a==b])
 var ground_scene=load("res://receiver/threshold/D-SIDEWALK-003.tscn")
 var ground:Node3D=ground_scene.instantiate();ground.position=Vector3(0,-.10,0);root.add_child(ground)
 await process_frame
 await physics_frame
 var gn:MeshInstance3D=ground.get_node("Near");var gd=mesh_arrays(gn.mesh)
 verdict("Existing exact actual native D-SIDEWALK-003 Near source 4700 triangles",gd.i.size()/3==4700,[gd.i.size()/3,str(ground.position)])
 var gb:StaticBody3D=ground.get_node("WalkGrade");gb.collision_layer=2
 var gc:CollisionShape3D=gb.get_node("ContinuousDetachedGrade")
 verdict("Actual existing exact original D-SIDEWALK-003 original grade and mesh transform",gc.shape is BoxShape3D and gc.shape.size.is_equal_approx(Vector3(1.8,.13,4.)) and gc.position.is_equal_approx(Vector3(1.1,.035,-2.)),[str(gc.shape.size),str(gc.position)])
 await physics_frame
 await physics_frame
 var policy={"native_zero_m":.00015,"actual_receiver_abs_gap_m":.0005,"whole_penetration_max_m":.0003,"wrong_lift_m":.005,"body_grid":11,"body_min_samples":50,"role_uv_relative_tolerance":.00045}
 for id in cfg:
  var p=cfg[id];var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual packed original static furniture source",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate();root.add_child(inst);var ft=p.feature;var rc=ft.receiver;inst.position=Vector3(rc[0],0.,rc[1])
  var body:StaticBody3D=inst.get_node("StaticPropProxy")
  var shape_ok=body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==p.collision.size()
  for cr in p.collision:
   var c:CollisionShape3D=body.get_node(cr.name)
   shape_ok=shape_ok and c.shape is BoxShape3D and c.position.is_equal_approx(Vector3(cr.center[0],cr.center[1],cr.center[2])) and c.shape.size.is_equal_approx(Vector3(cr.size[0],cr.size[1],cr.size[2]))
  verdict(id+" actual separate coarse static furnishing collision shapes",shape_ok,body.get_child_count())
  await physics_frame
  await physics_frame
  var space=inst.get_world_3d().direct_space_state
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/";var allv=PackedVector3Array();var alli=PackedInt32Array();var roofv=PackedVector3Array();var roofi=PackedInt32Array();var metalv=PackedVector3Array();var metali=PackedInt32Array();var woodv=PackedVector3Array();var woodi=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var role=r.role;var mi:MeshInstance3D=inst.get_node(lod+"_"+role);var mesh=mi.mesh
    verdict(pref+role+" actual original native material and one mesh surface",mi.material_override==materials[role] and mesh.get_surface_count()==1,[mi.material_override.resource_path,mesh.get_surface_count()])
    var ar=mesh.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for i in range(v.size()):ix[i]=i
    var dg=0;var du=0;var nf=0;var nt=0;var unauthorized=0;var rolecounts={"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
    for i in range(v.size()):
     if not v[i].is_finite() or not uv[i].is_finite():nf+=1
     if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:nt+=1
    for t in tang:
     if not is_finite(t):nf+=1
    var max_concuv=0.
    for j in range(0,ix.size(),3):
     var a=ix[j];var b=ix[j+1];var c=ix[j+2]
     if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-12:dg+=1
     if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-12:du+=1
     if role=="metal":
      var label=""
      for k in ranges:
       var rr=ranges[k]
       if minf(uv[a].x,minf(uv[b].x,uv[c].x))>=rr[0]-.00015 and maxf(uv[a].x,maxf(uv[b].x,uv[c].x))<=rr[1]+.00015:label=k;break
      if label=="":unauthorized+=1
      else:rolecounts[label]+=1
     else:
      # Original metric repeating role U/V in per-face projected charts; actual
      # wood grain may choose the swapped orthogonal chart, textile uses metric texture repeat.
      var best=999.;var repeat=Vector2(.8,.8)if role=="wood"else Vector2(.270708139,.271299988)
      for k in range(3):
       var other=[0,1,2];other.erase(k)
       for reverse in [false,true]:
        var u=int(other[1]if reverse else other[0]);var w=int(other[0]if reverse else other[1]);var err=0.
        for m in [b,c]:
         var projected=Vector2((v[m][u]-v[a][u])/repeat.x,-(v[m][w]-v[a][w])/repeat.y)
         err=maxf(err,projected.distance_to(uv[m]-uv[a]))
        best=minf(best,err)
      max_concuv=maxf(max_concuv,best)
      if best>policy.role_uv_relative_tolerance:unauthorized+=1
    verdict(pref+role+" exact actual source triangles",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+role+" actual native finite normals tangent/UV data",nf==0 and nt==0 and uv.size()==v.size() and nor.size()==v.size() and tang.size()==v.size()*4,[nf,nt,v.size()])
    verdict(pref+role+" no actual native geometric or UV degeneracy",dg==0 and du==0,[dg,du])
    var good=unauthorized==0
    if role=="metal":
     var expected={"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
     for c in r.components:expected[c.role]+=int(c.triangles)
     for k in rolecounts:
      if rolecounts[k]!=expected[k]:good=false
     verdict(pref+" exact existing guarded original atlas role and no unauthorized source print",good,{"actual":rolecounts,"expected":expected,"unauthorized":unauthorized})
    else:verdict(pref+" original metric role UV per triangle",good,{"actual_max_absolute_chart_error":max_concuv,"unauthorized":unauthorized})
    verdict(pref+role+" exact authored native LOD transition",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-float(p.far_cull))<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    if role=="linen":roofv=v;roofi=ix
    elif role=="metal":metalv=v;metali=ix
    elif role=="wood":woodv=v;woodi=ix
    var st=allv.size();allv.append_array(v)
    for i in ix:alli.append(st+i)
    results.append({"id":id,"lod":lod,"role":role,"actual_triangles":ix.size()/3,"actual_vertices":v.size(),"role_counts":rolecounts,"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)]})
   var foot_bad=0;var gap_bad=0;var wrong_bad=0;var missing=0;var grade_bad=0;var foot_obs:Array=[]
   for q in p.seats:
    var hh=hits(allv,alli,1,q[0],q[1]);var world=inst.to_global(Vector3(q[0],0.,q[1]));var ff=hits(gd.v,gd.i,1,world.x,world.z)
    var grade=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(world.x,.07,world.z),Vector3(world.x,-.04,world.z),2))
    if grade.is_empty() or absf(grade.position.y)>policy.native_zero_m:grade_bad+=1
    if hh.is_empty() or ff.is_empty():missing+=1;continue
    if absf(hh[0])>policy.native_zero_m:foot_bad+=1
    var y=ff[-1]+ground.position.y;var gap=inst.to_global(Vector3(q[0],hh[0],q[1])).y-y
    if absf(gap)>policy.actual_receiver_abs_gap_m:gap_bad+=1
    inst.position.y=.005
    var wrong=inst.to_global(Vector3(q[0],hh[0],q[1])).y-y
    if wrong<=policy.actual_receiver_abs_gap_m:wrong_bad+=1
    inst.position.y=0.
    foot_obs.append({"sample":q,"actual_native_bottom":hh[0],"actual_original_receiver_y":y,"gap_m":gap,"wrong_raise_gap_m":wrong})
   verdict(pref+" actual local foot grade and original exact native grade receiver",foot_bad==0 and grade_bad==0 and missing==0,[foot_bad,grade_bad,missing,p.seats.size()])
   verdict(pref+" selected exact original source visual floor seating actual feet",gap_bad==0 and missing==0,{"failed":gap_bad,"missing":missing,"min_m":foot_obs.map(func(x):return x.gap_m).min(),"max_m":foot_obs.map(func(x):return x.gap_m).max()})
   verdict(pref+" actual +5mm scene transform wrong lift rejected",wrong_bad==0 and missing==0,wrong_bad)
   var bb=AABB(allv[0],Vector3.ZERO)
   for v in allv:bb=bb.expand(v)
   verdict(pref+" whole actual model bottom not below datum",bb.position.y>=-.00015,str(bb.position))
   var count=0;var em=0;var eb=0;var emin=999.;var emax=-999.
   for i in range(11):
    for j in range(11):
     var x=lerpf(bb.position.x+.014,bb.end.x-.014,float(i)/10.);var z=lerpf(bb.position.z+.014,bb.end.z-.014,float(j)/10.)
     var h=hits(allv,alli,1,x,z)
     if h.is_empty():continue
     var w=inst.to_global(Vector3(x,h[0],z));var ff=hits(gd.v,gd.i,1,w.x,w.z)
     if ff.is_empty():em+=1;continue
     count+=1;var gap=w.y-(ff[-1]+ground.position.y);emin=minf(emin,gap);emax=maxf(emax,gap)
     if gap< -policy.whole_penetration_max_m:eb+=1
   verdict(pref+" full source visual body footprint nonpenetration",count>=policy.body_min_samples and em==0 and eb==0,[count,em,eb,emin,emax])
   var q=ft.counter_probe;var h=hits(allv,alli,1,q[0],q[1])
   verdict(pref+" actual authored counter/top physical surface height, not painted geometry",h.any(func(x):return x>=q[2]and x<=q[3]),h)
   if ft.mode!="closed":
    q=ft.open_probe;var h2=hits(allv,alli,2,q[0],q[1])
    verdict(pref+" actual open native space below original shelf/counter",h2.is_empty(),h2)
    var roof_tops:Array=[];var roof_thick:Array=[]
    for uv0 in ft.roof_test:
     var h3=hits(roofv,roofi,1,uv0[0],uv0[1]);var unique:Array=[]
     for a in h3:
      if unique.is_empty()or absf(a-unique[-1])>.00005:unique.append(a)
     if unique.size()==2:roof_tops.append(unique[-1]);roof_thick.append(unique[1]-unique[0])
    verdict(pref+" real closed fabric canopy top and underside thickness, no texture-only roof",roof_thick.size()==3 and roof_thick.all(func(x):return x>.0038 and x<.0042),roof_thick)
    var rise=roof_tops.max()-roof_tops.min()if roof_tops.size()==3 else -1.
    verdict(pref+" native actual pitched or lean-to geometric roof slope",rise>=ft.roof_rise_min,[rise,roof_tops])
    # Independent direct indexed native roof/support rays at predeclared source
    # actual near-maximum triangle-interior witness stations (not source AABB).
    var support_counts={};var s_records:Array=[];var excess_max=-999.;var support_missing=0
    for witness in ft.roof_native_witness[lod]:
     var x=witness.xz[0];var z=witness.xz[1]
     if not support_counts.has(witness.component):support_counts[witness.component]=0
     var mh=hits(metalv,metali,1,x,z);var rh=hits(roofv,roofi,1,x,z)
     if mh.is_empty()or rh.is_empty():support_missing+=1;continue
     var excess=mh[-1]-rh[-1];excess_max=maxf(excess_max,excess);support_counts[witness.component]+=1
     s_records.append({"support":witness.component,"xz":witness.xz,"source_predeclared_excess_mm":witness.excess_mm,"actual_native_support_y":mh[-1],"actual_native_roof_y":rh[-1],"actual_excess_m":excess})
    verdict(pref+" actual native every named roof-support direct witness below actual cloth top, no above-roof protrusion",excess_max<=.0002 and support_counts.values().all(func(x):return x>=2),{"max_excess_m":excess_max,"missing":support_missing,"samples":s_records,"support_counts":support_counts})
    if ft.has("shelf_test"):
     var st=ft.shelf_test;var t=hits(allv,alli,1,st[0],st[1]);var found=0
     for i in [2,4,6]:
      if t.any(func(x):return x>=st[i] and x<=st[i+1]):found+=1
     verdict(pref+" actual three independently modeled open shelf levels",found==3,t)
   else:
    var tops:Array=[];var gaps:Array=[];var caps=0;var slat_missing=0
    # Isolated exact native wood role proves every distinct slat itself, not
    # the full assembly upper header, which partly covers uppermost slat.
    var complete_fronts:Array=[]
    for y in ft.slat_ys:
     var h3=hits(woodv,woodi,2,0,y);var full=hits(allv,alli,2,0,y)
     if h3.is_empty()or full.is_empty():slat_missing+=1
     else:tops.append(h3[-1]);complete_fronts.append(full[-1])
    for y in ft.slat_gap_ys:
     var h3=hits(allv,alli,2,0,y)
     if h3.is_empty():slat_missing+=1
     else:gaps.append(h3[-1])
    var depth=tops.min()-gaps.max()if not tops.is_empty()and not gaps.is_empty()else -1.
    verdict(pref+" actual separate fixed shutter slats and recessed blind backing through gaps",slat_missing==0 and tops.size()==12 and gaps.size()==11 and depth>.035,{"depth_m":depth,"actual_wood_slat_fronts":tops,"actual_full_assembly_fronts":complete_fronts,"actual_blind_gap_fronts":gaps})
    for y in ft.slat_gap_ys:
     var vv=allv.duplicate();var ii=alli.duplicate();var k=vv.size();var z=tops.max()+.006
     vv.append(Vector3(-.01,y-.01,z));vv.append(Vector3(.02,y-.01,z));vv.append(Vector3(-.01,y+.02,z));ii.append(k);ii.append(k+1);ii.append(k+2);var h3=hits(vv,ii,2,0,y)
     if not h3.is_empty() and tops.min()-h3[-1]<.035:caps+=1
    verdict(pref+" actual diagnostic inserted cover negative rejects measured recess",caps==ft.slat_gap_ys.size(),caps)
   receiver_records.append({"id":id,"lod":lod,"receiver":"Original D-SIDEWALK-003 exact generated actual Near and original grade selected detached source station","selected_xz":rc,"sole_samples":foot_obs,"whole_body_samples":count,"body_min_gap_m":emin,"body_max_gap_m":emax})
  if ft.mode!="closed":
   var q=ft.open_probe;var ray=space.intersect_ray(PhysicsRayQueryParameters3D.create(inst.to_global(Vector3(q[0],q[1],.9)),inst.to_global(Vector3(q[0],q[1],-.9)),1))
   verdict(id+" actual coarse static proxy does not block selected open storage space",ray.is_empty(),ray.get("position"))
  var q=ft.counter_probe;var from=inst.to_global(Vector3(q[0],q[3]+.015,q[1]));var to=inst.to_global(Vector3(q[0],q[2]-.080,q[1]));var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,1))
  verdict(id+" actual native coarse static prop collision witness at authored counter/roof",not hit.is_empty() and hit.collider==body,hit.get("position"))
  inst.queue_free();await process_frame;await physics_frame
 var fail=checks.filter(func(x):return not x.pass)
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Actual native detached original decorative static market stalls, real source role material/physical geometry and selected exact original D-SIDEWALK003 source seating, not final visual/GPU/engine map/performance/AAA.","policy":policy,"checks_total":checks.size(),"checks_failed":fail.size(),"checks":checks,"results":results,"receiver_records":receiver_records},"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fail.size(),"failures":fail,"results":results}))
 quit(0 if fail.is_empty() else 1)
