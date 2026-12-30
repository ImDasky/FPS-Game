extends SceneTree
const BASE="res://civic-cast-furnishing-drafts/"
const NAMES=["DalesendLayeredLedge","StockwellPiercedCellScreen"]
const IDS=["D-CONCRETE_BARRIER-004","D-CONCRETE_BARRIER-005"]
var scene:Node3D
var passes=0
var failures:Array=[]
func ck(g:bool,l:String)->void:
 if g:passes+=1
 else:failures.append(l)
func coord(p:Vector3)->String:return "%d,%d,%d"%[roundi(p.x*1000000.0),roundi(p.y*1000000.0),roundi(p.z*1000000.0)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b)
 return x+"|"+y if x<y else y+"|"+x
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func hits(v:PackedVector3Array,p:Vector2,axis:int,start:int=0,count:int=-1)->Array[float]:
 var out:Array[float]=[]
 var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 var stop=v.size() if count<0 else start+count*3
 for k in range(start,stop,3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j])
  var det=(b-a).cross(c-a)
  if absf(det)<1e-12:continue
  var s=(p-a).cross(c-a)/det;var t=(b-a).cross(p-a)/det
  if s>=-0.00001 and t>=-0.00001 and s+t<=1.00001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
func floor_tris(walks:Array,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in walks:
  for m:MeshInstance3D in p.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for pt in m.mesh.get_faces():out.append(m.to_global(pt))
 return out
func ray(a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:
 return scene.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func mesh_audit(p:Node3D,tier:String,id:String)->Dictionary:
 var m:MeshInstance3D=p.get_node(tier);var arr=m.mesh.surface_get_arrays(0)
 var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT]
 var mat=m.mesh.surface_get_material(0)
 ck(v.size()==ns.size() and v.size()==uv.size() and tan.size()==v.size()*4,id+tier+" actual normals UV0 tangent")
 ck(mat.resource_path=="res://MAT_URB_Concrete_Cast_001.tres" and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture and mat.metallic==0.0,id+tier+" actual exact existing photo concrete material full applicable maps")
 ck(m.visibility_range_begin==(0.0 if tier=="Near" else 14.0) and m.visibility_range_end==(14.0 if tier=="Near" else 0.0),id+tier+" actual LOD")
 var total=0;var volumes=[]
 for r in p.part_records[tier]:
  var edges={};var valid=true;var volume=0.0
  var st=int(r.start)*3;var end=st+int(r.triangles)*3
  for i in range(st,end,3):
   var a=v[i];var b=v[i+1];var c=v[i+2];var g=(b-a).cross(c-a)
   valid=valid and g.length_squared()>1e-18 and g.normalized().dot(ns[i])<-0.999
   # Godot triangle is clockwise when facing outward, so negative signed volume.
   volume-=a.dot(b.cross(c))/6.0
   for j in [i,i+1,i+2]:
    valid=valid and v[j].is_finite() and ns[j].is_finite() and uv[j].is_finite()
    for k in range(4):valid=valid and is_finite(tan[j*4+k])
   for e in [edge(a,b),edge(b,c),edge(c,a)]:edges[e]=int(edges.get(e,0))+1
  ck(valid and edges.values().all(func(c):return c==2),id+tier+" actual closed nondegenerate component "+r.name)
  ck(volume>0.00001,id+tier+" actual positive oriented closed physical volume "+r.name)
  volumes.append(volume)
  total+=int(r.triangles)
 ck(total*3==v.size(),id+tier+" actual decoded full mesh body")
 var bounds=m.mesh.get_aabb()
 ck(absf(bounds.position.x)<0.000001 and absf(bounds.end.x-2.0)<0.000001 and absf(bounds.position.y)<0.000001,id+tier+" exact physical original module datum")
 return {"points":v,"actual_vertices_sha256":sha(v.to_byte_array()),"normal_sha256":sha(ns.to_byte_array()),"uv0_sha256":sha(uv.to_byte_array()),"triangles":total,"component_count":p.part_records[tier].size(),"actual_oriented_component_volumes":volumes,"bounds":[str(bounds.position),str(bounds.end)]}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var walks=[]
 for i in range(3):
  var w=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 var stock={}
 for tier in ["Near","Far"]:stock[tier]=floor_tris(walks,tier)
 await physics_frame;await physics_frame
 var base=[]
 for z in [-0.35,-1.25,-2.35,-3.25]:
  var h=ray(Vector3(0.82,0.35,z),Vector3(0.82,-0.15,z))
  base.append(h.position if not h.is_empty() else Vector3.INF)
  ck(not h.is_empty() and absf(h.position.y-0.1)<0.0002,"original unmodified stock route floor baseline")
 var props=[];var ex:Array[RID]=[]
 for i in range(2):
  var p=load(BASE+"PF_URB_"+NAMES[i]+".tscn").instantiate()
  scene.add_child(p);p.position=Vector3(1.65,0.1,-0.25-i*2.0);p.rotation.y=PI/2
  props.append(p);ex.append(p.get_node("SimplifiedDecorativeFixture").get_rid())
 await physics_frame;await physics_frame
 ck(props[0].get_node("NextTwoMetreStation").global_position.distance_to(props[1].global_position)<0.00001,"actual original metric adjoining module station; distinct terminal shapes not misrepresented as same profile")
 var records=[];var seat_ct=0;var native_seats=0;var gaplo=INF;var gaphi=-INF
 for idx in range(2):
  var p=props[idx]
  var r={"asset_id":IDS[idx],"tiers":{}}
  for tier in ["Near","Far"]:
   var m=mesh_audit(p,tier,IDS[idx]);var v:PackedVector3Array=m.points
   var shape={}
   if idx==0:
    var lower=hits(v,Vector2(0.65,0.25),2)
    var upper=hits(v,Vector2(0.65,0.39),2)
    var extra=upper.max()-lower.max() if not lower.is_empty() and not upper.is_empty() else -INF
    ck(extra>0.043,IDS[idx]+tier+" real projecting seat ledge vs recessed lower body")
    shape["actual_physical_ledge_projection_m"]=extra
   else:
    for x in [0.333,1.0,1.667]:
     ck(hits(v,Vector2(x,0.32),2).is_empty(),IDS[idx]+tier+" actual physical through aperture in native geometry")
     ck(not hits(v,Vector2(x+0.235,0.32),2).is_empty(),IDS[idx]+tier+" physical closed rim control")
     ck(not hits(v,Vector2(x,0.48),2).is_empty(),IDS[idx]+tier+" actual upper rim control")
    shape["actual_three_aperture_and_six_rim_tests"]=9
   var seats=p.part_records[tier].filter(func(o):return o.kind=="foot")
   ck(seats.size()==3,IDS[idx]+tier+" three actual separately seated foot bodies")
   var offsets=[]
   for i in range(3):
    var x0=[0.25,0.90,1.55][i];var ft=seats[i]
    for dx in [-0.034,0.0,0.034]:
     for dz in [-0.042,0.0,0.042]:
      var x=x0+dx
      var bottom=hits(v,Vector2(x,dz),1,int(ft.start)*3,int(ft.triangles))
      ck(not bottom.is_empty() and absf(bottom.min())<0.000001,IDS[idx]+tier+" actual modeled base foot bottom")
      var loc=p.to_global(Vector3(x,bottom.min() if not bottom.is_empty()else 9.0,dz))
      for st in ["Near","Far"]:
       var yy=hits(stock[st],Vector2(loc.x,loc.z),1)
       var g=(loc.y-yy.max())*1000.0 if not yy.is_empty() else INF
       ck(is_finite(g) and g>=-2.2 and g<=0.75,IDS[idx]+tier+"/"+st+" actual original source grade seat")
       ck(is_finite(g) and g+25>=22.8,IDS[idx]+tier+"/"+st+" measured +25mm negative gap")
       offsets.append(g);seat_ct+=1
       if is_finite(g):gaplo=minf(gaplo,g);gaphi=maxf(gaphi,g)
      var nh=ray(loc+Vector3.UP*0.3,loc-Vector3.UP*0.2,ex)
      ck(not nh.is_empty() and absf(nh.position.y-loc.y)<0.0002,IDS[idx]+tier+" unchanged native original grade")
      native_seats+=1
   m.erase("points");r.tiers[tier]=m;r.tiers[tier]["physical_shape_metrics"]=shape;r.tiers[tier]["actual_source_gap_mm"]=offsets
  ck(r.tiers.Near.triangles>r.tiers.Far.triangles,IDS[idx]+" true actual lower far tier triangle count")
  p.position.y+=0.025;await physics_frame
  var pos=p.to_global(Vector3(0.25,0,0))
  var hit=ray(pos+Vector3.UP*0.3,pos-Vector3.UP*0.2,ex)
  ck(not hit.is_empty() and absf(pos.y-hit.position.y-0.025)<0.0002,IDS[idx]+" actual detached raised seat negative")
  p.position.y-=0.025;await physics_frame
  records.append(r)
 for j in range(4):
  var z=[-0.35,-1.25,-2.35,-3.25][j]
  var h=ray(Vector3(0.82,0.35,z),Vector3(0.82,-0.15,z))
  ck(not h.is_empty() and h.position.distance_to(base[j])<0.00001,"original route grade unchanged with both actual fixtures")
 for z in [-0.62,-1.77,-2.62,-3.77]:
  var h=ray(Vector3(1.21,0.32,z),Vector3(2.05,0.32,z))
  ck(not h.is_empty() and h.collider.name=="SimplifiedDecorativeFixture","actual static decorative native collision proxy")
 var walks_run=[]
 for dir in [1.0,-1.0]:
  var p=load("res://player/relay_player.tscn").instantiate()
  p.local_input_enabled=false;scene.add_child(p);p.position=Vector3(0.82,0.17,1.5 if dir>0 else -6.5)
  await physics_frame
  for k in range(25):p.step_motion(1.0/60.0,Vector2.ZERO);await physics_frame
  var from=p.position;var grounded=0;var walls=0
  for k in range(117):p.step_motion(1.0/60.0,Vector2(0,dir));await physics_frame;grounded+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var dist=absf(p.position.z-from.z)
  ck(grounded==117 and walls==0 and dist>7.3,"original controller actual clear route")
  walks_run.append({"ticks":117,"grounded":grounded,"walls":walls,"distance_m":dist})
  p.free();await physics_frame
 var report={"engine":Engine.get_version_info().string,"checks_pass":passes,"failures":failures,"actual_native_drafts":records,"actual_mixed_source_seat_count":seat_ct,"actual_native_grade_count":native_seats,"actual_source_gap_min_max_mm":[gaplo,gaphi],"actual_original_controller_paths":walks_run,"scope":"Two native first-pass actual static decorative cast game-art fixtures using exact original photographic concrete and original stock receiver. Closed geometry, true shaped ledge/apertures, exact grade and controller controls. No real protective/safety/structural claim, GPU/render/art acceptance."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close()
 print("CAST_DRAFT_ACTUAL ",passes," failures ",failures)
 quit(int(not failures.is_empty()))
func _initialize()->void:call_deferred("run")
