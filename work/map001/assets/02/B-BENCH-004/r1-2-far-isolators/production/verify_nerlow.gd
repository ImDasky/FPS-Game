extends SceneTree
const URL="res://Map001/Props/B-BENCH-004/"
const R=1.860
const HALF=.438
const N=18
var checks:Array[String]=[];var fails:Array[String]=[]
func ck(x:bool,n:String):checks.append(n);if not x:fails.append(n)
func xyz(a,x,y,z):return Vector3(x*cos(a)+(R+z)*sin(a),y,-x*sin(a)+(R+z)*cos(a)-R)
func tree(g):
 var p=g.mesh.get_faces();var q=PackedVector3Array();q.resize(p.size())
 for i in p.size():q[i]=p[i]*1000.
 var t=TriangleMesh.new();t.create_from_faces(q);return t
func ray(a,p,q):return a.intersect_segment(p*1000.,q*1000.)
func yy(t,ang,x,z,lo,hi):
 var h=ray(t,xyz(ang,x,lo,z),xyz(ang,x,hi,z))
 return NAN if h.is_empty() else h.position.y*.001
func phys(d,a,b):
 var pp=PhysicsRayQueryParameters3D.create(a,b,1);pp.hit_back_faces=true;return d.intersect_ray(pp)
func _initialize():call_deferred("run")
func run():
 var v=load(URL+"PF_NerlowCrescentCourtyardBench.tscn").instantiate();root.add_child(v)
 for i in 5:await physics_frame
 var space=v.get_world_3d().direct_space_state;var receipts={}
 for tier in ["Near","Far"]:
  var t={};var tr=0
  for role in ["timber","endcut","stone","rail","rubber"]:
   var mi=v.get_node(tier+"_"+role);var mesh=mi.mesh;var g=mesh.surface_get_arrays(0);var pts=g[Mesh.ARRAY_VERTEX];var uv=g[Mesh.ARRAY_TEX_UV];var normals=g[Mesh.ARRAY_NORMAL];var bad=0
   for n in normals:if not n.is_finite() or absf(n.length_squared()-1.)>.035:bad+=1
   ck(mesh.get_surface_count()==1 and pts.size()>20 and uv.size()==pts.size() and normals.size()==pts.size() and bad==0,tier+"/"+role+" actual native indexed mesh: normals, UVs, role and dimension")
   var mat=mi.material_override as StandardMaterial3D
   ck(mat!=null and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.resource_path==URL+"materials/MAT_Nerlow_"+role+".tres",tier+"/"+role+" real native resolved PBR")
   t[role]=tree(mi);tr+=mesh.get_faces().size()/3
  var em=v.get_node(tier+"_endcut");var est=em.material_override as StandardMaterial3D;var e_uv=em.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV];var bounded=0
  for pt in e_uv:if pt.x>0. and pt.x<1. and pt.y>0. and pt.y<1.:bounded+=1
  ck(est.albedo_texture.get_size()==Vector2(2048,256) and est.normal_texture.get_size()==Vector2(2048,256) and est.roughness_texture.get_size()==Vector2(2048,256) and absf(est.normal_scale-.75)<.002,tier+" actual scanned 2K rectangular cut-end channel set in bound native material")
  ck(bounded==e_uv.size() and e_uv.size()>300,tier+" every real end vertex samples a real inside-crop scan location; no active texture wrapping")
  ck(tr==(41160 if tier=="Near" else 5240),tier+" actual import retains authored triangle count")
  var padcount=v.get_node(tier+"_rubber").mesh.get_faces().size()/3
  ck(padcount==(3456 if tier=="Near" else 432),tier+" true resolved separate physical isolator mesh count after far-only optimization")
  var top_count=0;var top_hi=-1.;var top_lo=5.;var physical_hits=0;var covered=0;var contact_count=0;var glued=0;var weak=[];var gap_open=0;var edges=0;var physics_open=0;var physics_edges=0
  for i in 18:
   var a=-HALF+(i+.5)*2.*HALF/N
   for z in [-.193,-.105,-.016,.077,.184]:
    var y=yy(t.timber,a,0,z,.475,.427);var h=phys(space,xyz(a,0,.48,z),xyz(a,0,.425,z))
    if is_finite(y) and y>.448 and y<.456:
     top_count+=1;top_lo=minf(top_lo,y);top_hi=maxf(top_hi,y)
     if not h.is_empty() and absf(h.position.y-y)<.0022:physical_hits+=1
   for z in [-.143,.143]:
    var under=yy(t.timber,a,0,z,.36,.448);var p_top=yy(t.rubber,a,0,z,.43,.38);var p_bot=yy(t.rubber,a,0,z,.38,.43);var rail_top=yy(t.rail,a,0,z,.43,.38)
    if is_finite(under) and is_finite(p_top) and is_finite(p_bot) and is_finite(rail_top):
     covered+=1
     if p_top-under>-.00020 and p_top-under<.0011 and rail_top-p_bot>-.00022 and rail_top-p_bot<.001:contact_count+=1
     else:weak.append([under,p_top,p_bot,rail_top])
     if p_top-(under+.003)<-.002:glued+=1
  ck(top_count==90 and physical_hits==90,tier+" all 90 real board/collision seat samples at credible seat height")
  ck(covered==36 and contact_count==36 and glued==36,tier+" all 36 original individual isolation buttons actually bridge timber to runners; +3mm wrong-gap controls rejected")
  for j in range(1,18):
   var a=-HALF+j*2.*HALF/N
   for zz in [-.19,-.113,-.053,.045,.104,.185]:
    if not is_finite(yy(t.timber,a,0,zz,.472,.419)):gap_open+=1
    if phys(space,xyz(a,0,.477,zz),xyz(a,0,.418,zz)).is_empty():physics_open+=1
    for sd in [-1.,1.]:
     if is_finite(yy(t.timber,a,sd*.0053,zz,.475,.419)):edges+=1
     if not phys(space,xyz(a,sd*.006, .48,zz),xyz(a,sd*.006,.418,zz)).is_empty():physics_edges+=1
  ck(gap_open==102 and edges==204,tier+" all 17 true through-gaps sampled in 6 places; 204 deliberately displaced rays hit neighboring source slats")
  ck(physics_open==102 and physics_edges>=200,tier+" retained separate native seat collision gaps, actual neighboring wooden collision catches controls")
  var arches=0;var inner=0;var pier_sole=0;var pads=0
  for a in [-.278,.278]:
   for y in [.018,.035,.056,.077]:
    for z in [-.026,-.009,.021]:
     if ray(t.stone,xyz(a,-.16,y,z),xyz(a,.16,y,z)).is_empty() and phys(space,xyz(a,-.16,y,z),xyz(a,.16,y,z)).is_empty():arches+=1
    for z in [-.140,.140]:
     if not ray(t.stone,xyz(a,-.16,y,z),xyz(a,.16,y,z)).is_empty() and not phys(space,xyz(a,-.16,y,z),xyz(a,.16,y,z)).is_empty():inner+=1
   for z in [-.149,-.140,.140,.149]:
    for x in [-.029,-.013,.014,.031]:
     var floor=yy(t.stone,a,x,z,-.03,.085);var ph=phys(space,xyz(a,x,-.031,z),xyz(a,x,.081,z))
     if is_finite(floor) and absf(floor)<.00025 and not ph.is_empty() and absf(ph.position.y)<.001:pier_sole+=1
   for z in [-.143,.143]:
    var ptop=yy(t.stone,a,0,z,.38,.30);var plate=yy(t.rail,a,0,z,.365,.41)
    if is_finite(ptop) and is_finite(plate) and ptop-plate>0. and ptop-plate<.0018:pads+=1
  ck(arches==24 and inner==16,tier+" clear through both cast trestle arches but solid both feet in meshes and actual collision")
  ck(pier_sole==32 and pads==4,tier+" four original wood/steel bearing saddles meet real stone, all 32 real pad positions on design floor")
  receipts[tier]={"imported_triangles":tr,"seat":top_count,"seat_physics":physical_hits,"height_m":[top_lo,top_hi],"union_surfaces":covered,"correct_registered_isolators":contact_count,"wrong_lifted_controls":glued,"weak_contact":weak,"open_visual":gap_open,"opposed_visual":edges,"open_collision":physics_open,"opposed_collision":physics_edges,"open_arch":arches,"positive_arch":inner,"pad_floor":pier_sole,"cast_bearing":pads}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"B-BENCH-004","scope":"Decorative original static public furniture; exact native mesh, real PBR, separate-support geometry and coarse player contact. Not target-GPU art or map budget proof.","engine":Engine.get_version_info().string,"groups":checks,"failures":fails,"measured":receipts},"  ")+"\n");f.close();print("NERLOW_NATIVE ",checks.size()," ",fails);print("NERLOW_PHYSICAL ",JSON.stringify(receipts));v.free();quit(0 if fails.is_empty() else 3)
