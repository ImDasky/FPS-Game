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
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json")).specs
 var cloth=load("res://Map001/Props/C-CHAIR-003/MAT_IdraUpholstery.tres")
 var wood=load("res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres")
 var linen=load("res://Map001/Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres")
 var materials={"cloth":cloth,"wood":wood,"linen":linen}
 verdict("Actual exact shared authentic Rough Linen native material",linen is StandardMaterial3D and linen.normal_enabled and linen.ao_enabled and linen.metallic==0. and linen.albedo_texture!=null,linen.resource_path)
 for t in [linen.albedo_texture,linen.normal_texture,linen.roughness_texture,linen.ao_texture]:
  var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var img=t.get_image();var m=img.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8);img.convert(Image.FORMAT_RGB8);var d=src.get_data();var a=img.get_data().slice(0,d.size())
  verdict("Actual exact linen lossless 2048x2052 native level zero and 11 mipmaps "+t.resource_path,e==OK and a==d and m==11 and t.get_width()==2048 and t.get_height()==2052,[m,t.get_width(),t.get_height(),d.size(),a==d])
 verdict("Exact original Idra and Sella native ShaderMaterial bindings",cloth is ShaderMaterial and wood is ShaderMaterial and cloth.shader!=null and wood.shader!=null,[cloth.resource_path,wood.resource_path])
 for q in [["cloth","weave_color"],["cloth","weave_normal"],["cloth","weave_rough"],["wood","face_color"],["wood","face_normal"],["wood","face_rough"],["wood","end_color"]]:
  var t=materials[q[0]].get_shader_parameter(q[1]);var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var actual=t.get_image();var m=actual.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8);actual.convert(Image.FORMAT_RGB8)
  var d=src.get_data();var actual0=actual.get_data().slice(0,d.size())
  verdict("Actual original native imported texture level-zero bytes exact "+q[1],e==OK and d==actual0 and m>0,[t.resource_path,t.get_width(),t.get_height(),m,d.size(),d==actual0])
 var floor_scene=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn")
 verdict("Exact original Harecroft native floor",floor_scene is PackedScene,floor_scene.resource_path)
 var floors:Array=[];var floorv=PackedVector3Array();var floorix=PackedInt32Array()
 for z in [-2.,0.]:
  var floor:Node3D=floor_scene.instantiate();floor.position=Vector3(-1.,0.,z);root.add_child(floor);floors.append(floor)
  var st=floorix.size()
  for name in ["Near","JointFill"]:
   var near:MeshInstance3D=floor.get_node(name);var a=mesh_arrays(near.mesh);var loc=floorv.size()
   for v in a.v:floorv.append(floor.position+near.position+v)
   for i in a.i:floorix.append(loc+i)
  verdict("Exact original actual Harecroft Near+JointFill indexed source geometry "+str(z),(floorix.size()-st)/3==1516,(floorix.size()-st)/3)
  var grade:StaticBody3D=floor.get_node("FloorContact");grade.collision_layer=2
  var proxy:CollisionShape3D=grade.get_node("NominalWalkingSurface")
  verdict("Exact actual original nominal grade "+str(z),proxy.shape is BoxShape3D and proxy.shape.size.is_equal_approx(Vector3(2,.15,2)) and proxy.position.is_equal_approx(Vector3(1,-.075,1)),[str(proxy.shape.size),str(proxy.position)])
 await process_frame
 await physics_frame
 await physics_frame
 var policy={"native_foot_abs_m":.00015,"actual_visual_foot_max_gap_m":.0008,"actual_penetration_max_m":.0004,"whole_footprint_grid":11,"whole_min_sample_count":50,"negative_lift_m":.005,"broad_min_support_fraction":.67,"broad_min_quadrant_support_fraction":.62,"broad_actual_joint_bridge_max_m":.015,"broad_max_missing_fraction":.02,"linen_uv_absolute_relative_error":.00045}
 for id in cfg:
  var p=cfg[id];var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" original actual native packed furniture scene",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate();root.add_child(inst)
  var rc=p.feature.receiver;inst.position=Vector3(rc[0],0.,rc[1])
  var b:StaticBody3D=inst.get_node("StaticFurnitureProxy");var boxes_ok=b.collision_layer==1 and b.collision_mask==0 and b.get_child_count()==p.collision.size()
  for cr in p.collision:
   var c:CollisionShape3D=b.get_node(cr.name)
   boxes_ok=boxes_ok and c.shape is BoxShape3D and c.position.is_equal_approx(Vector3(cr.center[0],cr.center[1],cr.center[2])) and c.shape.size.is_equal_approx(Vector3(cr.size[0],cr.size[1],cr.size[2]))
  verdict(id+" indigenous exact bounded static coarse proxies; no articulated mechanics",boxes_ok,b.get_child_count())
  await physics_frame
  await physics_frame
  var space=inst.get_world_3d().direct_space_state
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/";var allv=PackedVector3Array();var alli=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var role=r.role;var mi:MeshInstance3D=inst.get_node(lod+"_"+role);var mesh=mi.mesh
    verdict(pref+role+" actual original shader material and native one surface",mi.material_override==materials[role] and mesh.get_surface_count()==1,[mi.material_override.resource_path,mesh.get_surface_count()])
    var ar=mesh.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for i in range(v.size()):ix[i]=i
    var dg=0;var du=0;var bad=0;var nt=0;var mixed=0;var linen_err=0.;var counts={"wood":0,"endcut":0,"upholstery":0,"corded":0,"felt":0}
    for i in range(v.size()):
     if not v[i].is_finite() or not uv[i].is_finite():bad+=1
     if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:nt+=1
    for t in tang:
     if not is_finite(t):bad+=1
    for i in range(0,ix.size(),3):
     var a=ix[i];var j=ix[i+1];var c=ix[i+2]
     if (v[j]-v[a]).cross(v[c]-v[a]).length()<1e-12:dg+=1
     if abs((uv[j]-uv[a]).cross(uv[c]-uv[a]))<1e-12:du+=1
     if role=="linen":
      # Metric source chart calibration: constant atlas origin cancels in face delta.
      var best=999.
      for k in range(3):
       var other=([2,1] if k==0 else [0,2] if k==1 else [0,1]);var err=0.
       for m in [j,c]:
        var projected=Vector2((v[m][other[0]]-v[a][other[0]])/.270708139,-(v[m][other[1]]-v[a][other[1]])/.271299988)
        err=maxf(err,projected.distance_to(uv[m]-uv[a]))
       best=minf(best,err)
      linen_err=maxf(linen_err,best)
      if best>policy.linen_uv_absolute_relative_error:mixed+=1
     else:
      var roles:Array=[]
      for k in [a,j,c]:
       var y=absf(uv[k].y)
       if role=="wood":roles.append("endcut" if y>90. else "wood")
       else:roles.append("felt" if y>74. else "corded" if y>25. else "upholstery")
      if roles[0]!=roles[1] or roles[1]!=roles[2]:mixed+=1
      else:counts[roles[0]]+=1
    var expected={"wood":0,"endcut":0,"upholstery":0,"corded":0,"felt":0}
    for comp in r.components:
     if role=="wood":expected.endcut+=int(comp.source_cut_end_triangles);expected.wood+=int(comp.triangles)-int(comp.source_cut_end_triangles)
     elif role=="cloth":expected[comp.grade]+=int(comp.triangles)
    verdict(pref+role+" exact source triangles",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+role+" actual finite full UV normal tangent arrays",bad==0 and nt==0 and uv.size()==v.size() and nor.size()==v.size() and tang.size()==v.size()*4,[bad,nt,v.size()])
    verdict(pref+role+" actual native triangle geometry + UV nondegenerate",dg==0 and du==0,{"geom":dg,"uv":du})
    var good=mixed==0
    for k in counts:
     if counts[k]!=expected[k]:good=false
    verdict(pref+role+" exact original metric linen chart or original per-face material branch",good,{"expected":expected,"actual":counts,"mixed":mixed,"linen_max_relative_chart_error":linen_err})
    verdict(pref+role+" exact native authored LOD transition",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-38.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    var st=allv.size();allv.append_array(v)
    for k in ix:alli.append(st+k)
    results.append({"id":id,"lod":lod,"role":role,"actual_triangles":ix.size()/3,"actual_vertices":v.size(),"role_counts":counts,"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)]})
   var foot_bad=0;var gap_bad=0;var wrong_bad=0;var missing=0;var grade_bad=0;var foot_obs:Array=[];var broad_support=0;var broad_q=[0,0,0,0];var broad_good=[0,0,0,0]
   for q in p.seats:
    var hh=hits(allv,alli,1,q[0],q[1]);var world=inst.to_global(Vector3(q[0],0.,q[1]));var ff=hits(floorv,floorix,1,world.x,world.z)
    var gp=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(world.x,.05,world.z),Vector3(world.x,-.04,world.z),2))
    if gp.is_empty() or absf(gp.position.y)>policy.native_foot_abs_m:grade_bad+=1
    if hh.is_empty() or ff.is_empty():missing+=1;continue
    if absf(hh[0])>policy.native_foot_abs_m:foot_bad+=1
    var actual=inst.to_global(Vector3(q[0],hh[0],q[1])).y-ff[-1]
    if p.feature.mode=="broad":
     var k=int(q[0]>=0.)*2+int(q[1]>=0.);broad_q[k]+=1
     if actual< -policy.actual_penetration_max_m or actual>policy.broad_actual_joint_bridge_max_m:gap_bad+=1
     if actual>= -policy.actual_penetration_max_m and actual<=policy.actual_visual_foot_max_gap_m:broad_good[k]+=1;broad_support+=1
    elif actual< -policy.actual_penetration_max_m or actual>policy.actual_visual_foot_max_gap_m:gap_bad+=1
    inst.position.y=policy.negative_lift_m
    var wrong=inst.to_global(Vector3(q[0],hh[0],q[1])).y-ff[-1]
    if wrong<=policy.actual_visual_foot_max_gap_m:wrong_bad+=1
    inst.position.y=0.
    foot_obs.append({"sample":q,"actual_local_bottom":hh[0],"floor_top":ff[-1],"gap_m":actual,"raised_gap_m":wrong})
   verdict(pref+" exact native felt sole contacts and original grade",foot_bad==0 and missing==0 and grade_bad==0,[foot_bad,missing,grade_bad,p.seats.size()])
   var broad_ok=true
   if p.feature.mode=="broad":
    broad_ok=float(broad_support)/p.seats.size()>=policy.broad_min_support_fraction
    for k in range(4):
     if float(broad_good[k])/maxi(1,broad_q[k])<policy.broad_min_quadrant_support_fraction:broad_ok=false
   verdict(pref+" actual Harecroft native source selected feet or broad textile support",gap_bad==0 and missing==0 and broad_ok,{"failed":gap_bad,"missing":missing,"min_gap":foot_obs.map(func(w):return w.gap_m).min(),"max_gap":foot_obs.map(func(w):return w.gap_m).max(),"broad_support":broad_support,"broad_total":p.seats.size(),"broad_quadrant":broad_good,"broad_quadrant_total":broad_q})
   verdict(pref+" deliberate actual scene +5mm raised negative rejected",wrong_bad==0 and missing==0,wrong_bad)
   var bb=AABB(allv[0],Vector3.ZERO)
   for v in allv:bb=bb.expand(v)
   verdict(pref+" whole actual body no part below base datum",bb.position.y>=-.00015,str(bb.position))
   var gross=0;var envmiss=0;var envbad=0;var envmin=999.;var envmax=-999.
   for i in range(11):
    for j in range(11):
     var x=lerpf(bb.position.x+.014,bb.end.x-.014,float(i)/10.);var z=lerpf(bb.position.z+.014,bb.end.z-.014,float(j)/10.)
     var h=hits(allv,alli,1,x,z)
     if h.is_empty():continue
     var world=inst.to_global(Vector3(x,h[0],z));var ff=hits(floorv,floorix,1,world.x,world.z)
     if ff.is_empty():envmiss+=1;continue
     gross+=1;var gap=world.y-ff[-1];envmin=minf(envmin,gap);envmax=maxf(envmax,gap)
     if gap< -policy.actual_penetration_max_m:envbad+=1
   verdict(pref+" full selected native body footprint nonpenetration",envbad==0 and envmiss==0 and gross>=policy.whole_min_sample_count,[gross,envbad,envmiss,envmin,envmax])
   var ff=p.feature
   var sh=hits(allv,alli,1,ff.top[0],ff.top[1])
   verdict(pref+" actual raised mattress/fold top height",not sh.is_empty() and sh[-1]>=ff.top[2] and sh[-1]<=ff.top[3],sh)
   if ff.mode=="feet":
    var toe=ff.open_horizontal;var under=hits(allv,alli,2,toe[0],toe[1])
    verdict(pref+" actual open lower space under static bed geometry",under.is_empty(),under)
   if ff.has("tier_test"):
    var q=ff.tier_test;var y=hits(allv,alli,1,q[0],q[1]);var lo=y.filter(func(x):return x>=q[2] and x<=q[3]);var hi=y.filter(func(x):return x>=q[4] and x<=q[5]);var mid=y.filter(func(x):return x>.46 and x<1.25)
    verdict(pref+" physical isolated mattress tiers, actual empty middle compartment",not lo.is_empty() and not hi.is_empty() and mid.is_empty(),{"lower":lo,"upper":hi,"middle":mid})
   if ff.has("front_top"):
    var q=ff.front_top;var y=hits(allv,alli,1,q[0],q[1])
    verdict(pref+" separate low single-leaf and high folded leaf geometry",not y.is_empty() and y[-1]>=q[2] and y[-1]<=q[3] and sh[-1]-y[-1]>.14,y)
   receiver_records.append({"id":id,"lod":lod,"receiver":"Original exact Harecroft Near+JointFill and actual grade two tiles, selected detached placement only","selected_position":rc,"samples":foot_obs,"whole_body_samples":gross,"whole_body_min_gap_m":envmin,"whole_body_max_gap_m":envmax,"broad_support":broad_support,"broad_q":broad_q,"broad_good":broad_good})
  var ff=p.feature
  if ff.mode=="feet":
   var toe=ff.open_horizontal;var from=inst.to_global(Vector3(toe[0],toe[1],1.15));var to=inst.to_global(Vector3(toe[0],toe[1],-1.15))
   var th=space.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,1))
   verdict(id+" real static coarse Jolt proxy leaves open lower space",th.is_empty(),th.get("position"))
  var top=inst.to_global(Vector3(ff.top[0],2.2,ff.top[1]));var bot=inst.to_global(Vector3(ff.top[0],.03,ff.top[1]));var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(top,bot,1))
  verdict(id+" actual native Jolt static mattress coarse collision",not hit.is_empty() and hit.collider==b,hit.get("position"))
  inst.queue_free();await process_frame;await physics_frame
 var fails=checks.filter(func(x):return not x.pass)
 var out={"engine":Engine.get_version_info().string,"scope":"Actual original native static decorative bedroom/futon geometry, imported original PBR shader texture refs/role branches, actual exact Harecroft receiver and whole sampled envelopes, original static coarse collision. No optical, real furniture engineering, target map or AAA approval.","predeclared_receiver_policy":policy,"checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"results":results,"receiver_records":receiver_records}
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fails.size(),"failures":fails,"results":results}))
 quit(0 if fails.is_empty() else 1)
