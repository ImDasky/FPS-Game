extends SceneTree
const HOST="res://civic-decorative-conduit-drafts/"
const ORIGINAL="res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn"
const NAMES=["BramleyTripleSculpture","MerewardRibbedSwag","LindenreachFlattenedOffset"]
const IDS=["D-PIPE_CONDUIT-003","D-PIPE_CONDUIT-004","D-PIPE_CONDUIT-005"]
var scene:Node3D
var passes=0
var fails:Array=[]
func ck(ok:bool,l:String)->void:
 if ok:passes+=1
 else:fails.append(l)
func coord(v:Vector3)->String:return "%d:%d:%d"%[roundi(v.x*1000000),roundi(v.y*1000000),roundi(v.z*1000000)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b)
 return x+"|"+y if x<y else y+"|"+x
func hits(v:PackedVector3Array,x:float,y:float,start:int=0,count:int=-1)->Array[float]:
 var found:Array[float]=[]
 var stop=v.size() if count<0 else start+count*3
 var p=Vector2(x,y)
 for i in range(start,stop,3):
  var a=Vector2(v[i].x,v[i].y);var b=Vector2(v[i+1].x,v[i+1].y);var c=Vector2(v[i+2].x,v[i+2].y)
  var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if s>=-0.00001 and t>=-0.00001 and s+t<=1.00001:found.append(v[i].z+s*(v[i+1].z-v[i].z)+t*(v[i+2].z-v[i].z))
 return found
func raw_sha(a:PackedByteArray)->String:
 var h=HashingContext.new()
 h.start(HashingContext.HASH_SHA256);h.update(a);return h.finish().hex_encode()
func stock_faces(wall:Node3D,tier:String)->PackedVector3Array:
 var m:MeshInstance3D=wall.get_node(tier+"/SplayedOpeningShell")
 var f=m.mesh.get_faces()
 var out=PackedVector3Array()
 for pt in f:out.append(m.to_global(pt))
 return out
func phys(x:float,y:float)->Dictionary:
 var hit=scene.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,y,0.75),Vector3(x,y,-0.35),1))
 return {} if hit.is_empty() else {"collider_path":str(hit.collider.get_path()),"position":[hit.position.x,hit.position.y,hit.position.z]}
