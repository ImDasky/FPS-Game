extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b});if not b:failed.append(n)
func a3(v:Vector3):return [v.x,v.y,v.z]
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func coord(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*1000000),roundi(v.y*1000000),roundi(v.z*1000000)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b);return x+"|"+y if x<y else y+"|"+x
func y_hits(v:PackedVector3Array,p:Vector2)->Array[float]:
 var out:Array[float]=[]
 for i in range(0,v.size(),3):
  var a=Vector2(v[i].x,v[i].z);var b=Vector2(v[i+1].x,v[i+1].z);var c=Vector2(v[i+2].x,v[i+2].z);var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(p-a).cross(b-a)/-d
  if s>=-.00001 and t>=-.00001 and s+t<=1.00001:out.append(v[i].y+s*(v[i+1].y-v[i].y)+t*(v[i+2].y-v[i].y))
 return out
func ray(space,a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func hull(m:MeshInstance3D)->PackedVector2Array:
 var points=PackedVector2Array();for q in m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:var p=m.to_global(q);points.append(Vector2(p.x,p.z))
 return Geometry2D.convex_hull(points)
func center(p:PackedVector2Array)->Vector2:
 var c=Vector2.ZERO;for i in range(p.size()-1):c+=p[i]
 return c/float(p.size()-1)
func inte(h,axis):
 var a=INF;var b=-INF;for v in h:var y=v.dot(axis);a=min(a,y);b=max(b,y)
 return Vector2(a,b)
func sep(a,b)->float:
 var best=-INF
 for h in [a,b]:
  for j in range(h.size()-1):
   var e=h[j+1]-h[j];if e.length_squared()<1e-14:continue
   var n=Vector2(-e.y,e.x).normalized();var x=inte(a,n);var y=inte(b,n);best=max(best,max(x.x-y.y,y.x-x.y))
 return best
func _initialize():call_deferred("run")
func run():
 var floor_root=Node3D.new();root.add_child(floor_root);var stock=[]
 for i in range(3):
  var w=(load("res://D-SIDEWALK-001.tscn")as PackedScene).instantiate();floor_root.add_child(w);w.position=Vector3(0,0,4-i*4);stock.append(w)
 var pf=load("res://civic-natural-rock-drafts/PF_URB_ThornmeadRoundedCobbleCluster.tscn")as PackedScene
 var obj=pf.instantiate()as Node3D;root.add_child(obj);obj.position=Vector3(1.65,.1,-.25)
 var control=pf.instantiate()as Node3D;control.source_relief=false;control.has_static_game_collision=false;root.add_child(control);control.position=Vector3(40,0,40)
 await process_frame;await physics_frame;await physics_frame
 ck("actual original cluster and matched zero-source-height control",obj.get_meta("asset_id")=="I-ROCK-005"and obj.get_meta("baseline_candidate_only")and not obj.get_meta("integrated")and obj.sample_digest==control.sample_digest and obj.sample_digest=="8190ba355c167f493945f87e20440e145ff20346921eeb0117699e327972f63c")
 var body=obj.get_node("StaticCobbleClusterProxy")as StaticBody3D;ck("actual original three native static convex shapes",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==3 and obj.get_child_count()==4)
 var floor={}
 for t in ["Near","Far"]:
  var v=PackedVector3Array()
  for w in stock:
   for m:MeshInstance3D in w.get_node(t).find_children("*","MeshInstance3D",true,false):
    for pt in m.mesh.get_faces():v.append(m.to_global(pt))
  floor[t]=v;ck("exact retained original real hardscape native "+t,v.size()/3>1000)
 var space=floor_root.get_world_3d().direct_space_state;var orig=load("res://MAT_URB_Stone_Plinth_001.tres")as StandardMaterial3D;var names=["LowLens","RoundedShoulder","SquatRoundedPebble"];var results={};var source_groups={};var body_rids:Array[RID]=[body.get_rid()]
 var overall=Rect2();var first=true
 for name in names:
  var n=obj.get_node(name)as Node3D;var c=control.get_node(name)as Node3D;var col=body.get_node(name+"Convex")as CollisionShape3D
  ck(name+" actual native convex source proxy and exact component transform",col.shape is ConvexPolygonShape3D and col.shape.points.size()>8 and col.transform.is_equal_approx(n.transform))
  var rr={};source_groups[name]={}
  for t in ["Near","Far"]:
   var m=n.get_node(t)as MeshInstance3D;var z=c.get_node(t)as MeshInstance3D;var ar=m.mesh.surface_get_arrays(0);var ac=z.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var z0=ac[Mesh.ARRAY_VERTEX];var no=ar[Mesh.ARRAY_NORMAL];var uv=ar[Mesh.ARRAY_TEX_UV];var tan=ar[Mesh.ARRAY_TANGENT];var mat=m.mesh.surface_get_material(0)as StandardMaterial3D
   ck(name+t+" actual matched native topology and vertex normal/UV/tangent arrays",v.size()==z0.size()and v.size()==no.size()and no.size()==uv.size()and tan.size()==v.size()*4 and v.size()%3==0)
   ck(name+t+" exact original native real PBR source texture identities",mat.albedo_texture==orig.albedo_texture and mat.roughness_texture==orig.roughness_texture and mat.normal_texture==orig.normal_texture and mat.ao_texture==orig.ao_texture and mat.metallic==0. and mat.uv1_triplanar and not mat.uv1_world_triplanar)
   ck(name+t+" actual adjacent authored native LOD ranges",m.visibility_range_begin==(0. if t=="Near"else 7.)and m.visibility_range_end==(7. if t=="Near"else 0.))
   var ec={};var valid=true;var vol=0.;var maxd=0.;var moved=0;var fixed=0;var dotmin=1.;var mean=0.
   for i in range(0,v.size(),3):
    var aa=v[i];var bb=v[i+1];var cc=v[i+2];var g=(bb-aa).cross(cc-aa);vol-=aa.dot(bb.cross(cc))/6.
    valid=valid and g.length_squared()>1e-18
    for j in [i,i+1,i+2]:
     var dot=-g.normalized().dot(no[j]);valid=valid and dot>.19 and v[j].is_finite()and no[j].is_finite()and uv[j].is_finite();dotmin=min(dotmin,dot)
     for k in range(4):valid=valid and is_finite(tan[j*4+k])
     var delta=v[j].distance_to(z0[j]);maxd=max(maxd,delta);mean+=delta;moved+=int(delta>.00001)
     if abs(z0[j].y)<.000001:fixed+=1;valid=valid and delta<.000001
    for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:ec[e]=int(ec.get(e,0))+1
   ck(name+t+" actual closed oriented nondegenerate independent rounded stone mesh",valid and ec.values().all(func(x):return x==2)and vol>.00005)
   ck(name+t+" genuine source-derived physical relief versus matched zero-height native mesh",maxd>.0002 and maxd<.0045 and moved>v.size()/3 and fixed>0)
   var b=m.mesh.get_aabb();var ratio=b.size.y/max(b.size.x,b.size.z);ck(name+t+" actual original grounded distinct rounded broad macro",abs(b.position.y)<.000001 and ratio<.68 and ratio>.22 and b.size.y>.045)
   var gaps=[];var feet=[];var native_good=0
   for xy in [Vector2(0,0),Vector2(.014,0),Vector2(-.014,0),Vector2(0,.014),Vector2(0,-.014)]:
    var yy=y_hits(v,xy);ck(name+t+" actual physical closed sole "+str(xy),not yy.is_empty()and abs(yy.min())<.000001)
    if yy.is_empty():continue
    var loc=m.to_global(Vector3(xy.x,yy.min(),xy.y));feet.append(a3(loc))
    for st in ["Near","Far"]:
     var hh=y_hits(floor[st],Vector2(loc.x,loc.z));var dif=(loc.y-hh.max())*1000. if not hh.is_empty()else INF
     ck(name+t+"/"+st+" actual original hardscape native geometric grade "+str(xy),is_finite(dif)and dif>=-2.2 and dif<=.75)
     gaps.append({"actual_receiver_tier":st,"gap_mm":dif})
    var hit=ray(space,loc+Vector3.UP*.6,loc-Vector3.UP*.2,body_rids)
    ck(name+t+" actual original grade physics proxy "+str(xy),not hit.is_empty()and abs(loc.y-hit.position.y)<.0002);native_good+=int(not hit.is_empty()and abs(loc.y-hit.position.y)<.0002)
   var hp=hull(m);for x in hp:overall=Rect2(x,Vector2.ZERO) if first else overall.expand(x);first=false
   rr[t]={"actual_native_triangles":v.size()/3,"actual_raw_vertices_sha256":sha(v.to_byte_array()),"actual_matched_native_zero_height_raw_sha256":sha(z0.to_byte_array()),"actual_source_relief_max_mm":maxd*1000.,"actual_source_relief_mean_mm":mean*1000./v.size(),"actual_displaced_vertices":moved,"actual_fixed_sole_vertices":fixed,"actual_native_min_dot":dotmin,"actual_closed_oriented_volume_m3":vol,"native_bounds_m":[a3(b.position),a3(b.end)],"actual_macro_height_width_ratio":ratio,"actual_native_original_receiver_source_seat_samples":gaps,"actual_native_original_grade_proxy_samples_passed":native_good,"actual_world_source_feet_m":feet}
   source_groups[name][t]=rr[t].actual_raw_vertices_sha256
  ck(name+" actual lower Far mesh triangles",rr.Far.actual_native_triangles<rr.Near.actual_native_triangles)
  var center=n.global_position;var h=ray(space,center+Vector3.UP*.5,center-Vector3.UP*.1)
  ck(name+" actual native static convex positive",not h.is_empty()and h.collider==body and h.position.y>center.y+.02)
  results[name]={"actual_local_position_m":a3(n.position),"actual_yaw_rad":n.rotation.y,"actual_native_convex_points":col.shape.points.size(),"native_static_top_m":h.position.y if not h.is_empty()else null,"tiers":rr}
 ck("actual distinct original independent low stone source arrays",source_groups.LowLens.Near!=source_groups.RoundedShoulder.Near and source_groups.LowLens.Near!=source_groups.SquatRoundedPebble.Near and source_groups.RoundedShoulder.Near!=source_groups.SquatRoundedPebble.Near)
 var pairs={};for i in range(names.size()):
  for j in range(i+1,names.size()):
   var a=obj.get_node(names[i])as Node3D;var b=obj.get_node(names[j])as Node3D;var old=b.transform;var q={}
   for at in ["Near","Far"]:
    for bt in ["Near","Far"]:
     var am=a.get_node(at)as MeshInstance3D;var bm=b.get_node(bt)as MeshInstance3D;var ha=hull(am);var hb=hull(bm);var sep0=sep(ha,hb)*1000.;var init=Geometry2D.intersect_polygons(ha,hb);var d=center(ha)-center(hb)
     b.global_position+=Vector3(d.x,0.,d.y);b.force_update_transform();bm.force_update_transform();var wrong=Geometry2D.intersect_polygons(ha,hull(bm));b.transform=old;b.force_update_transform();bm.force_update_transform();var restored=Geometry2D.intersect_polygons(ha,hull(bm))
     var label=names[i]+"__"+names[j]+" "+at+"/"+bt;ck(label+" actual six mm separated native rounded source hulls",sep0>=5.999 and init.is_empty());ck(label+" actual deliberately moved overlapping source mesh negative",not wrong.is_empty());ck(label+" actual restored separate source hulls",restored.is_empty())
     q[at+"/"+bt]={"actual_native_separation_lower_bound_mm":sep0,"actual_negative_polygon_overlap_count":wrong.size(),"actual_restored_overlap_count":restored.size()}
   pairs[names[i]+"__"+names[j]]=q
 ck("actual compact peripheral cluster footprint and not over receiver side",overall.size.x<.55 and overall.size.y<.42 and overall.position.x>1.25 and overall.end.x<2.0)
 var away=Vector3(.82,.1,-.25);var clear=ray(space,away+Vector3.UP*.4,away-Vector3.UP*.1);ck("actual outside peripheral cluster retains original grade proxy, no walkability claim",not clear.is_empty()and clear.collider!=body and abs(clear.position.y-.1)<.0002)
 var old=obj.transform;obj.position.y+=.025;obj.force_update_transform();await physics_frame;await physics_frame;var lift=[]
 for name in names:
  var n=obj.get_node(name).get_node("Near");var loc=n.to_global(Vector3.ZERO);var yy=y_hits(floor.Near,Vector2(loc.x,loc.z));var g=(loc.y-yy.max())*1000. if not yy.is_empty()else INF
  ck(name+" actual source cluster raised 25 mm grade negative",is_finite(g)and g>=22.8 and g>.75);lift.append({"stone":name,"actual_lifted_physical_gap_mm":g})
 obj.transform=old;obj.force_update_transform();await physics_frame;await physics_frame
 for name in names:
  var n=obj.get_node(name).get_node("Near");var loc=n.to_global(Vector3.ZERO);var yy=y_hits(floor.Near,Vector2(loc.x,loc.z));var g=(loc.y-yy.max())*1000. if not yy.is_empty()else INF;ck(name+" restored actual original native hardscape grade",is_finite(g)and g>=-2.2 and g<=.75)
 var out={"asset_id":"I-ROCK-005","engine":Engine.get_version_info().string,"scope":"Native source-generated three distinct actual rounded stone meshes, exact original PBR material and derivative photo height, shape separation, static proxy and actual original paved receiver; no soil, walkability, visual, performance, static interchange, final art or integration claim.","count":checks.size(),"failed":failed,"checks":checks,"actual_original_source_height_grid_digest":obj.sample_digest,"actual_original_receiver_native_triangles":{"Near":floor.Near.size()/3,"Far":floor.Far.size()/3},"actual_stone_native_results":results,"actual_all_mixed_pair_hull_separation":pairs,"actual_native_peripheral_cluster_footprint_m":[overall.size.x,overall.size.y],"actual_lifted_source_controls":lift}
 var f=FileAccess.open(OS.get_environment("THORNMEAD_NATIVE_RESULT"),FileAccess.WRITE);f.store_string(JSON.stringify(out));f.close();print("THORNMEAD_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 3)
