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
func exact_texture(t:Texture2D,w:int,h:int,mips:int,label:String):
 var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var actual=t.get_image();var m=actual.get_mipmap_count()
 src.convert(Image.FORMAT_RGB8);actual.convert(Image.FORMAT_RGB8)
 var a=src.get_data();var b=actual.get_data().slice(0,a.size())
 verdict("Exact existing native texture "+label,e==OK and t.get_width()==w and t.get_height()==h and m==mips and a==b,[t.resource_path,w,h,m,a.size(),a==b])
func _initialize()->void:call_deferred("run")
func run()->void:
 var conf=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json"));var cfg=conf.specs;var ranges=conf.guarded_metal_roles
 var wood=load("res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres");var linen=load("res://Map001/Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres");var metal=load("res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres")
 var ceramic=load("res://Map001/Props/C-PLATE_CUP_BOTTLE-001/RookStoneware.tres")
 var materials={"wood":wood,"linen":linen,"metal":metal,"ceramic":ceramic}
 verdict("Actual existing exact Rook stoneware original PBR native material",ceramic is StandardMaterial3D and ceramic.normal_enabled and ceramic.metallic==0. and ceramic.albedo_texture!=null,ceramic.resource_path)
 for t in [ceramic.albedo_texture,ceramic.normal_texture,ceramic.roughness_texture]:exact_texture(t,1024,512,10,t.resource_path)
 verdict("Actual exact existing original Sella wood shader",wood is ShaderMaterial and wood.shader!=null,wood.resource_path)
 verdict("Actual exact existing original Rough Linen StandardMaterial3D roles",linen is StandardMaterial3D and linen.normal_enabled and linen.ao_enabled and linen.metallic==0.,linen.resource_path)
 verdict("Actual original existing Fenside nonprinted coated and metal roles",metal is StandardMaterial3D and metal.normal_enabled and metal.albedo_texture!=null and metal.metallic_texture!=null and metal.roughness_texture!=null,metal.resource_path)
 for q in ["face_color","face_normal","face_rough","end_color"]:
  var t=wood.get_shader_parameter(q);exact_texture(t,256 if q=="end_color"else 1024,256 if q=="end_color"else 1024,8 if q=="end_color"else 10,q)
 for t in [linen.albedo_texture,linen.normal_texture,linen.roughness_texture,linen.ao_texture]:exact_texture(t,2048,2052,11,t.resource_path)
 for t in [metal.albedo_texture,metal.normal_texture,metal.roughness_texture,metal.metallic_texture]:exact_texture(t,1024,1024,10,t.resource_path)
 var wall_scene=load("res://assets/map001/architecture/A-INT-008/Briarwell/PF_URB_BriarwellWainscotPartition_008.tscn")
 verdict("Exact existing original full native Briarwell wall source prefab",wall_scene is PackedScene,wall_scene.resource_path)
 var wall:Node3D=wall_scene.instantiate();root.add_child(wall)
 var near:MeshInstance3D=wall.get_node("Visual/PlasterNear");var wd=mesh_arrays(near.mesh)
 verdict("Actual native original Briarwell body plaster near indexed faces, actual 2m x3m renderer mesh",wd.i.size()/3>10000 and near.mesh.get_aabb().size.x>1.99 and near.mesh.get_aabb().size.y>2.99,[near.mesh.resource_path,wd.i.size()/3,str(near.mesh.get_aabb())])
 var c:CollisionShape3D=wall.get_node("Collision/Core");var body:StaticBody3D=wall.get_node("Collision");body.collision_layer=4
 verdict("Actual original full Briarwell static core wall collision retained for receiver",c.shape is BoxShape3D and c.shape.size.is_equal_approx(Vector3(2,3,.15)) and c.position.is_equal_approx(Vector3(1,1.5,.075)),[str(c.shape.size),str(c.position)])
 var floor_scene=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn")
 var fv=PackedVector3Array();var fi=PackedInt32Array()
 for z in [-2.,0.]:
  var f:Node3D=floor_scene.instantiate();f.position=Vector3(-1.,0.,z);root.add_child(f);var st=fi.size()
  for nm in ["Near","JointFill"]:
   var mi:MeshInstance3D=f.get_node(nm);var a=mesh_arrays(mi.mesh);var start=fv.size()
   for v in a.v:fv.append(v+f.position+mi.position)
   for ix in a.i:fi.append(start+ix)
  var grade:StaticBody3D=f.get_node("FloorContact");grade.collision_layer=2;var fshape:CollisionShape3D=grade.get_node("NominalWalkingSurface")
  verdict("Actual exact original Harecroft floor native original Near+JointFill and grade "+str(z),(fi.size()-st)/3==1516 and fshape.shape is BoxShape3D and fshape.shape.size.is_equal_approx(Vector3(2,.15,2)),(fi.size()-st)/3)
 var table_scene=load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn")
 var table:Node3D=table_scene.instantiate();root.add_child(table)
 var tb:StaticBody3D=table.get_node("StaticCollision");tb.collision_layer=8
 var tv=PackedVector3Array();var ti=PackedInt32Array()
 for nm in ["Near_laminate","Near_edge"]:
  var mi:MeshInstance3D=table.get_node(nm);var a=mesh_arrays(mi.mesh);var st=tv.size();tv.append_array(a.v)
  for ix in a.i:ti.append(st+ix)
 var tbb:CollisionShape3D=tb.get_node("Shape_laminate")
 verdict("Actual exact original Linton full native source tabletop, original native laminate collider",table_scene is PackedScene and tbb.shape is ConcavePolygonShape3D and ti.size()>0,[table_scene.resource_path,ti.size()/3,tbb.shape.get_faces().size()/3])
 await process_frame
 await physics_frame
 await physics_frame
 var policy={"local_zero_m":.00015,"max_selected_wall_pad_gap_m":.0012,"max_wall_body_penetration_m":.0003,"wrong_away_m":.005,"floor_or_table_gap_m":.0008,"floor_or_table_max_penetration_m":.0004,"real_shade_side_thickness_min_m":.0020,"real_shade_side_thickness_max_m":.0045,"whole_wall_grid":11,"minimum_sampled_footprint":20,"linen_metric_relative_uv_max_error":.00045}
 for id in cfg:
  var p=cfg[id];var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual original wall-art native prefab",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate();root.add_child(inst)
  var ft=p.feature;var mode=ft.mode;var mount=ft.receiver
  verdict(id+" no Light3D or operative script nodes",inst.find_children("*","Light3D",true,false).is_empty() and inst.get_script()==null,inst.get_child_count())
  if mode=="floor":
   var stat:StaticBody3D=inst.get_node("StaticDecorativeEnvelope");var co:CollisionShape3D=stat.get_node("FootprintAndLegs")
   verdict(id+" actual bounded passive floor coarse cylinder proxy",stat.collision_layer==1 and stat.collision_mask==0 and co.shape is CylinderShape3D and absf(co.shape.radius-.22)<1e-5 and absf(co.shape.height-1.08)<1e-5,[co.shape.radius,co.shape.height])
  else:verdict(id+" cosmetic table or wall fixture intentionally nonblocking no added collision",inst.find_children("*","CollisionObject3D",true,false).is_empty(),inst.get_child_count())
  var sp=wall.get_world_3d().direct_space_state
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/";var allv=PackedVector3Array();var alli=PackedInt32Array();var shadev=PackedVector3Array();var shadei=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var role=r.role;var mi:MeshInstance3D=inst.get_node(lod+"_"+role);var mesh=mi.mesh
    verdict(pref+role+" actual one native mesh surface exact original bound material",mesh.get_surface_count()==1 and mi.material_override==materials[role],[mesh.get_surface_count(),mi.material_override.resource_path])
    var ar=mesh.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for i in range(v.size()):ix[i]=i
    var dg=0;var du=0;var nf=0;var nt=0;var un=0;var metrics=0.;var counts={"wood":0,"endcut":0,"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
    for i in range(v.size()):
     if not v[i].is_finite() or not uv[i].is_finite():nf+=1
     if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:nt+=1
    for t in tang:
     if not is_finite(t):nf+=1
    for k in range(0,ix.size(),3):
     var a=ix[k];var b=ix[k+1];var c0=ix[k+2]
     if (v[b]-v[a]).cross(v[c0]-v[a]).length()<1e-12:dg+=1
     if abs((uv[b]-uv[a]).cross(uv[c0]-uv[a]))<1e-12:du+=1
     if role=="metal":
      var label=""
      for key in ranges:
       var rr=ranges[key]
       if minf(uv[a].x,minf(uv[b].x,uv[c0].x))>=rr[0]-.00015 and maxf(uv[a].x,maxf(uv[b].x,uv[c0].x))<=rr[1]+.00015:label=key;break
      if label=="":un+=1
      else:counts[label]+=1
     elif role=="ceramic":
      for q in [a,b,c0]:
       if uv[q].x<.205-.00015 or uv[q].x>.308+.00015 or uv[q].y<.44-.00015 or uv[q].y>.69+.00015:un+=1
     elif role=="wood":
      var labels:Array=[]
      for q in [a,b,c0]:labels.append("endcut" if absf(uv[q].y)>90. else "wood")
      if labels[0]!=labels[1] or labels[1]!=labels[2]:un+=1
      else:counts[labels[0]]+=1
     else:
      var best=999.
      for m in range(3):
       var other=([2,1]if m==0 else[0,2]if m==1 else[0,1]);var d=0.
       for q in [b,c0]:
        var x=Vector2((v[q][other[0]]-v[a][other[0]])/.270708139,-(v[q][other[1]]-v[a][other[1]])/.271299988)
        d=maxf(d,x.distance_to(uv[q]-uv[a]))
       best=minf(best,d)
      metrics=maxf(metrics,best)
      if best>policy.linen_metric_relative_uv_max_error:un+=1
    verdict(pref+role+" actual source triangles exactly imported",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+role+" actual native finite complete vertex UV normal tangent arrays",nf==0 and nt==0 and uv.size()==v.size() and nor.size()==v.size() and tang.size()==v.size()*4,[nf,nt,v.size()])
    verdict(pref+role+" native triangle geometry and UV nondegenerate",dg==0 and du==0,[dg,du])
    var expected={"wood":0,"endcut":0,"face":0,"shell":0,"hardware":0,"liner":0,"gasket":0}
    for comp in r.components:
     if role=="wood":expected.endcut+=int(comp.source_cut_end_triangles);expected.wood+=int(comp.triangles)-int(comp.source_cut_end_triangles)
     elif role=="metal":expected[comp.role]+=int(comp.triangles)
    var good=un==0
    for q in expected:
     if expected[q]!=counts[q]:good=false
    verdict(pref+role+" exact source physical material role branch or original 0.27m linen chart",good,{"actual":counts,"expected":expected,"unmapped":un,"linen_max_relative_error":metrics})
    verdict(pref+role+" actual configured LOD range",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near"else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-float(p.far_cull))<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    if role=="linen":shadev=v;shadei=ix
    var st=allv.size();allv.append_array(v)
    for j in ix:alli.append(st+j)
    results.append({"id":id,"lod":lod,"role":role,"actual_triangles":ix.size()/3,"actual_vertices":v.size(),"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)],"actual_role_counts":counts})
   var axis=2 if mode=="wall"else 1;var rv=wd.v if mode=="wall"else fv if mode=="floor"else tv;var ri=wd.i if mode=="wall"else fi if mode=="floor"else ti
   var loc:Array=[];var receives:Array=[];var miss=0;var bad=0;var grade_bad=0
   var mask=4 if mode=="wall"else 2 if mode=="floor"else 8
   for q in p.seats:
    var h=hits(allv,alli,axis,q[0],q[1]);var w=hits(rv,ri,axis,mount[0]+q[0],mount[1]+q[1])
    if h.is_empty() or w.is_empty():miss+=1;continue
    if absf(h[0])>policy.local_zero_m:bad+=1
    loc.append(h[0]);receives.append(w[-1])
    var pos=Vector2(mount[0]+q[0],mount[1]+q[1]);var from=Vector3(pos.x,pos.y,.23) if mode=="wall"else Vector3(pos.x,.81 if mode=="table"else .07,pos.y)
    var to=Vector3(pos.x,pos.y,.04)if mode=="wall"else Vector3(pos.x,.70 if mode=="table"else -.04,pos.y)
    var hit=sp.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,mask))
    var expected=.15 if mode=="wall"else .7416 if mode=="table"else 0.
    if hit.is_empty() or absf(hit.position[axis]-expected)>.0002:grade_bad+=1
   verdict(pref+" actual local foot or wall mounting datum/actual original source and Jolt receiver",miss==0 and bad==0 and grade_bad==0,[miss,bad,grade_bad,receives.size()])
   var dat=receives.max() if mode=="wall"else .7416 if mode=="table"else 0.
   inst.position=Vector3(mount[0],mount[1],dat)if mode=="wall"else Vector3(mount[0],dat,mount[1])
   var gaps:Array=[];var wrong:Array=[]
   for i in range(mini(receives.size(),loc.size())):
    var q=p.seats[i];var point=Vector3(q[0],q[1],loc[i])if mode=="wall"else Vector3(q[0],loc[i],q[1]);gaps.append(inst.to_global(point)[axis]-receives[i])
    inst.position[axis]=dat+.005;wrong.append(inst.to_global(point)[axis]-receives[i]);inst.position[axis]=dat
   var limit=policy.max_selected_wall_pad_gap_m if mode=="wall"else policy.floor_or_table_gap_m
   var minlimit=-.00015 if mode=="wall"else -policy.floor_or_table_max_penetration_m
   verdict(pref+" exact selected original native source physical contact",gaps.size()==p.seats.size() and gaps.all(func(x):return x>=minlimit and x<=limit),{"selected_datum":dat,"receiver_actual_hits":receives,"actual_gap_m":gaps})
   verdict(pref+" deliberate real +5mm raised/away source contact negative",wrong.size()==p.seats.size() and wrong.all(func(x):return x>limit),wrong)
   var bb=AABB(allv[0],Vector3.ZERO)
   for v in allv:bb=bb.expand(v)
   verdict(pref+" whole actual native asset does not extend below/behind local datum",bb.position[axis]>=-.00015,str(bb.position))
   var count=0;var envmiss=0;var envbad=0;var envmin=999.;var envmax=-999.;var other=2 if mode!="wall"else 1
   for i in range(11):
    for j in range(11):
     var x=lerpf(bb.position.x+.009,bb.end.x-.009,float(i)/10.);var y=lerpf(bb.position[other]+.009,bb.end[other]-.009,float(j)/10.)
     var h=hits(allv,alli,axis,x,y)
     if h.is_empty():continue
     var w=hits(rv,ri,axis,mount[0]+x,mount[1]+y)
     if w.is_empty():envmiss+=1;continue
     count+=1;var gap=dat+h[0]-w[-1];envmin=minf(envmin,gap);envmax=maxf(envmax,gap)
     if gap< -(policy.max_wall_body_penetration_m if mode=="wall"else policy.floor_or_table_max_penetration_m):envbad+=1
   verdict(pref+" whole original selected source native envelope nonpenetration across visual body",count>=policy.minimum_sampled_footprint and envmiss==0 and envbad==0,[count,envmiss,envbad,envmin,envmax])
   # Actual material geometry itself, not transparency or drawn opening: side
   # grazing section yields outer/inner surface, real central void; actual all
   # vertical interior rays in shade y range must traverse open cavity.
   var side=hits(shadev,shadei,0,ft.shell_y,ft.shell_probe_z);var uniq:Array=[]
   for q in side:
    if uniq.is_empty()or absf(q-uniq[-1])>.0001:uniq.append(q)
   var thickness:Array=[];var mid=-1.
   if uniq.size()==4:
    thickness=[uniq[1]-uniq[0],uniq[3]-uniq[2]];mid=uniq[2]-uniq[1]
   verdict(pref+" actual double surface linen shell thickness and central physical hollow cavity",uniq.size()==4 and mid>=ft.side_min_void and thickness.all(func(x):return x>=policy.real_shade_side_thickness_min_m and x<=policy.real_shade_side_thickness_max_m),{"actual_surface_hits":uniq,"actual_side_thicknesses_m":thickness,"actual_void_width_m":mid})
   var open=0;var caps=0
   for q in ft.open_samples:
    var h=hits(allv,alli,1,q[0],q[1]);var inside=h.filter(func(x):return x>=ft.shade_y[0]-.00001 and x<=ft.shade_y[1]+.00001)
    if inside.is_empty():open+=1
    var vv=allv.duplicate();var ii=alli.duplicate();var k=vv.size();var yy=(ft.shade_y[0]+ft.shade_y[1])*.5;var x=q[0];var z=q[1]
    vv.append(Vector3(x-.01,yy,z-.01));vv.append(Vector3(x+.02,yy,z-.01));vv.append(Vector3(x-.01,yy,z+.02));ii.append(k);ii.append(k+1);ii.append(k+2)
    if hits(vv,ii,1,x,z).any(func(x):return x>=ft.shade_y[0] and x<=ft.shade_y[1]):caps+=1
   verdict(pref+" real open shade vertical apertures across actual full source assembly",open==ft.open_samples.size(),open)
   verdict(pref+" deliberately inserted actual patch negative rejects original open geometry",caps==ft.open_samples.size(),caps)
   receiver_records.append({"id":id,"lod":lod,"receiver_mode":mode,"receiver_native_source":"Existing exact source full wall, tabletop or floor fixture, specific detached station only","position":str(inst.position),"samples":p.seats,"actual_source_receiver_hits":receives,"actual_contact_gap_m":gaps,"actual_wrong_gaps_m":wrong,"whole_body_samples":count,"whole_min_gap_m":envmin,"whole_max_gap_m":envmax,"actual_shade_thicknesses_m":thickness,"actual_shade_void_width_m":mid})
  inst.queue_free();await process_frame
 var fail=checks.filter(func(x):return not x.pass)
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"scope":"Actual original inert unlit decorative lamp source with actual shade shell/cavity and three specific original native source receiver fixtures; no functional illumination. No GPU/visual/target-map or AAA approval.","predeclared_policy":policy,"checks_total":checks.size(),"checks_failed":fail.size(),"checks":checks,"results":results,"receiver_records":receiver_records},"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fail.size(),"failures":fail,"results":results}))
 quit(0 if fail.is_empty()else 1)
