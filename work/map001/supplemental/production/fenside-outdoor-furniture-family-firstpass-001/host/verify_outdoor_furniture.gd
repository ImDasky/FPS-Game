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
 var conf=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json"));var cfg=conf.specs;var ranges=conf.guarded_atlas_regions
 var metal=load("res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres")
 var concrete=load("res://MAT_URB_Concrete_Cast_001.tres");var materials={"metal":metal,"concrete":concrete}
 verdict("Exact existing original Fenside authored native material roles",metal is StandardMaterial3D and metal.normal_enabled and metal.albedo_texture!=null and metal.metallic_texture!=null and metal.roughness_texture!=null,[metal.resource_path,metal.normal_scale])
 verdict("Exact original photogrammetry Concrete040 1.4m source physical material; no replacement",concrete is StandardMaterial3D and concrete.normal_enabled and concrete.ao_enabled and concrete.metallic==0. and concrete.uv1_scale.is_equal_approx(Vector3.ONE),concrete.resource_path)
 for rr in [["metal",metal.albedo_texture,10],["metal",metal.roughness_texture,10],["metal",metal.normal_texture,10],["metal",metal.metallic_texture,10],["concrete",concrete.albedo_texture,0],["concrete",concrete.roughness_texture,0],["concrete",concrete.normal_texture,0],["concrete",concrete.ao_texture,0]]:
  var t=rr[1];var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var native=t.get_image();var m=native.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8);native.convert(Image.FORMAT_RGB8)
  var a=src.get_data();var b=native.get_data().slice(0,a.size())
  verdict("Actual exact existing "+rr[0]+" native texture level zero and recorded mip policy "+t.resource_path,e==OK and m==rr[2] and a==b,[m,t.get_width(),t.get_height(),a.size(),a==b])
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
 var policy={"native_zero_m":.00015,"actual_receiver_abs_gap_m":.0005,"whole_penetration_max_m":.0003,"wrong_lift_m":.005,"body_grid":11,"body_min_samples":50,"concrete_uv_absolute_tolerance":.00035}
 for id in cfg:
  var p=cfg[id];var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual packed original static furniture source",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate();root.add_child(inst);inst.position=Vector3(p.receiver[0],0.,p.receiver[1])
  var body:StaticBody3D=inst.get_node("StaticFurnitureProxy")
  var shape_ok=body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==p.collision.size()
  for cr in p.collision:
   var c:CollisionShape3D=body.get_node(cr.name)
   shape_ok=shape_ok and c.shape is BoxShape3D and c.position.is_equal_approx(Vector3(cr.center[0],cr.center[1],cr.center[2])) and c.shape.size.is_equal_approx(Vector3(cr.size[0],cr.size[1],cr.size[2]))
  verdict(id+" actual separate coarse static furnishing collision shapes",shape_ok,body.get_child_count())
  await physics_frame
  await physics_frame
  var space=inst.get_world_3d().direct_space_state
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/";var allv=PackedVector3Array();var alli=PackedInt32Array()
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
      # Source every face has one real planar metric chart at original 1.4m scale.
      var best=999.
      for k in range(3):
       var other=[0,1,2];other.erase(k);var err=0.
       for m in [a,b,c]:
        var projected=Vector2(v[m][other[0]]/1.4+.13,1.-(v[m][other[1]]/1.4+.27))
        err=maxf(err,projected.distance_to(uv[m]))
       best=minf(best,err)
      max_concuv=maxf(max_concuv,best)
      if best>policy.concrete_uv_absolute_tolerance:unauthorized+=1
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
    else:verdict(pref+" original source 1.4m metric concrete UV per triangle",good,{"actual_max_absolute_chart_error":max_concuv,"unauthorized":unauthorized})
    verdict(pref+role+" exact authored native LOD transition",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-42.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    var st=allv.size();allv.append_array(v)
    for i in ix:alli.append(st+i)
    results.append({"id":id,"lod":lod,"role":role,"actual_triangles":ix.size()/3,"actual_vertices":v.size(),"role_counts":rolecounts,"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)]})
   var foot_bad=0;var gap_bad=0;var wrong_bad=0;var missing=0;var grade_bad=0;var foot_obs:Array=[]
   for q in p.feet:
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
   verdict(pref+" actual local foot grade and original exact native grade receiver",foot_bad==0 and grade_bad==0 and missing==0,[foot_bad,grade_bad,missing,p.feet.size()])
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
   var top_results:Array=[]
   for q in p.top_samples:
    var h=hits(allv,alli,1,q[0],q[1]);top_results.append(not h.is_empty() and h[-1]>=q[2] and h[-1]<=q[3])
   verdict(pref+" actual source distinct seat/tabletop physical heights",top_results.all(func(x):return x),top_results)
   var toe=hits(allv,alli,2,p.open_horizontal[0],p.open_horizontal[1])
   verdict(pref+" actual furniture geometry clear open lower space",toe.is_empty(),toe)
   if not p.seat_gap_rays.is_empty():
    var gaps=0;var caps=0;var real=0;var backs=0
    for q in p.seat_gap_rays:
     var h=hits(allv,alli,1,q[0],q[1])
     if h.is_empty():gaps+=1
     var v=allv.duplicate();var ix=alli.duplicate();var st=v.size();var x=q[0];var z=q[1]
     v.append(Vector3(x-.01,.449,z-.01));v.append(Vector3(x+.02,.449,z-.01));v.append(Vector3(x-.01,.449,z+.02));ix.append(st);ix.append(st+1);ix.append(st+2)
     if not hits(v,ix,1,x,z).is_empty():caps+=1
    for q in p.seat_solid_rays:
     var h=hits(allv,alli,1,q[0],q[1])
     if h.size()>=2 and absf(h[-1]-.46)<.001:real+=1
    for q in p.back_gap_rays:
     if hits(allv,alli,2,q[0],q[1]).is_empty():backs+=1
    verdict(pref+" actual separate slatted seat and back through-gaps, actual source material not painted holes",gaps==p.seat_gap_rays.size() and real==p.seat_solid_rays.size() and backs==p.back_gap_rays.size(),[gaps,real,backs])
    verdict(pref+" deliberate inserted actual diagnostic cap negative rejects original gap",caps==p.seat_gap_rays.size(),caps)
   receiver_records.append({"id":id,"lod":lod,"receiver":"Original D-SIDEWALK-003 exact generated Near source and original grade chosen detached source stations","selected_xz":p.receiver,"sole_samples":foot_obs,"body_samples":count,"body_min_gap_m":emin,"body_max_gap_m":emax})
  var q=p.open_horizontal;var ray=space.intersect_ray(PhysicsRayQueryParameters3D.create(inst.to_global(Vector3(q[0],q[1],.9)),inst.to_global(Vector3(q[0],q[1],-.9)),1))
  verdict(id+" actual static proxy preserves selected lower open toe",ray.is_empty(),ray.get("position"))
  q=p.top_samples[0];var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(inst.to_global(Vector3(q[0],1.1,q[1])),inst.to_global(Vector3(q[0],.04,q[1])),1))
  verdict(id+" actual Jolt static intended seat or tabletop proxy",not hit.is_empty() and hit.collider==body,hit.get("position"))
  inst.queue_free();await process_frame;await physics_frame
 var fail=checks.filter(func(x):return not x.pass)
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Actual native detached original outdoor decorative furniture, real source role material/physical geometry and selected exact original D-SIDEWALK003 source seating, not final visual/GPU/engine map/performance/AAA.","policy":policy,"checks_total":checks.size(),"checks_failed":fail.size(),"checks":checks,"results":results,"receiver_records":receiver_records},"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fail.size(),"failures":fail,"results":results}))
 quit(0 if fail.is_empty() else 1)
