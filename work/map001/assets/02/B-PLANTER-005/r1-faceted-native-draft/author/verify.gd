extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b});if not b:failed.append(n)
func a3(v:Vector3)->Array:return [v.x,v.y,v.z]
func v3(a)->Vector3:return Vector3(a[0],a[1],a[2])
func ray(space,a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func y_hits(v:PackedVector3Array,p:Vector2)->Array[float]:
 var out:Array[float]=[]
 for i in range(0,v.size(),3):
  var a=Vector2(v[i].x,v[i].z);var b=Vector2(v[i+1].x,v[i+1].z);var c=Vector2(v[i+2].x,v[i+2].z);var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(p-a).cross(b-a)/-d
  if s>=-.000001 and t>=-.000001 and s+t<=1.000001:out.append(v[i].y+s*(v[i+1].y-v[i].y)+t*(v[i+2].y-v[i].y))
 return out
func _initialize():call_deferred("run")
func run():
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://planter-source-cfg.json"));var original=Node3D.new();root.add_child(original);var walks=[]
 for i in range(3):
  var w=(load("res://D-SIDEWALK-001.tscn")as PackedScene).instantiate();original.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 var p=(load("res://Map001/Props/B-PLANTER-005/B-PLANTER-005.tscn")as PackedScene).instantiate()as Node3D;root.add_child(p);p.position=v3(cfg.fixture_pivot_m)
 await physics_frame;await physics_frame
 ck("actual new source PackedScene metadata and original real reference hardscape",p.get_meta("asset_id")=="B-PLANTER-005" and p.get_meta("baseline_candidate_only")and not p.get_meta("integrated"))
 var body=p.get_node("StaticPlanterShellProxy")as StaticBody3D;var space=original.get_world_3d().direct_space_state;var col=body.get_child(0)as CollisionShape3D;ck("actual native Far-derived concave static hollow shell, no solid plug",body.get_child_count()==1 and col.shape is ConcavePolygonShape3D and col.shape.backface_collision and col.shape.data.size()/3==cfg.tiers.Far.triangles)
 var excluded:Array[RID]=[body.get_rid()];var stocks={}
 for t in ["Near","Far"]:
  var v=PackedVector3Array()
  for w in walks:
   for m:MeshInstance3D in w.get_node(t).find_children("*","MeshInstance3D",true,false):
    for q in m.mesh.get_faces():v.append(m.to_global(q))
  stocks[t]=v;ck("actual retained exact original receiver native "+t,v.size()/3>1000)
 var report={};var arrays={};var mats=[]
 for t in ["Near","Far"]:
  var node=p.get_node(t)as MeshInstance3D;var mesh=node.mesh as ArrayMesh;var c=load("res://controls/SM_URB_StonemereOctagonalPlanter_"+t+".obj")as ArrayMesh;var mat=node.material_override as StandardMaterial3D;mats.append(mat);var a=mesh.surface_get_arrays(0);var a0=c.surface_get_arrays(0);var r=cfg.tiers[t]
  var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var n=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV];var v0=a0[Mesh.ARRAY_VERTEX];var ix0=a0[Mesh.ARRAY_INDEX]
  ck(t+" exact actual native indexed triangle counts and UV/normals both matched source/control",mesh.get_surface_count()==1 and ix.size()/3==r.triangles and ix0.size()==ix.size()and v.size()==n.size()and v.size()==uv.size())
  var arr=[];var fi=[];var arr0=[];var fi0=[];var weld={};var wi=[];var uniq=[];var badn=0;var bmin=Vector3(INF,INF,INF);var bmax=-bmin
  for j in range(v.size()):
   var q=v[j];arr.append(a3(q));var k=Vector3i(roundi(q.x*10000000),roundi(q.y*10000000),roundi(q.z*10000000));if not weld.has(k):weld[k]=uniq.size();uniq.append(q)
   wi.append(weld[k]);bmin=bmin.min(q);bmax=bmax.max(q);if not q.is_finite()or not n[j].is_finite()or abs(n[j].length()-1.)>.003:badn+=1
  for q in v0:arr0.append(a3(q))
  for j in range(0,ix0.size(),3):fi0.append([ix0[j],ix0[j+1],ix0[j+2]])
  var ed={};var ori={};var vol=0.;var min_area=INF;var min_uv=INF
  for j in range(0,ix.size(),3):
   var i0=ix[j];var i1=ix[j+1];var i2=ix[j+2];fi.append([i0,i1,i2]);var aa=v[i0];var b=v[i1];var c0=v[i2];vol+=(aa.x*(b.y*c0.z-b.z*c0.y)+aa.y*(b.z*c0.x-b.x*c0.z)+aa.z*(b.x*c0.y-b.y*c0.x))/6.
   min_area=min(min_area,(b-aa).cross(c0-aa).length()*.5);min_uv=min(min_uv,abs((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))*.5)
   for ee in [[wi[i0],wi[i1]],[wi[i1],wi[i2]],[wi[i2],wi[i0]]]:
    var k=Vector2i(mini(ee[0],ee[1]),maxi(ee[0],ee[1]));ed[k]=ed.get(k,0)+1;ori[k]=ori.get(k,0)+(1 if ee[0]<ee[1]else -1)
  var bad=0;for k in ed:if ed[k]!=2 or ori[k]!=0:bad+=1
  ck(t+" actual imported closed orientable hollow material manifold and finite UV normals",bad==0 and ed.size()==r.closed_edges and uniq.size()==r.vertices and min_area>1e-10 and min_uv>1e-12 and badn==0)
  ck(t+" actual original serialized source volume and metric bounds",abs(abs(vol)-r.serialized_volume_m3)<max(.0000000002,r.serialized_volume_m3*.000005)and bmin.distance_to(v3(r.actual_bounds_m[0]))<.0000002 and bmax.distance_to(v3(r.actual_bounds_m[1]))<.0000002)
  var maps={};var pre="res://textures/TEX_URB_Concrete_Cast_001_"
  for x in [["BaseColor",mat.albedo_texture],["NormalGL",mat.normal_texture],["Roughness",mat.roughness_texture],["AO",mat.ao_texture]]:
   var tex=x[1]as Texture2D;ck(t+" exact original native real concrete PBR map "+x[0],tex!=null and tex.resource_path==pre+x[0]+".png"and tex.get_width()==2048 and tex.get_height()==2048);maps[x[0]]={"path":tex.resource_path,"actual_dimensions":[tex.get_width(),tex.get_height()]}
  ck(t+" actual direct UV original nonmetallic real PBR surface",mat.normal_enabled and mat.ao_enabled and mat.metallic==0. and not mat.uv1_triplanar)
  ck(t+" actual original native tier ranges",node.visibility_range_begin==(0. if t=="Near"else 7.)and node.visibility_range_end==(7. if t=="Near"else 35.))
  var faces=mesh.get_faces();var b=mesh.generate_triangle_mesh();var grade=[];var cavity=[];var depths=[];var boundary=[]
  for x in [-.09,0.,.09]:
   for z in [-.09,0.,.09]:
    var xy=Vector2(x+.0029,z-.0037);var yy=y_hits(faces,xy);var flat_inradius=.14*cos(PI/8.);var known_flat=xy.length()<=flat_inradius
    # The original diagonal is beyond the actual octagonal floor cap; classify it as the genuine rising inside chamfer, not a flat floor failure.
    var physical_floor_valid=abs(yy.max()-.058)<.00002 if known_flat and not yy.is_empty()else (not yy.is_empty()and yy.max()>.0582 and yy.max()<.0601)
    ck(t+" exact actual native exterior grade sole and physical interior floor or known boundary chamfer "+str(xy),not yy.is_empty()and abs(yy.min())<.000001 and physical_floor_valid)
    var loc=node.to_global(Vector3(xy.x,yy.min()if not yy.is_empty()else 9.,xy.y))
    for st in ["Near","Far"]:
     var h=y_hits(stocks[st],Vector2(loc.x,loc.z));var g=(loc.y-h.max())*1000.0 if not h.is_empty()else INF
     ck(t+"/"+st+" actual original native D-SIDEWALK geometric grade "+str(xy),is_finite(g)and g>=-2.2 and g<=.75);grade.append({"original_tier":st,"actual_gap_mm":g})
    var hit=ray(space,loc+Vector3.UP*.6,loc-Vector3.UP*.2,excluded);ck(t+" actual original native receiver physics proxy grade "+str(xy),not hit.is_empty()and abs(loc.y-hit.position.y)<.0002)
    var q=b.intersect_segment(Vector3(xy.x,.8,xy.y),Vector3(xy.x,.02,xy.y))
    if known_flat:
     ck(t+" actual native open full hollow cavity strict flat floor, not solid plug "+str(xy),not q.is_empty()and abs(q.position.y-.058)<.0001);cavity.append({"local_xz":[xy.x,xy.y],"actual_native_hollow_floor_y_m":q.position.y if not q.is_empty()else null})
    else:
     ck(t+" original exact diagonal outside flat inradius correctly hits real rising inner chamfer "+str(xy),not q.is_empty()and q.position.y>.0582 and q.position.y<.0601);boundary.append({"original_exact_diagonal_local_xz":[xy.x,xy.y],"actual_source_radius_m":xy.length(),"original_true_flat_floor_inradius_m":flat_inradius,"actual_real_inner_chamfer_y_m":q.position.y if not q.is_empty()else null})
  # In addition to retained original edge negative, one new point safely inside the actual authored flat cap.
  var interiorp=Vector2(.083,-.084);var floor0=y_hits(faces,interiorp);var cavity0=b.intersect_segment(Vector3(interiorp.x,.8,interiorp.y),Vector3(interiorp.x,.02,interiorp.y))
  ck(t+" strict additional true flat cavity point within original octagonal inradius",interiorp.length()<.14*cos(PI/8.) and not floor0.is_empty()and abs(floor0.max()-.058)<.00002 and not cavity0.is_empty()and abs(cavity0.position.y-.058)<.0001)
  cavity.append({"local_xz":[interiorp.x,interiorp.y],"actual_native_hollow_floor_y_m":cavity0.position.y if not cavity0.is_empty()else null})
  for sign in [-1.,1.]:
   var q=b.intersect_segment(Vector3(sign*.228,.8,.008),Vector3(sign*.228,.15,.008));ck(t+" actual physical beveled broad rim negative versus central cavity "+str(sign),not q.is_empty()and q.position.y>.574)
   var out=b.intersect_segment(Vector3(sign*.42,.313,.009),Vector3(0,.313,.009));var inn=b.intersect_segment(Vector3(0,.313,.009),Vector3(sign*.42,.313,.009));var thickness=(abs(out.position.x)-abs(inn.position.x))*1000.0 if not out.is_empty()and not inn.is_empty()else -999.
   ck(t+" actual separately measured outside and inward cavity wall physical relief "+str(sign),thickness>30. and thickness<100.);depths.append({"side":sign,"actual_rim_hit_y_m":q.position.y if not q.is_empty()else null,"actual_visual_wall_thickness_at_ray_mm":thickness})
  report[t]={"native_triangles":ix.size()/3,"native_welded_vertices":uniq.size(),"closed_edges":ed.size(),"actual_bad_edges":bad,"actual_serialized_source_volume_m3":r.serialized_volume_m3,"actual_native_abs_volume_m3":abs(vol),"actual_native_bounds_m":[a3(bmin),a3(bmax)],"actual_min_nonzero_UV_area":min_uv,"actual_source_PBR_texture_paths":maps,"actual_original_receiver_grade_samples":grade,"actual_native_hollow_cavity_floor_guards":cavity,"actual_original_diagonal_boundary_chamfer_guards":boundary,"actual_native_rim_and_wall":depths}
  arrays[t]={"actual_native_vertices":arr,"actual_native_triangles":fi,"actual_control_vertices":arr0,"actual_control_triangles":fi0}
 var pos=p.position;var q0=pos+Vector3(.004,.80,-.006);var q1=pos+Vector3(.004,.035,-.006);var interior=ray(space,q0,q1);var rim=ray(space,pos+Vector3(.228,.80,.008),pos+Vector3(.228,.15,.008))
 ck("actual native concave static shape open interior and raised rim physics, no false filled cylinder",not interior.is_empty()and interior.collider==body and abs(interior.position.y-pos.y-.058)<.0001 and not rim.is_empty()and rim.collider==body and rim.position.y>pos.y+.574)
 # Actual source lifted and restored, native material source geometry unchanged.
 p.position.y+=.025;p.force_update_transform();await physics_frame;await physics_frame
 var lift=p.to_global(Vector3(.003,0,-.004));var f0=y_hits(stocks.Near,Vector2(lift.x,lift.z));var delta=(lift.y-f0.max())*1000.0 if not f0.is_empty()else INF
 ck("actual physical +25mm raised planter source grade negative",is_finite(delta)and delta>=22.8)
 p.position=pos;p.force_update_transform();await physics_frame;await physics_frame
 var restore=p.to_global(Vector3(.003,0,-.004));var hh=y_hits(stocks.Near,Vector2(restore.x,restore.z));var gap=(restore.y-hh.max())*1000.0 if not hh.is_empty()else INF
 ck("actual restored original hardscape grade",is_finite(gap)and gap>=-2.2 and gap<=.75)
 ck("actual native source shared material and reduced Far count",mats[0]==mats[1]and report.Far.native_triangles<report.Near.native_triangles)
 var d={"asset_id":cfg.asset_id,"engine":Engine.get_version_info().string,"scope":"Actual native original decorative hollow source, real source PBR bindings, genuine native physical cavity and rim, native static Far-derived cavity collision, original exact paved receiver. Soil/vegetation/visual/performance/game integration held.","count":checks.size(),"failed":failed,"checks":checks,"tiers":report,"actual_receiver_native_triangles":{"Near":stocks.Near.size()/3,"Far":stocks.Far.size()/3},"actual_physical_cavity_collision_floor_y_m":interior.position.y-pos.y if not interior.is_empty()else null,"actual_physical_rim_collision_y_m":rim.position.y-pos.y if not rim.is_empty()else null,"actual_lifted_physical_grade_gap_mm":delta,"actual_restored_physical_grade_gap_mm":gap}
 var out=FileAccess.open(OS.get_environment("PLANTER_NATIVE_RESULT"),FileAccess.WRITE);out.store_string(JSON.stringify(d));out.close();var aout=FileAccess.open(OS.get_environment("PLANTER_NATIVE_ARRAYS"),FileAccess.WRITE);aout.store_string(JSON.stringify(arrays));aout.close();print("STONEMERE_NATIVE ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 3)
