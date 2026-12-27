extends SceneTree
var tests:Array[String]=[]
var errors:Array[String]=[]
func ok(a:bool,s:String):tests.append(s);if not a:errors.append(s)
func make_tri(a:PackedVector3Array,t:Transform3D)->TriangleMesh:
 var b=PackedVector3Array();b.resize(a.size())
 for i in range(a.size()):b[i]=t*a[i]*1000.
 var mesh=TriangleMesh.new();mesh.create_from_faces(b);return mesh
func average_pad_centres(ob:MeshInstance3D)->Array:
 var a=ob.mesh.surface_get_arrays(0);var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var unique={};var groups=[]
 for v in pp:
  var p=ob.global_transform*v
  if absf(p.y)>.000010:continue
  var k=Vector2i(roundi(p.x*1.e6),roundi(p.z*1.e6))
  if unique.has(k):continue
  unique[k]=true;var found=false
  for G in groups:
   if Vector2(G[0].x,G[0].z).distance_to(Vector2(p.x,p.z))<.055:G.append(p);found=true;break
  if not found:groups.append([p])
 var mid=[]
 for G in groups:
  var mn=Vector3(INF,INF,INF);var mx=-mn
  for p in G:mn=mn.min(p);mx=mx.max(p)
  mid.append((mn+mx)*.5)
 return mid
func supports(ob:MeshInstance3D,bays:Array,floor_tri:TriangleMesh,kind:String):
 var pts=average_pad_centres(ob);var native_foot=make_tri(ob.mesh.get_faces(),ob.global_transform);var rows=[];var hits=0;var misses=0;var wrong=0
 for p in pts:
  var gap=[];var joint_void=0;var rr=(.009 if kind=="bed" else .0049)
  for j in range(13):
   var off=Vector3.ZERO if j==0 else Vector3(rr*cos((j-1)*TAU/12.+.03),0,rr*sin((j-1)*TAU/12.+.03))
   var station=p+off;var sole=native_foot.intersect_segment(station*1000.-Vector3.UP*2.,station*1000.+Vector3.UP*2.)
   if sole.is_empty():continue
   var actual=null
   for bay in bays:
    var here=bay.global_transform.affine_inverse()*station
    if here.x<0 or here.x>2. or here.z<0 or here.z>2.:continue
    var hg=floor_tri.intersect_segment(Vector3(here.x*1000.,4,here.z*1000.),Vector3(here.x*1000.,-4,here.z*1000.))
    if not hg.is_empty():actual=hg.position.y;break
   if actual==null:joint_void+=1;continue
   var g=sole.position.y-float(actual);gap.append(g);hits+=1
   if g+6>4.5:wrong+=1
  gap.sort()
  var gi=[gap.min(),gap[gap.size()/2],gap.max()] if gap.size()>0 else []
  rows.append({"native_pad_center_m":[p.x,p.y,p.z],"genuine_wood_support_sites":gap.size(),"unbridged_boundary_samples":joint_void,"sole_minus_actual_wood_mm_minmedianmax":gi});misses+=joint_void
  ok(gap.size()>=7 and gi.size()==3 and maxf(absf(gi[0]),absf(gi[2]))<1.35,"actual sole remains supported on true surfaced boards, "+kind+" "+str(p))
 ok(wrong==hits and hits>20,"6mm physical wrong-float rejected at all observed "+kind+" contact stations")
 return {"pads":rows,"ray_hits":hits,"open_joint_samples":misses,"wrong_6mm_excluded":wrong}
func walk(ob:Node3D,beg:Vector3,sgn:float)->Dictionary:
 var c=CharacterBody3D.new();c.collision_layer=2;c.collision_mask=1;c.floor_snap_length=.055;c.safe_margin=.001;var sh=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.30;cap.height=1.76;sh.shape=cap;c.add_child(sh);ob.add_child(c);c.position=beg
 var ground=0;var wall=0;var ceiling=0;var lo=100.;var hi=-100.;var bodies={};var start=0.;var end=0.
 for i in range(121):
  await physics_frame
  c.velocity=Vector3(0,c.velocity.y-.23,sgn*1.03);c.move_and_slide()
  if i<6:continue
  if i==6:start=c.position.z
  if c.is_on_floor():ground+=1
  if c.is_on_wall():wall+=1
  if c.is_on_ceiling():ceiling+=1
  lo=minf(lo,c.position.y);hi=maxf(hi,c.position.y)
  for ix in range(c.get_slide_collision_count()):
   var obj=c.get_slide_collision(ix).get_collider()
   if obj:bodies[str(obj.get_path())]=true
  end=c.position.z
 var result={"observed_frames":115,"grounded_frames":ground,"wall_frames":wall,"ceiling_frames":ceiling,"actual_start_end_z_m":[start,end],"native_character_origin_y_minmax_m":[lo,hi],"touched_basement_tile_bodies":bodies.keys()};c.free();return result
func _initialize():call_deferred("run")
func run():
 var q=load("res://PF_Mere_ActualRowanFloor_Corner.tscn") as PackedScene
 if q==null:quit(5);return
 var o=q.instantiate();get_root().add_child(o)
 for j in range(3):await physics_frame
 var bays=o.get_node("Parquet").get_children();var set=o.get_node("Contents");var fit={};var contacts=0
 ok(bays.size()==4,"four actual 2m original editable parquet modules")
 for FL in ["Near","Far"]:
  var surf=bays[0].get_node(FL+"Parquet") as MeshInstance3D;var polygon=make_tri(surf.mesh.get_faces(),Transform3D.IDENTITY)
  ok(surf.mesh.get_faces().size()/3==(73508 if FL=="Near" else 13294),"exact original parquet mesh triangles "+FL)
  for lev in ["Near","Far"]:
   var bed=supports(set.get_node("Mere/"+lev+"_felt"),bays,polygon,"bed");var table=supports(set.get_node("Tressa/"+lev+"_rubber"),bays,polygon,"table")
   ok(bed.pads.size()==4 and table.pads.size()==3,"four physical bed feet and three physical table soles "+lev+"/"+FL)
   contacts+=bed.ray_hits+table.ray_hits;fit[lev+"/"+FL]={"bed":bed,"table":table}
 var result1=await walk(o,Vector3(-.02,.888,-.42),-1.);var result2=await walk(o,Vector3(-.02,.888,-2.47),1.)
 for a in [result1,result2]:
  ok(a.grounded_frames==115 and a.wall_frames==0 and a.ceiling_frames==0,"complete true grounded capsule passage on the parquet in either direction")
  ok(absf(a.actual_start_end_z_m[1]-a.actual_start_end_z_m[0])>1.8 and a.touched_basement_tile_bodies.size()==2,"actual character crosses the shared 2m bay junction")
 var ray=PhysicsRayQueryParameters3D.create(Vector3(-4,1.,-3),Vector3(-4,-1.,-3),1);ok(o.get_world_3d().direct_space_state.intersect_ray(ray).is_empty(),"outside the 4×4 native floor footprint is not presented as supported")
 var report={"scope":"Actual original wood surface triangles under physical furnishing soles and real Godot character locomotion across a two-bay seam, in a detached four-bay furnished stage only. Not a complete map or performance/visual approval.","engine":Engine.get_version_info().string,"checks":tests,"failures":errors,"passed":errors.is_empty(),"surface_contacts":contacts,"floor_mesh_and_prop_lod_pairings":fit,"approaches":[result1,result2]};var path=OS.get_cmdline_user_args()[0];var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close();print("NATIVE_3PROP_FLOOR ",tests.size()," legitimate contacts ",contacts," failures ",errors);o.free();quit(0 if errors.is_empty() else 3)
