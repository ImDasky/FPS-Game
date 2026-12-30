extends SceneTree
const BASE="res://civic-fence-family-drafts/"
const NAMES=["WillowcourtDiamondOpenwork","FerryfoldPiercedMedallions","MarlinrowHorizontalVanes","CivicFamilyTerminalPost"]
const IDS=["D-METAL_FENCE-004","D-METAL_FENCE-005","D-METAL_FENCE-006","shared terminal component (not additional inventory)"]
var errors:Array=[]
var good:int=0
var scene:Node3D
func ck(state:bool,label:String)->void:
 if state:good+=1
 else:errors.append(label)
func ray(a:Vector3,b:Vector3,ignore:Array[RID]=[])->Dictionary:
 return scene.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ignore))
func fmt(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*1000000.0),roundi(v.y*1000000.0),roundi(v.z*1000000.0)]
func edge(a:Vector3,b:Vector3)->String:
 var x=fmt(a);var y=fmt(b)
 return x+"|"+y if x<y else y+"|"+x
func projected_hit(v0:Vector3,v1:Vector3,v2:Vector3,p:Vector2,ax:int)->float:
 var i=1 if ax==0 else 0
 var j=1 if ax==2 else 2
 var a=Vector2(v0[i],v0[j]);var b=Vector2(v1[i],v1[j]);var c=Vector2(v2[i],v2[j])
 var det=(b-a).cross(c-a)
 if absf(det)<1e-12:return INF
 var v=(p-a).cross(c-a)/det
 var w=(b-a).cross(p-a)/det
 if v< -0.00001 or w< -0.00001 or v+w>1.00001:return INF
 return v0[ax]+v*(v1[ax]-v0[ax])+w*(v2[ax]-v0[ax])
func hits(v:PackedVector3Array,p:Vector2,axis:int,start:int=0,n:int=-1)->Array[float]:
 var out:Array[float]=[]
 var stop=v.size() if n<0 else start+n*3
 for i in range(start,stop,3):
  var t=projected_hit(v[i],v[i+1],v[i+2],p,axis)
  if is_finite(t):out.append(t)
 return out
func stock_height(triangles:PackedVector3Array,x:float,z:float)->float:
 var ys=hits(triangles,Vector2(x,z),1)
 return -INF if ys.is_empty() else ys.max()
