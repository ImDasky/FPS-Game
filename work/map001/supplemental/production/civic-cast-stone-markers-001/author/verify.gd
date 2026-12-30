extends SceneTree
var checks:Array=[]
var actual_arrays:Dictionary={}
var records:Array=[]
func ck(n:String,ok:bool,v:Variant)->void:checks.append({"name":n,"pass":ok,"observed":v})
func a3(v:Vector3)->Array:return [v.x,v.y,v.z]
func ray(space,a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func y_hits(v:PackedVector3Array,px:float,pz:float)->Array:
 var out:Array=[]
 for i in range(0,v.size(),3):
  var a=v[i];var b=v[i+1];var c=v[i+2]
  if px<minf(a.x,minf(b.x,c.x))-1e-7 or px>maxf(a.x,maxf(b.x,c.x))+1e-7 or pz<minf(a.z,minf(b.z,c.z))-1e-7 or pz>maxf(a.z,maxf(b.z,c.z))+1e-7:continue
  var ab=Vector2(b.x-a.x,b.z-a.z);var ac=Vector2(c.x-a.x,c.z-a.z);var aq=Vector2(px-a.x,pz-a.z);var den=ab.cross(ac)
  if absf(den)<1e-13:continue
  var u=aq.cross(ac)/den;var w=ab.cross(aq)/den
  if u>=-1e-6 and w>=-1e-6 and u+w<=1.000001:out.append(a.y+u*(b.y-a.y)+w*(c.y-a.y))
 out.sort();return out
func radial(v:PackedVector3Array,y:float,t:float)->Array:
 var d=Vector2(cos(t),sin(t));var e=Vector2(-sin(t),cos(t));var out:Array=[]
 for i in range(0,v.size(),3):
  var a=v[i];var b=v[i+1];var c=v[i+2]
  if y<minf(a.y,minf(b.y,c.y))-1e-7 or y>maxf(a.y,maxf(b.y,c.y))+1e-7:continue
  var a0=Vector2(a.y,Vector2(a.x,a.z).dot(e));var b0=Vector2(b.y,Vector2(b.x,b.z).dot(e));var c0=Vector2(c.y,Vector2(c.x,c.z).dot(e));var u=b0-a0;var w=c0-a0;var q=Vector2(y,0)-a0;var den=u.cross(w)
  if absf(den)<1e-13:continue
  var k=q.cross(w)/den;var m=u.cross(q)/den
  if k>=-1e-6 and m>=-1e-6 and k+m<=1.000001:
   var p=a+k*(b-a)+m*(c-a);var r=Vector2(p.x,p.z).dot(d)
   if r>0:out.append(r)
 out.sort();return out
func arrays(mesh:Mesh)->Dictionary:
 var a=mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if ix.is_empty():
  ix.resize(v.size())
  for i in range(v.size()):ix[i]=i
 return {"v":v,"i":ix,"uv":a[Mesh.ARRAY_TEX_UV],"n":a[Mesh.ARRAY_NORMAL],"t":a[Mesh.ARRAY_TANGENT]}
func serial(m:Dictionary)->Dictionary:
 var v=[];var i=[];var uv=[]
 for q in m.v:v.append(a3(q))
 for q in m.uv:uv.append([q.x,q.y])
 for j in range(0,m.i.size(),3):i.append([m.i[j],m.i[j+1],m.i[j+2]])
 return {"native_vertices":v,"native_indices":i,"native_uv":uv}
func _initialize()->void:call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://markers-cfg.json"));var original=Node3D.new();root.add_child(original);var walks=[]
 for i in range(3):
  var w:Node3D=load("res://D-SIDEWALK-001.tscn").instantiate();original.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 await physics_frame;await physics_frame
 var stocks={}
 for t in ["Near","Far"]:
  var v=PackedVector3Array()
  for w in walks:
   for m:MeshInstance3D in w.get_node(t).find_children("*","MeshInstance3D",true,false):
    for q in m.mesh.get_faces():v.append(m.to_global(q))
  stocks[t]=v;ck("Exact original retained full hardscape actual native visual "+t,v.size()/3>1000,v.size()/3)
 var space=original.get_world_3d().direct_space_state
 for c in cfg.assets:
  var aid=c.asset_id;var p=c.source_profile;var inst:Node3D=load("res://"+c.runtime_scene_path).instantiate();root.add_child(inst);inst.position=Vector3(c.selected_original_receiver[0],c.selected_original_receiver[1],c.selected_original_receiver[2]);actual_arrays[aid]={}
  var body:StaticBody3D=inst.get_node("StaticMarkerProxy");var col:CollisionShape3D=body.get_node("SourceDerivedConvexProxy");var pp:PackedVector3Array=col.shape.points;var good=body.collision_layer==1 and body.collision_mask==0 and pp.size()==c.actual_source_static_convex_points.size()
  for i in range(pp.size()):
   var a=c.actual_source_static_convex_points[i]
   if pp[i].distance_to(Vector3(a[0],a[1],a[2]))>2e-7:good=false
  ck(aid+" actual original source-derived bounded static decorative convex points",good,pp.size())
  await physics_frame;await physics_frame
  var excluded:Array[RID]=[body.get_rid()]
  var declared_mat="res://Map001/Props/B-PLANTER-005/materials/MAT_URB_Stonemere_Concrete040.tres"if p.role=="concrete"else "res://MAT_URB_Stone_Plinth_001.tres"
  for tier in ["Near","Far"]:
   var pref=aid+"/"+tier+" ";var node:MeshInstance3D=inst.get_node(tier);var mesh=node.mesh;var mat=node.material_override;var m=arrays(mesh);var ctrl=load("res://controls/SM_URB_"+p.name+"_"+tier+".obj");var co=arrays(ctrl);var r=c.tiers[tier];var bounds=mesh.get_aabb()
   ck(pref+" exact actual indexed native candidate and imported zero-height-control triangle counts",mesh.get_surface_count()==1 and ctrl.get_surface_count()==1 and m.i.size()/3==r.triangles and m.i.size()==co.i.size(),[m.i.size()/3,co.i.size()/3])
   var bad=0;var gb=0;var ub=0
   for i in range(m.v.size()):
    if not m.v[i].is_finite()or not m.uv[i].is_finite()or not m.n[i].is_finite()or absf(m.n[i].length()-1.)>.005:bad+=1
   for j in m.t:
    if not is_finite(j):bad+=1
   for i in range(0,m.i.size(),3):
    var a=m.i[i];var b=m.i[i+1];var x=m.i[i+2]
    if (m.v[b]-m.v[a]).cross(m.v[x]-m.v[a]).length()<1e-10:gb+=1
    if absf((m.uv[b]-m.uv[a]).cross(m.uv[x]-m.uv[a]))<1e-12:ub+=1
   ck(pref+" actual finite complete source UV normals/tangents and no native degenerates",bad==0 and gb==0 and ub==0 and m.v.size()==m.uv.size()and m.v.size()==m.n.size()and m.t.size()==m.v.size()*4,[bad,gb,ub,m.v.size()])
   var b0=r.actual_serialized_bounds_m[0];var b1=r.actual_serialized_bounds_m[1];ck(pref+" exact source metric bounds, seated local Y zero",bounds.position.distance_to(Vector3(b0[0],b0[1],b0[2]))<2e-7 and bounds.end.distance_to(Vector3(b1[0],b1[1],b1[2]))<2e-7 and absf(bounds.position.y)<1e-7,[str(bounds.position),str(bounds.end)])
   ck(pref+" actual original registered exact nonmetallic direct UV PBR resource",mat.resource_path==declared_mat and mat.normal_enabled and mat.ao_enabled and mat.metallic==0. and not mat.uv1_triplanar,[mat.resource_path,mat.normal_scale])
   var ppref="res://textures/TEX_URB_Concrete_Cast_001_"if p.role=="concrete"else "res://textures/TEX_URB_Stone_Plinth_001_"
   for a in [["BaseColor",mat.albedo_texture],["NormalGL",mat.normal_texture],["Roughness",mat.roughness_texture],["AO",mat.ao_texture]]:
    var tx=a[1];ck(pref+" actual original native stock "+a[0],tx!=null and tx.resource_path==ppref+a[0]+".png"and tx.get_width()==2048 and tx.get_height()==2048,[tx.resource_path,tx.get_width(),tx.get_height()])
   ck(pref+" actual explicit authored LOD",absf(node.visibility_range_begin-(0. if tier=="Near"else p.lod))<1e-5 and absf(node.visibility_range_end-(p.lod if tier=="Near"else 35.))<1e-5,[node.visibility_range_begin,node.visibility_range_end])
   var faces=mesh.get_faces();var feet=[];var failures=0;var fphys=0;var base_checks=0
   for x in [-.046,0.,.046]:
    for z in [-.046,0.,.046]:
     var xx=x+.0029;var zz=z-.0037;var source=y_hits(faces,xx,zz)
     if source.is_empty()or absf(source[0])>1e-7:base_checks+=1;continue
     var pos=inst.to_global(Vector3(xx,source[0],zz))
     for st in ["Near","Far"]:
      var h=y_hits(stocks[st],pos.x,pos.z);var gap=(pos.y-h[-1])*1000. if not h.is_empty()else INF
      if not is_finite(gap)or gap< -2.2 or gap>.75:failures+=1
      feet.append({"original_tier":st,"point_local_xz":[xx,zz],"actual_native_original_receiver_gap_mm":gap})
     var ph=ray(space,pos+Vector3.UP*1.2,pos-Vector3.UP*.2,excluded)
     if ph.is_empty()or absf(ph.position.y-pos.y)>.0002:fphys+=1
   ck(pref+" actual original matched native sole + original hardscape both tiers and native original grade physics",base_checks==0 and failures==0 and fphys==0 and feet.size()==18,[base_checks,failures,fphys,feet.size()])
   var envelope=[]
   for st in ["Near","Far"]:
    var count=0;var misses=0;var bad0=0;var gm=999.
    for i in range(11):
     for j in range(11):
      var px=lerpf(bounds.position.x+.006,bounds.end.x-.006,float(i)/10.);var pz=lerpf(bounds.position.z+.006,bounds.end.z-.006,float(j)/10.);var hh=y_hits(faces,px,pz)
      if hh.is_empty():continue
      var pos=inst.to_global(Vector3(px,hh[0],pz));var h=y_hits(stocks[st],pos.x,pos.z)
      if h.is_empty():misses+=1;continue
      var gap=(pos.y-h[-1])*1000.;count+=1;gm=minf(gm,gap)
      if gap < -2.2:bad0+=1
    ck(pref+st+" full actual original source body footprint no penetration beyond original grade policy",count>=50 and misses==0 and bad0==0,[count,misses,bad0,gm]);envelope.append({"receiver_tier":st,"actual_samples":count,"min_gap_mm":gm})
   var top=y_hits(faces,0,0);ck(pref+" genuine solid physical source central top and foot",not top.is_empty()and absf(top[0])<1e-7 and absf(top[-1]-float(p.top_y))<.00015,top)
   var features={}
   if p.form=="square":
    var a=radial(faces,.35,0.);var b=radial(faces,.35,PI*.25);var ratio=b[-1]/a[-1] if not a.is_empty()and not b.is_empty()else 0.
    ck(pref+" actual original tapered square shaft, rounded corner distinct radial cross section",ratio>1.22 and ratio<1.46,[a,b,ratio]);features["square_radial_ratio"]=ratio
   elif p.form=="fluted":
    var valleys=[];var fail=0
    for j in range(8):
     var theta=j*TAU/8.;var a=radial(faces,.30,theta);var b=radial(faces,.30,theta+PI/8.)
     if a.is_empty()or b.is_empty():fail+=1;continue
     var relief=(a[-1]-b[-1])*1000.
     if relief<9. or relief>19.:fail+=1
     valleys.append(relief)
    ck(pref+" actual eight physically formed flutes, distinct from smooth coated post",fail==0 and valleys.size()==8,valleys);features["actual_eight_peak_to_valley_mm"]=valleys
   else:
    var a=radial(faces,.196,0);var b=radial(faces,.382,0);var z=radial(faces,.196,PI*.5);var ratio=a[-1]/b[-1]if not a.is_empty()and not b.is_empty()else 0.
    ck(pref+" genuine rounded squat stone marker cross profile, no duplicated sculpture",ratio>2.2 and not z.is_empty()and absf(z[-1]-a[-1])<.012,[a,b,z,ratio]);features["mid_to_upper_radius_ratio"]=ratio
   records.append({"asset_id":aid,"lod":tier,"actual_native_original_grade_samples":feet,"actual_full_body_envelope":envelope,"actual_features":features})
   actual_arrays[aid][tier]={"source":serial(m),"control":serial(co)}
  var top=ray(space,inst.position+Vector3(0,1.4,0),inst.position+Vector3(0,.01,0))
  ck(aid+" actual native source-derived static marker top contact",not top.is_empty()and top.collider==body and absf(top.position.y-inst.position.y-p.top_y)<.00025,top.get("position"))
  var pos=inst.position;inst.position.y+=.025;await physics_frame;await physics_frame
  var lift=inst.to_global(Vector3(.003,0,-.004));var hh=y_hits(stocks.Near,lift.x,lift.z);var delta=(lift.y-hh[-1])*1000. if not hh.is_empty()else INF
  ck(aid+" actual original +25mm moved-away grade negative",is_finite(delta)and delta>=22.8,delta)
  inst.position=pos;await physics_frame;await physics_frame
  var rr=ray(space,inst.position+Vector3(0,1.4,0),inst.position+Vector3(0,.01,0));ck(aid+" actual original native restored static contact",not rr.is_empty()and rr.collider==body and absf(rr.position.y-pos.y-p.top_y)<.00025,rr.get("position"))
  inst.queue_free();await process_frame;await physics_frame
 var aa=FileAccess.open(OS.get_environment("MARKER_NATIVE_ARRAYS"),FileAccess.WRITE);aa.store_string(JSON.stringify(actual_arrays));aa.close();var failed=checks.filter(func(x):return not x.pass)
 var report={"engine":Engine.get_version_info().string,"scope":"Three original static decorative civic markers and actual native zeroheight controls, actual original visual and physics hardscape receiver. No vehicle barrier function/safety ratings, visual/AAA, GPU/game integration claim.","checks_total":checks.size(),"checks_failed":failed.size(),"checks":checks,"records":records}
 var f=FileAccess.open(OS.get_environment("MARKER_NATIVE_REPORT"),FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close();print(JSON.stringify({"total":checks.size(),"failed":failed}));quit(0 if failed.is_empty()else 1)
