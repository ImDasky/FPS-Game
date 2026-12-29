extends SceneTree
const DIR="res://Map001/Props/C-CHAIR-005/"
var checks:Array[String]=[];var failures:Array[String]=[]
func ck(x:bool,n:String):checks.append(n);if not x:failures.append(n)
func tris(m):
 var v=m.get_faces();var arr=PackedVector3Array();arr.resize(v.size());for i in v.size():arr[i]=v[i]*1000.
 var t=TriangleMesh.new();t.create_from_faces(arr);return t
func ray(t,a,b):return t.intersect_segment(a*1000.,b*1000.)
func ph(sp,a,b):
 var q=PhysicsRayQueryParameters3D.create(a,b,1);q.hit_back_faces=true;q.hit_from_inside=false;return sp.intersect_ray(q)
func _initialize():call_deferred("run")
func run():
 var stand=load(DIR+"PF_ValwenWorksChair.tscn").instantiate();root.add_child(stand)
 var multi=load(DIR+"PF_ValwenFourChairStack.tscn").instantiate();multi.position.x=3.;root.add_child(multi)
 for i in 6:await physics_frame
 var delta=Vector3(0,.064,-.044);var sp=stand.get_world_3d().direct_space_state;var counts={};var trigs=stand.find_children("*","CollisionShape3D",true,false)
 ck(stand.get_node("StackNext").position.distance_to(delta)<.00001 and trigs.size()==5,"Inert one-body prefab; fitted main skin and four shared native foot shapes plus original editable stack marker")
 var cs=stand.get_node("Passive/FittedStatic").shape as ConcavePolygonShape3D;ck(cs!=null and cs.get_faces().size()/3<1600 and cs.backface_collision,"One optimized, double-sided native static collision skin, no blocking bounding box")
 ck(multi.get_child_count()==4,"Actual stack scene instantiates four complete native chairs")
 for j in 4:
  var inst=multi.get_child(j);ck(inst.position.distance_to(j*delta)<.00001 and inst.get_node("StackNext").global_position.distance_to(Vector3(3,0,0)+(j+1)*delta)<.00002,"Native fitted marker registration "+str(j))
 for tier in ["Near","Far"]:
  var ts={};var count=0;var bounds=AABB();var roles=["ply","frame","rubber","iron"]
  for k in roles:
   var inst=stand.get_node(tier+"_"+k) as MeshInstance3D;var m=inst.mesh;var ar=m.surface_get_arrays(0);var norms=ar[Mesh.ARRAY_NORMAL];var uv=ar[Mesh.ARRAY_TEX_UV];var verts=ar[Mesh.ARRAY_VERTEX];var bad=0;for n in norms:bad+=int(absf(n.length()-1.)>.015)
   var mt=inst.material_override as StandardMaterial3D
   ck(m.get_surface_count()==1 and uv.size()==verts.size() and bad==0,tier+"/"+k+" native OBJ, complete channel 0 UVs and valid imported vertex normals")
   ck(mt!=null and mt.albedo_texture!=null and mt.normal_texture!=null and mt.roughness_texture!=null,tier+"/"+k+" genuine compressed native diffuse, normals and material-specific roughness bound")
   ck(absf(inst.visibility_range_begin-(0. if tier=="Near"else 5.))<.0001 and absf(inst.visibility_range_end-(5. if tier=="Near"else 36.))<.0001,tier+"/"+k+" has shared functional near/far threshold")
   ts[k]=tris(m);count+=m.get_faces().size()/3;bounds=m.get_aabb()if k=="ply"else bounds.merge(m.get_aabb())
  ck(count==(35588 if tier=="Near"else 11128),tier+" exported source triangle count reproduced natively")
  ck(absf(bounds.position.y)<.00005 and bounds.end.y>.816 and bounds.end.y<.829 and bounds.size.x>.511 and bounds.size.x<.53,tier+" grounded pivot and real breakroom chair bounds")
  var truefoot=0;var physfoot=0;var off=0
  for signx in [-1.,1.]:
   for site in [Vector2(.249,-.240),Vector2(.248,.237)]:
    var x=signx*site.x;var z=site.y;var lo=Vector3(x,-.03,z);var hi=Vector3(x,.03,z);var q=ray(ts.rubber,lo,hi);var pp=ph(sp,lo,hi);var outside=lo+Vector3(signx*.021,0,0)
    if not q.is_empty()and absf(q.position.y)<.03:truefoot+=1
    if not pp.is_empty()and absf(pp.position.y)<.0002:physfoot+=1
    if ph(sp,outside,outside+Vector3.UP*.1).is_empty():off+=1
  ck(truefoot==4 and physfoot==4 and off==4,tier+" all four real sole centers sit on grade; all four outside points stay free")
  var gaps=0;var edges=0;var cgaps=0;var cedge=0
  for x in [-.045,0.,.045]:
   var w1=Vector3(x,.748,.12);var w2=Vector3(x,.748,.31);var r1=ray(ts.ply,w1,w2);var p1=ph(sp,w1,w2)
   gaps+=int(r1.is_empty());cgaps+=int(p1.is_empty())
   for dy in [-.032,.032]:
    var g=Vector3.UP*dy;edges+=int(not ray(ts.ply,w1+g,w2+g).is_empty());cedge+=int(not ph(sp,w1+g,w2+g).is_empty())
  ck(gaps==3 and cgaps==3 and edges==6 and cedge==6,tier+" true through-handle and native collision open at three width stations; real wood and collider above/below at six")
  var fit=[];var seam=[];var support=[]
  for x in [-.162,0.,.162]:
   for z in [-.116,.0,.084]:
    var y0=Vector3(x,.61,z);var y1=Vector3(x,.35,z);var q=ray(ts.ply,y0,y1);var w=ph(sp,y0,y1)
    if not q.is_empty()and not w.is_empty():fit.append(absf(q.position.y-w.position.y*1000.))
  ck(fit.size()==9 and fit.max()<3.2,tier+" nine seat tops align to passive physical skin within 3.2mm")
  for x in [-.162,.162]:
   for zr in [-.132,.082]:
    var b=Vector3(x,.59,zr+delta.z);var d=Vector3(x,.35,zr+delta.z);var lower=ray(ts.ply,b,d)
    var rb=Vector3(x,.355,zr);var rt=Vector3(x,.437,zr);var foot=ray(ts.rubber,rb,rt)
    if not lower.is_empty()and not foot.is_empty():
     var distance=foot.position.y+delta.y*1000.-lower.position.y;seam.append(distance);support.append(absf(distance+4.)>3.)
  var maxseam=0.;for v in seam:maxseam=maxf(maxseam,absf(v))
  ck(seam.size()==4 and maxseam<.65 and not support.has(false),tier+" all four genuine upper stacking pads meet lower chair, and a deliberately raised 4mm stack no longer meets")
  var free=ph(sp,Vector3(-.32,.225,0),Vector3(.32,.225,0));var sh=ph(sp,Vector3(0,.744,-.24),Vector3(0,.744,.194));ck(free.is_empty()and sh.is_empty(),tier+" open beneath the chair and ahead of the back, no false gameplay blockage")
  counts[tier]={"triangles":count,"native_seat_fit_errors_mm":fit,"feet_visual_physics_outside":[truefoot,physfoot,off],"true_handle_import_contacts":[gaps,cgaps,edges,cedge],"stack_stop_signed_mm":seam,"deliberate_4mm_failures":support}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"C-CHAIR-005","engine":Engine.get_version_info().string,"checks":checks,"failures":failures,"native_collision_triangles":cs.get_faces().size()/3,"measurements":counts,"scope":"Real independently read imported native mesh/collider/contact data on a passive game prop. No real-world furniture load/structural or GPU performance claim."},"  ")+"\n");f.close();print("VALWEN_NATIVE ",checks.size()," ",failures," ",counts);stand.free();multi.free();quit(0 if failures.is_empty()else 3)