func stock_triangles(parts:Array,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in parts:
  for m:MeshInstance3D in p.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for s in range(m.mesh.get_surface_count()):
    var a=m.mesh.surface_get_arrays(s);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var idx=a[Mesh.ARRAY_INDEX]
    if idx==null or idx.is_empty():
     for t in v:out.append(m.global_transform*t)
    else:
     for k in idx:out.append(m.global_transform*v[k])
 return out
func native_mesh(p:Node3D,tier:String)->Dictionary:
 var mesh=p.get_node(tier).mesh
 var a=mesh.surface_get_arrays(0)
 var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var norm:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 var n=points.size()
 var rec=p.part_records[tier]
 var mat=mesh.surface_get_material(0)
 ck(mesh.get_surface_count()==1,"one material surface")
 ck(points.size()==norm.size() and n==uv.size() and n*4==tang.size(),"native metric UV normals & tangents")
 ck(mat.resource_path=="res://MAT_URB_Zinc_Weathered_001.tres" and mat.albedo_texture!=null and mat.metallic_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,"actual exact full zinc PBR donor")
 ck(p.get_node(tier).visibility_range_begin==(14.0 if tier=="Far" else 0.0) and p.get_node(tier).visibility_range_end==(14.0 if tier=="Near" else 0.0),"native exclusive LOD")
 var exact_cnt=0
 var max_n=0.0
 for r in rec:
  var e:Dictionary={}
  var start=int(r.first_triangle)*3
  var stop=start+int(r.triangles)*3
  var valid=true
  for i in range(start,stop,3):
   var a0=points[i];var b=points[i+1];var c=points[i+2]
   var g=(b-a0).cross(c-a0)
   if g.length_squared()<1e-18:valid=false
   var nd=g.normalized().dot(norm[i])
   max_n=maxf(max_n,nd+1.0)
   if nd> -0.999 or not is_finite(nd):valid=false
   for j in [i,i+1,i+2]:
    if not points[j].is_finite() or not norm[j].is_finite() or not uv[j].is_finite():valid=false
    for k in range(4):
     if not is_finite(tang[j*4+k]):valid=false
   for k in [edge(a0,b),edge(b,c),edge(c,a0)]:e[k]=int(e.get(k,0))+1
  ck(valid and e.values().all(func(x):return x==2),"actual closed nondegenerate face component "+r.name)
  exact_cnt+=int(r.triangles)
 ck(exact_cnt*3==n,"full decoded triangle coverage")
 return {"points":points,"triangles":n/3,"components":rec.size(),"normal_max_deviation":max_n,"native_array_sha256":points.to_byte_array().hex_encode().sha256_text(),"bounds":{"min":str(mesh.get_aabb().position),"max":str(mesh.get_aabb().end)}}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var walks:Array=[]
 for i in range(3):
  var orig=load("res://D-SIDEWALK-001.tscn").instantiate()
  scene.add_child(orig);orig.position=Vector3(0,0,4-i*4);walks.append(orig)
 var parts:Array=[]
 var ignored:Array[RID]=[]
 for i in range(4):
  var p=load(BASE+"PF_URB_"+NAMES[i]+".tscn").instantiate()
  scene.add_child(p);p.position=Vector3(1.65,0.1,-0.25-i*2);p.rotation.y=PI/2
  parts.append(p);ignored.append(p.get_node("SimplifiedStaticPlayerBarrier").get_rid())
 await physics_frame;await physics_frame
 var stock={}
 for tier in ["Near","Far"]:stock[tier]=stock_triangles(walks,tier)
 var result=[]
 var all_data=[]
 var native_seats=0
 var source_seats=0
 var surface_min=INF
 var surface_max=-INF
 for i in range(4):
  var p=parts[i]
  var data={}
  var rec={"id":IDS[i],"tiers":{}}
  for tier in ["Near","Far"]:
   var m=native_mesh(p,tier)
   data[tier]=m
   var points=m.points
   var triangles:PackedVector3Array=points
   ck(absf(p.get_node(tier).mesh.get_aabb().position.y)<0.00001 and absf(p.get_node(tier).mesh.get_aabb().end.y-0.966)<0.00001,"native exact base and upper datum")
   var r=p.part_records[tier][0]
   var contacts=[]
   for x in [-0.035,0.0,0.035]:
    for z in [-0.031,0.0,0.031]:
     var bottom=hits(triangles,Vector2(x,z),1,0,int(r.triangles))
     ck(not bottom.is_empty() and absf(bottom.min())<0.00001,"actual decoded shoe bottom")
     var loc=p.to_global(Vector3(x,0,z))
     for stier in ["Near","Far"]:
      var yy=stock_height(stock[stier],loc.x,loc.z)
      var off=(loc.y+bottom.min()-yy)*1000.0 if not bottom.is_empty() else INF
      ck(is_finite(off) and off>=-2.2 and off<=0.75,"mixed actual source shoe/sidewalk seam "+IDS[i]+" "+tier+"/"+stier)
      if is_finite(off):surface_min=minf(surface_min,off);surface_max=maxf(surface_max,off)
      source_seats+=1
      ck(is_finite(off) and off+25.0>=22.8,"actual measured source +25mm raised negative")
      contacts.append(off)
   var tests=[]
   if i==0:
    for k in range(4):
     tests.append([0.2775+0.48*k,0.5025,false])
     tests.append([0.2775+0.48*k,0.848,true])
   if i==1:
    for k in range(3):
     for row in range(2):
      tests.append([0.375+0.625*k,0.33+row*0.325,false])
      tests.append([0.375+0.625*k,0.18+row*0.325,true])
   if i==2:
    for k in range(5):
     tests.append([1.0,0.23+k*0.137,true])
     if k<4:tests.append([1.0,0.2985+k*0.137,false])
   for t in tests:ck((not hits(triangles,Vector2(t[0],t[1]),2).is_empty())==t[2],"actual decorative shape through-opening/control "+IDS[i])
   var summary=m.duplicate();summary.erase("points");rec.tiers[tier]=summary
   rec.tiers[tier]["actual_source_contact_mm"]=contacts
   rec.tiers[tier]["physical_opening_control_count"]=tests.size()
  ck(data.Near.triangles>data.Far.triangles,"actual far tier lower triangles")
  for x in [-0.035,0.0,0.035]:
   for z in [-0.031,0.0,0.031]:
    var l=p.to_global(Vector3(x,0,z))
    var h=ray(l+Vector3.UP*0.23,l-Vector3.UP*0.2,ignored)
    ck(not h.is_empty() and absf(h.position.y-l.y)<0.0002,"actual native original grade proxy contact")
    native_seats+=1
  # make actual detached negative, all colliders are retained; exclude only the authored props for receiver-only seat ray.
  p.position.y+=0.025;await physics_frame
  var l=p.global_position
  var h=ray(l+Vector3.UP*0.23,l-Vector3.UP*0.2,ignored)
  ck(not h.is_empty() and absf(l.y-h.position.y-0.025)<0.0002,"25mm actual raised receiver negative")
  p.position.y-=0.025;await physics_frame
  # Re-read immutable mesh vertices separately after deleting only copy from the report.
  var nv={}
  for t in ["Near","Far"]:nv[t]=p.get_node(t).mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
  all_data.append(nv)
  result.append(rec)
 var seams=0
 var seam_max=0.0
 for i in range(3):
  ck(parts[i].get_node("NextSharedPost").global_position.distance_to(parts[i+1].global_position)<0.00001,"exact mixed-family 2m receiver connection")
  for at in ["Near","Far"]:
   for bt in ["Near","Far"]:
    var a=all_data[i][at];var b=all_data[i+1][bt]
    for yy in [0.135,0.870]:
     var left=hits(a,Vector2(yy,0),0)
     var right=hits(b,Vector2(yy,0),0)
     var gap=2.0+right.min()-left.max() if not left.is_empty() and not right.is_empty() else INF
     # Right includes its own panel; its min surface here is exact seating column.
     ck(is_finite(gap) and absf(gap)<0.00002,"actual mixed-tier frame to next post face seam")
     if is_finite(gap):seam_max=maxf(seam_max,absf(gap))
     seams+=1
 var barrier_rays=0
 for z in [-0.84,-1.6,-2.82,-3.77,-4.84,-5.77]:
  var h=ray(Vector3(1.12,0.65,z),Vector3(2.3,0.65,z))
  ck(not h.is_empty() and h.collider.name=="SimplifiedStaticPlayerBarrier","explicit simplified fictional player collision")
  barrier_rays+=1
 var runs=[]
 for dir in [1.0,-1.0]:
  var p=load("res://player/relay_player.tscn").instantiate()
  p.local_input_enabled=false;scene.add_child(p)
  p.position=Vector3(0.82,0.17,1.5 if dir>0 else -6.5)
  await physics_frame
  for k in range(25):p.step_motion(1.0/60.0,Vector2.ZERO);await physics_frame
  var from=p.position
  var grounded=0;var walls=0
  for k in range(117):p.step_motion(1.0/60.0,Vector2(0,dir));await physics_frame;grounded+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var dist=absf(p.position.z-from.z)
  ck(grounded==117 and walls==0 and dist>7.3,"actual unchanged native controller sidewalk walk")
  runs.append({"ticks":117,"grounded":grounded,"wall_hits":walls,"distance_m":dist})
  p.free();await physics_frame
 var o={"engine":Engine.get_version_info().string,"pass_count":good,"failures":errors,"actual_native_family":result,"stock_mixed_source_seats":source_seats,"source_gap_range_mm":[surface_min,surface_max],"native_grade_samples":native_seats,"actual_mixed_tier_face_joins":seams,"max_join_gap_m":seam_max,"player_collision_rays":barrier_rays,"unchanged_actual_controller_walks":runs,"scope":"Actual native generated editable procedural draft meshes, closed geometry, full existing authored PBR, stock receiver/physical openings and static fictional prop proxy seat. No visual acceptance, lightmap UV2, static export, GPU/performance, or real-world protective function."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print("FAMILY_DRAFT_ACTUAL ",good," ",errors," actual source ",source_seats," mixed joins ",seams)
 quit(int(not errors.is_empty()))
func _initialize()->void:call_deferred("run")
