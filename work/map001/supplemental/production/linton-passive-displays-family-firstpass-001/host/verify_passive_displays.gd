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
func unique_sorted(h:Array)->Array:
 var out:Array=[]
 for x in h:
  if out.is_empty() or absf(x-out[-1])>.00005:out.append(x)
 return out
func run()->void:
 var conf=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json"));var cfg=conf.specs;var ranges=conf.guarded_metal_roles
 var metal=load("res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres");var glass=load("res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres");var materials={"glass":glass,"metal":metal}
 verdict("Exact original Fenside authored coating and liner material",metal is StandardMaterial3D and metal.normal_enabled and metal.albedo_texture!=null and metal.roughness_texture!=null and metal.metallic_texture!=null,metal.resource_path)
 verdict("Exact prior original native transparent glass role source; not screen optical quality",glass is StandardMaterial3D and glass.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and absf(glass.albedo_color.a-.16)<1e-5 and absf(glass.roughness-.095)<1e-5 and glass.metallic==0.,[glass.resource_path,str(glass.albedo_color),glass.roughness])
 for t in [metal.albedo_texture,metal.roughness_texture,metal.normal_texture,metal.metallic_texture]:
  var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var actual=t.get_image();var m=actual.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8);actual.convert(Image.FORMAT_RGB8);var a=src.get_data();var q=actual.get_data().slice(0,a.size())
  verdict("Exact original Fenside native texture original 1024 and 10 mip levels "+t.resource_path,e==OK and t.get_width()==1024 and t.get_height()==1024 and m==10 and a==q,[m,a.size(),a==q])
 var table_scene=load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn");var table:Node3D=table_scene.instantiate();root.add_child(table)
 var tb:StaticBody3D=table.get_node("StaticCollision");tb.collision_layer=2;var tv=PackedVector3Array();var ti=PackedInt32Array()
 for nm in ["Near_laminate","Near_edge"]:
  var mi:MeshInstance3D=table.get_node(nm);var aa=mesh_arrays(mi.mesh);var st=tv.size();tv.append_array(aa.v)
  for k in aa.i:ti.append(st+k)
 var shape:CollisionShape3D=tb.get_node("Shape_laminate")
 verdict("Exact original full Linton source native prefab with actual top+edge receiver and original laminate collision",table_scene is PackedScene and ti.size()/3==2000 and shape.shape is ConcavePolygonShape3D and shape.shape.get_faces().size()/3==160,[table_scene.resource_path,ti.size()/3,shape.shape.get_faces().size()/3])
 await process_frame
 await physics_frame
 await physics_frame
 var policy={"local_pad_zero_m":.00015,"actual_table_gap_abs_m":.0005,"actual_whole_body_penetration_max_m":.0003,"wrong_raise_m":.005,"source_table_nominal_top_m":.7416,"min_front_backer_clearance_m":.00015,"max_front_backer_clearance_m":.009,"flat_bezel_min_clearance_m":.001,"curved_center_min_ahead_of_frame_m":.002}
 for id in cfg:
  var p=cfg[id];var ft=p.feature;var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual passive native blank display original scene",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate();root.add_child(inst)
  verdict(id+" only inert static mesh nodes, no operating screens/scripts/light/collision",inst.find_children("*","Light3D",true,false).is_empty() and inst.find_children("*","CollisionObject3D",true,false).is_empty() and inst.find_children("*","SubViewport",true,false).is_empty() and inst.get_script()==null,[inst.get_child_count(),inst.find_children("*","MeshInstance3D",true,false).size()])
  inst.position=Vector3(ft.receiver[0],policy.source_table_nominal_top_m,ft.receiver[1]);var sp=table.get_world_3d().direct_space_state
  await physics_frame
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/";var allv=PackedVector3Array();var alli=PackedInt32Array();var mv=PackedVector3Array();var mx=PackedInt32Array();var gv=PackedVector3Array();var gx=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var role=r.role;var mi:MeshInstance3D=inst.get_node(lod+"_"+role);var mesh=mi.mesh
    verdict(pref+role+" actual native one surface exact original material",mesh.get_surface_count()==1 and mi.material_override==materials[role],[mesh.get_surface_count(),mi.material_override.resource_path])
    var ar=mesh.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for i in range(v.size()):ix[i]=i
    var dg=0;var du=0;var nf=0;var nt=0;var un=0;var counts={"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
    for i in range(v.size()):
     if not v[i].is_finite() or not uv[i].is_finite():nf+=1
     if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:nt+=1
    for t in tang:
     if not is_finite(t):nf+=1
    for k in range(0,ix.size(),3):
     var a=ix[k];var b=ix[k+1];var c=ix[k+2]
     if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-12:dg+=1
     if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-12:du+=1
     if role=="metal":
      var label=""
      for q in ranges:
       var rr=ranges[q]
       if minf(uv[a].x,minf(uv[b].x,uv[c].x))>=rr[0]-.00015 and maxf(uv[a].x,maxf(uv[b].x,uv[c].x))<=rr[1]+.00015:label=q;break
      if label=="":un+=1
      else:counts[label]+=1
    verdict(pref+role+" exact source geometry triangles",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+role+" native actual finite complete normal UV tangent",nf==0 and nt==0 and uv.size()==v.size() and nor.size()==v.size() and tang.size()==v.size()*4,[nf,nt,v.size()])
    verdict(pref+role+" actual native triangle and UV nondegenerate",dg==0 and du==0,[dg,du])
    if role=="metal":
     var expect={"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
     for c in r.components:expect[c.role]+=int(c.triangles)
     var good=un==0
     for q in counts:
      if counts[q]!=expect[q]:good=false
     verdict(pref+" exact original nonprinted guarded physical backing/coating/material roles",good,{"actual":counts,"expected":expect,"unmapped":un})
    verdict(pref+role+" actual authored source LOD and cull",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near"else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-float(p.far_cull))<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    if role=="glass":gv=v;gx=ix
    else:mv=v;mx=ix
    var st=allv.size();allv.append_array(v)
    for i in ix:alli.append(st+i)
    results.append({"id":id,"lod":lod,"role":role,"actual_triangles":ix.size()/3,"actual_vertices":v.size(),"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)],"actual_role_counts":counts})
   var gaps:Array=[];var wrong:Array=[];var misses=0;var padbad=0;var gradebad=0
   for q in p.seats:
    var h=hits(allv,alli,1,q[0],q[1]);var w=hits(tv,ti,1,ft.receiver[0]+q[0],ft.receiver[1]+q[1])
    if h.is_empty() or w.is_empty():misses+=1;continue
    if absf(h[0])>policy.local_pad_zero_m:padbad+=1
    var xy=Vector2(ft.receiver[0]+q[0],ft.receiver[1]+q[1]);var hit=sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(xy.x,.81,xy.y),Vector3(xy.x,.70,xy.y),2))
    if hit.is_empty()or absf(hit.position.y-policy.source_table_nominal_top_m)>.00015:gradebad+=1
    var pt=Vector3(q[0],h[0],q[1]);gaps.append(inst.to_global(pt).y-w[-1]);inst.position.y=policy.source_table_nominal_top_m+.005;wrong.append(inst.to_global(pt).y-w[-1]);inst.position.y=policy.source_table_nominal_top_m
   verdict(pref+" actual original native tabletop visual and original physical collider source",misses==0 and padbad==0 and gradebad==0,[misses,padbad,gradebad])
   verdict(pref+" actual precise original source tabletop foot physical seating",gaps.size()==p.seats.size() and gaps.all(func(x):return absf(x)<policy.actual_table_gap_abs_m),gaps)
   verdict(pref+" deliberately raised actual object +5mm rejects source contact",wrong.size()==p.seats.size()and wrong.all(func(x):return x>policy.actual_table_gap_abs_m),wrong)
   var bb=AABB(allv[0],Vector3.ZERO)
   for v in allv:bb=bb.expand(v)
   verdict(pref+" whole actual display object local base datum",bb.position.y>=-.00015,str(bb.position))
   var count=0;var envmiss=0;var envbad=0;var envmin=999.;var envmax=-999.
   for i in range(11):
    for j in range(11):
     var x=lerpf(bb.position.x+.009,bb.end.x-.009,float(i)/10.);var z=lerpf(bb.position.z+.009,bb.end.z-.009,float(j)/10.)
     var h=hits(allv,alli,1,x,z)
     if h.is_empty():continue
     var w=hits(tv,ti,1,ft.receiver[0]+x,ft.receiver[1]+z)
     if w.is_empty():envmiss+=1;continue
     count+=1;var gap=inst.to_global(Vector3(x,h[0],z)).y-w[-1];envmin=minf(envmin,gap);envmax=maxf(envmax,gap)
     if gap< -policy.actual_whole_body_penetration_max_m:envbad+=1
   verdict(pref+" exact selected original complete tabletop visual envelope nonpenetration",count>=40 and envmiss==0 and envbad==0,[count,envmiss,envbad,envmin,envmax])
   # Real separated transparent cover with validated actual physical thickness
   # and nonintersecting original opaque backing at screen center/edge.
   var fronts:Array=[];var rears:Array=[];var th:Array=[];var spaces:Array=[];var missing=0
   for q in ft.screen_samples:
    var h=unique_sorted(hits(gv,gx,2,q[0],q[1]));var m=hits(mv,mx,2,q[0],q[1])
    if h.size()!=2 or m.is_empty():missing+=1;continue
    rears.append(h[0]);fronts.append(h[1]);th.append(h[1]-h[0]);spaces.append(h[0]-m[-1])
   verdict(pref+" actual separate glass solid thickness across exact native front samples",missing==0 and th.size()==3 and th.all(func(x):return x>=ft.glass_depth_min and x<=ft.glass_depth_max),{"actual_fronts":fronts,"actual_rears":rears,"actual_thickness_m":th})
   verdict(pref+" true separated blank glass back surface and opaque substrate, not intersecting painted pane",spaces.size()==3 and spaces.all(func(x):return x>=policy.min_front_backer_clearance_m and x<=policy.max_front_backer_clearance_m),spaces)
   var bf:Array=[];var border_cover=0
   for q in ft.bezel_samples:
    var m=hits(mv,mx,2,q[0],q[1]);var h=hits(gv,gx,2,q[0],q[1])
    if not m.is_empty():bf.append(m[-1])
    if h.is_empty():border_cover+=1
   verdict(pref+" actual separate solid bezel surrounds cover and leaves original dark screen inset",bf.size()==3 and border_cover==3,bf)
   if ft.mode=="flat":
    var flat=fronts.max()-fronts.min()if fronts.size()==3 else 999.;var recess=bf.min()-fronts.max()if bf.size()==3 and fronts.size()==3 else -1.
    verdict(pref+" actual nonconvex original flat cover and real measurable recessed bezel",flat<=ft.flatness_max and recess>policy.flat_bezel_min_clearance_m,[flat,recess])
   else:
    var convex=fronts[1]-maxf(fronts[0],fronts[2])if fronts.size()==3 else -1.;var front=fronts[1]-bf.max()if fronts.size()==3 and bf.size()==3 else -1.
    verdict(pref+" genuine physical curved glass center protrusion, not shader or painted curve",convex>=ft.min_bulge_m and front>=policy.curved_center_min_ahead_of_frame_m,[convex,front])
   # Deliberate numeric wrong flat-control of center vs side front for legacy; real
   # source meshes untouched. Negative cap inserted in gap for actual source glass.
   var negative=0
   for k in range(fronts.size()):
    var q=ft.screen_samples[k];var vv=mv.duplicate();var ii=mx.duplicate();var st=vv.size();var z=rears[k]+.001;var x=q[0];var y=q[1]
    vv.append(Vector3(x-.01,y-.01,z));vv.append(Vector3(x+.02,y-.01,z));vv.append(Vector3(x-.01,y+.02,z));ii.append(st);ii.append(st+1);ii.append(st+2)
    var hh=hits(vv,ii,2,x,y)
    if not hh.is_empty() and rears[k]-hh[-1]<policy.min_front_backer_clearance_m:negative+=1
   verdict(pref+" deliberate actual opaque diagnostic patch causes native cover interference and rejects gap",negative==3,negative)
   receiver_records.append({"id":id,"lod":lod,"selected_receiver":"Exact original full Linton R1/r1.1 native source, detached actual table position only","position":str(inst.position),"actual_contact_samples":p.seats,"contact_gaps_m":gaps,"wrong_raise_gaps_m":wrong,"whole_body_samples":count,"whole_min_gap_m":envmin,"whole_max_gap_m":envmax,"actual_cover_fronts_m":fronts,"actual_cover_back_m":rears,"actual_cover_thickness_m":th,"actual_backing_clearance_m":spaces,"actual_bezel_fronts_m":bf})
  inst.queue_free();await process_frame
 var fail=checks.filter(func(x):return not x.pass)
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Actual original inert blank passive tabletop display props, exact original full native Linton top source and physical separate glass/body geometry. No working screen, optical quality/reflectivity/illumination, GPU, target map, or final approval.","checks_total":checks.size(),"checks_failed":fail.size(),"policy":policy,"checks":checks,"results":results,"receiver_records":receiver_records},"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fail.size(),"failures":fail,"results":results}))
 quit(0 if fail.is_empty()else 1)