func _audit_mesh(art:Node3D,tier:String,id:String)->Dictionary:
 var m:MeshInstance3D=art.get_node(tier);var a=m.mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var tex:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 var mat=m.mesh.surface_get_material(0)
 ck(v.size()==normal.size() and v.size()==tex.size() and tan.size()==v.size()*4,id+tier+" actual UV normals tangents")
 ck(mat.resource_path=="res://MAT_URB_Zinc_Weathered_001.tres" and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture and mat.metallic_texture,id+tier+" exact full authored zinc native PBR")
 ck(m.visibility_range_begin==(0.0 if tier=="Near" else 12.0) and m.visibility_range_end==(12.0 if tier=="Near" else 0.0),id+tier+" native LOD")
 var ct=0
 for r in art.part_records[tier]:
  var st=int(r.start)*3;var end=st+int(r.triangles)*3
  var edges={};var valid=true
  for i in range(st,end,3):
   var aa=v[i];var bb=v[i+1];var cc=v[i+2];var gn=(bb-aa).cross(cc-aa)
   valid=valid and gn.length_squared()>1e-18 and gn.normalized().dot(normal[i])< -0.999
   for j in [i,i+1,i+2]:
    valid=valid and v[j].is_finite() and normal[j].is_finite() and tex[j].is_finite()
    for k in range(4):valid=valid and is_finite(tan[j*4+k])
   for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:edges[e]=int(edges.get(e,0))+1
  ck(valid and edges.values().all(func(c):return c==2),id+tier+" actual closed physical part "+r.name)
  ct+=int(r.triangles)
 ck(ct*3==v.size(),id+tier+" actual triangle coverage")
 var box=m.mesh.get_aabb()
 ck(box.position.z >= -0.000001 and absf(box.position.z)<0.000001 and box.end.z<0.13 and art.position.y+box.position.y>2.45,id+tier+" above-eye no rear penetration datum")
 return {"points":v,"triangles":ct,"closed_parts":art.part_records[tier].size(),"actual_raw_vertex_sha256":raw_sha(v.to_byte_array()),"uv0_sha256":raw_sha(tex.to_byte_array()),"normal_sha256":raw_sha(normal.to_byte_array()),"bounds":[str(box.position),str(box.end)]}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var wall=load(ORIGINAL).instantiate();wall.name="ExactOriginalWicklow";scene.add_child(wall)
 await physics_frame;await physics_frame
 var stock={}
 for t in ["Near","Far"]:stock[t]=stock_faces(wall,t)
 var rays=[[1.5,2.61],[2.5,2.61],[1.8,2.73],[2.2,2.56],[2.0,1.0],[1.11,1.2],[2.89,1.2]]
 var basal=[]
 for p in rays:basal.append(phys(p[0],p[1]))
 ck(basal[4].is_empty(),"original center doorway open baseline")
 var report=[];var wall_gap_min=INF;var wall_gap_max=-INF;var seats=0
 for idx in range(3):
  var p=load(HOST+"PF_URB_"+NAMES[idx]+".tscn").instantiate()
  scene.add_child(p);p.position=Vector3(2.0,2.61,0.25073)
  await physics_frame;await physics_frame
  ck(p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","Light3D",true,false).is_empty() and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),IDS[idx]+" inert above-eye art, no collision/light/audio additions")
  for i in range(rays.size()):ck(phys(rays[i][0],rays[i][1])==basal[i],IDS[idx]+" unchanged original native wall/door/frame physics")
  var rec={"asset_id":IDS[idx],"tiers":{}}
  for tier in ["Near","Far"]:
   var m=_audit_mesh(p,tier,IDS[idx])
   var v:PackedVector3Array=m.points
   var shape_metrics={}
   if idx==0:
    for y in [-0.060,0.008,0.076]:ck(not hits(v,0,y).is_empty(),IDS[idx]+tier+" separate actual three strand faces")
    for y in [-0.026,0.042]:ck(hits(v,0,y).is_empty(),IDS[idx]+tier+" actual exposed gap between closed strands")
    shape_metrics["three_separate_strand_center_probes_and_two_gap_controls"]=5
   if idx==1:
    var step=0.84/(48.0 if tier=="Near" else 24.0)
    var crest=hits(v,0,-0.038)
    var valley=hits(v,step,-0.038+0.081*pow(step/0.42,2.0))
    var delta=crest.max()-valley.max() if not crest.is_empty() and not valley.is_empty() else -INF
    ck(delta>0.006,IDS[idx]+tier+" physical corrugation actual crest minus valley")
    shape_metrics["actual_rib_relief_m"]=delta
   if idx==2:
    var mid=hits(v,0,0)
    var depth=mid.max()-mid.min() if not mid.is_empty() else INF
    ck(depth>0.035 and depth<0.047,IDS[idx]+tier+" distinct flattened real depth")
    for y in [-0.038,0.038]:ck(not hits(v,0,y).is_empty(),IDS[idx]+tier+" actual broad oval sweep width")
    var x=0.37;var y=0.077*sin(x/0.43*PI*0.5)
    var band=hits(v,x,y)
    var diff=band.max()-mid.max() if not band.is_empty() and not mid.is_empty() else -INF
    ck(diff>0.003,IDS[idx]+tier+" actual raised decorative pressed band")
    shape_metrics["actual_flattened_depth_m"]=depth;shape_metrics["actual_band_extra_depth_m"]=diff
   var offsets=[]
   var mounts=p.part_records[tier].filter(func(x):return x.name=="Closed wall seat")
   ck(mounts.size()==p.pads.size(),IDS[idx]+tier+" actual separate two wall seats")
   for i in range(mounts.size()):
    var pad=p.pads[i];var r=mounts[i]
    for dx in [-0.015,0.0,0.015]:
     for dy in [-0.016,0.0,0.016]:
      var x=pad.x+dx;var y=pad.y+dy
      var z=hits(v,x,y,int(r.start)*3,int(r.triangles))
      ck(not z.is_empty() and absf(z.min())<0.000001,IDS[idx]+tier+" actual native physical seat back")
      var loc=p.to_global(Vector3(x,y,z.min() if not z.is_empty() else 9.0))
      for wtier in ["Near","Far"]:
       var ww=hits(stock[wtier],loc.x,loc.y)
       var gap=(loc.z-ww.max())*1000.0 if not ww.is_empty() else INF
       ck(is_finite(gap) and absf(gap)<(0.25 if wtier=="Near" else 1.0),IDS[idx]+tier+"/"+wtier+" exact actual source facade seat")
       ck(is_finite(gap) and absf(gap+25.0)>24.0,IDS[idx]+tier+"/"+wtier+" actual +25mm source gap control")
       seats+=1;offsets.append(gap)
       if is_finite(gap):wall_gap_min=minf(wall_gap_min,gap);wall_gap_max=maxf(wall_gap_max,gap)
      var ph=phys(loc.x,loc.y)
      ck(not ph.is_empty() and absf(ph.position[2]-0.25)<0.00016,IDS[idx]+tier+" original unmodified native collider at 0.25")
   m.erase("points");rec.tiers[tier]=m;rec.tiers[tier]["physical_shape_metrics"]=shape_metrics;rec.tiers[tier]["source_seat_gap_mm"]=offsets
  ck(rec.tiers.Near.triangles>rec.tiers.Far.triangles,IDS[idx]+" true lower far mesh triangle count")
  p.position.z+=0.025;await physics_frame
  var pad=p.pads[0];var loc=p.to_global(Vector3(pad.x,pad.y,0))
  var ww=hits(stock.Near,loc.x,loc.y)
  ck(not ww.is_empty() and absf(loc.z-ww.max()-0.025)<0.00025,IDS[idx]+" actual detached moved 25mm negative")
  p.position.z-=0.025;await physics_frame
  for i in range(rays.size()):ck(phys(rays[i][0],rays[i][1])==basal[i],IDS[idx]+" native original receiver restored no changed collision")
  p.free();await physics_frame
  report.append(rec)
 var data={"engine":Engine.get_version_info().string,"pass_count":passes,"failures":fails,"actual_native_drafts":report,"actual_mixed_source_mount_probes":seats,"source_gap_range_mm":[wall_gap_min,wall_gap_max],"exact_native_original_baseline_rays":basal,"scope":"Actual native generated static inert closed art, native original whole Wicklow receiver and exact source shell, original material, two real LODs, actual distinct shape and seating controls. No visual GPU/performance or actual functional equipment claim."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  "));f.close()
 print("CONDUIT_DRAFT_ACTUAL ",passes," failures ",fails)
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
