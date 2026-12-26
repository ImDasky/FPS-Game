@tool
extends RefCounted
## Calder: original nonfunctional game-art shell. +Y enters the ceiling.
## Editable section curves are metres, increasing around the axis. Forms are
## closed except that the annular reflector/trim have a genuinely open center.
const IVORY=preload("../../../03/K-PLASTIC-003/production/MAT_URB_MouldLayIvory_003.tres")
const POWDER=preload("MAT_URB_Calder_MatteInner_006.tres")
const OPTIC=preload("MAT_URB_Calder_Opal_006.tres")
const GASKET=preload("MAT_URB_Calder_RetainedSeat_006.tres")
const STAINLESS=preload("MAT_URB_Calder_BaffleLip_006.tres")
static var _cache:Dictionary={}
# Curves listed in local (radius,height) : lower visible face, outside return,
# seated back and inside return. The hidden outer wall seats beneath its rim.
static func rim(near:bool)->Array[Vector2]:
 if not near:return [Vector2(.0505,-.00465),Vector2(.0550,-.0057),Vector2(.0699,-.0050),Vector2(.07345,-.0024),Vector2(.07285,-.00058),Vector2(.0711,-.00048),Vector2(.07045,-.00155),Vector2(.0592,-.00155),Vector2(.0551,-.00120),Vector2(.05220,-.00120),Vector2(.05055,-.00212)]
 return [Vector2(.05040,-.00434),Vector2(.05052,-.00490),Vector2(.05124,-.00534),Vector2(.05370,-.00572),Vector2(.0554,-.00584),Vector2(.0628,-.00570),Vector2(.0678,-.00536),Vector2(.0699,-.0050),Vector2(.0717,-.00441),Vector2(.0728,-.00364),Vector2(.07334,-.00297),Vector2(.07353,-.00223),Vector2(.07342,-.00153),Vector2(.07312,-.00102),Vector2(.07255,-.00059),Vector2(.07168,-.00042),Vector2(.07112,-.00052),Vector2(.07082,-.00086),Vector2(.07064,-.00131),Vector2(.07042,-.00155),Vector2(.05920,-.00155),Vector2(.0586,-.00146),Vector2(.0551,-.00120),Vector2(.05220,-.00120),Vector2(.05145,-.00140),Vector2(.05062,-.00218),Vector2(.05036,-.00304)]
static func baffle(near:bool)->Array[Vector2]:
 # Each retreated circular ledge has its own undercut and returned, radiused lip.
 var pts:Array[Vector2]=[Vector2(.04505,-.00366),Vector2(.04724,-.00348),Vector2(.04752,-.00215),Vector2(.04764,-.00100),Vector2(.0497,-.00112),Vector2(.0523,-.00116),Vector2(.0532,-.00116),Vector2(.0544,-.00084),Vector2(.05502,.00045),Vector2(.0554,.0065),Vector2(.0554,.057),Vector2(.05465,.0612),Vector2(.05195,.0630),Vector2(.0290,.0630),Vector2(.0244,.0555),Vector2(.02452,.0505),Vector2(.02472,.04935),Vector2(.02518,.04923),Vector2(.02672,.04923),Vector2(.02749,.04863),Vector2(.02755,.0461),Vector2(.02731,.04435)]
 if not near:
  var lean:Array[Vector2]=[]
  for q in [0,1,3,6,8,9,10,12,13,14,16,18,19,21]:lean.append(pts[q])
  pts=lean
 for i in range(4,-1,-1 if near else -2):
  var rr:=.0436-.00325*i;var yy:=.00055+.00824*i
  if near:pts.append(Vector2(rr+.00052,yy+.0058))
  pts.append(Vector2(rr+.00036,yy+.0025));pts.append(Vector2(rr-.00039,yy+.00135))
  if near:pts.append(Vector2(rr-.00048,yy+.00063))
  pts.append(Vector2(rr+.00011,yy+.00015))
 pts.append(Vector2(.04472,-.00266));pts.append(Vector2(.04488,-.00337));return pts
static func seat(near:bool)->Array[Vector2]:
 if not near:return [Vector2(.0608,-.00155),Vector2(.0688,-.00155),Vector2(.06930,-.00075),Vector2(.0689,0),Vector2(.0609,0),Vector2(.06052,-.00050)]
 return [Vector2(.0608,-.00155),Vector2(.06872,-.00155),Vector2(.06902,-.00145),Vector2(.06922,-.00121),Vector2(.06935,-.00083),Vector2(.06931,-.00044),Vector2(.06914,-.00016),Vector2(.06886,0),Vector2(.06091,0),Vector2(.06060,-.00017),Vector2(.06038,-.00053),Vector2(.06038,-.00114)]
static func lens(near:bool)->Array[Vector2]:
 # Gently crowning face with four real internal-age optical rings. The center
 # is closed by a proper axis fan. No alpha disc pretending to plug the bore.
 var profile:Array[Vector2]=[Vector2(0,.0418)]
 if near:
  for i in range(1,25):
   var r:=.0258*i/24.;var s:=r/.0258;var base:=.0418+.00372*s*s
   var ring:=.00020*pow(.5+.5*cos(TAU*(s*.98)*4.),3.)*smoothstep(.16,.34,s)*(1.-smoothstep(.80,.97,s))
   profile.append(Vector2(r,base-ring))
 else:
  for i in range(1,7):
   var s:=float(i)/6.;profile.append(Vector2(.0258*s,.0418+.00372*s*s))
 profile.append(Vector2(.02634,.0460));profile.append(Vector2(.02672,.0469));profile.append(Vector2(.02652,.0481));profile.append(Vector2(.0247,.0490));profile.append(Vector2(0,.0500));return profile
static func bright_lip(near:bool)->Array[Vector2]:
 if not near:return [Vector2(.04832,-.00349),Vector2(.04846,-.00464),Vector2(.04924,-.00482),Vector2(.04948,-.00350)]
 return [Vector2(.04828,-.00371),Vector2(.04833,-.00420),Vector2(.04853,-.00459),Vector2(.04891,-.00483),Vector2(.04924,-.00481),Vector2(.04951,-.00446),Vector2(.04961,-.00399),Vector2(.04940,-.00340),Vector2(.04881,-.00320),Vector2(.04843,-.00338)]
static func _emit(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,ns:Array,uv:Array,desired:Vector3)->void:
 var ar:=(b-a).cross(c-a)
 if ar.length_squared()<1.e-22:return
 var pp:Array=[a,b,c];var order:Array=[0,2,1] if ar.dot(desired)>0 else [0,1,2]
 for j:int in order:
  st.set_normal(ns[j]);st.set_uv(uv[j]);st.add_vertex(pp[j])
static func _basis(r:float,y:float,theta:float)->Vector3:return Vector3(r*cos(theta),y,r*sin(theta))
static func _nr(t:float,rz:Vector2)->Vector3:return Vector3(cos(t)*rz.x,rz.y,sin(t)*rz.x).normalized()
static func _surf(dst:ArrayMesh,profile:Array[Vector2],n:int,mat:Material,sname:String,metric:float)->void:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(mat);var L:=profile.size();var area:=0.;var sdist:=PackedFloat32Array();sdist.append(0)
 for i in L:
  var j:=(i+1)%L;area+=profile[i].cross(profile[j]);sdist.append(sdist[-1]+profile[i].distance_to(profile[j]))
 var face_norm:Array[Vector2]=[];var sgn:=signf(area)
 for i in L:
  var q:Vector2=profile[(i+1)%L]-profile[i];face_norm.append(Vector2(q.y,-q.x).normalized()*sgn)
 for i in L:
  var j:=(i+1)%L;var pa:=profile[i];var pb:=profile[j]
  var na:=face_norm[i];var nb:=face_norm[i];var prev:=face_norm[(i+L-1)%L];var next:=face_norm[j]
  # Smooth inside a genuinely rolled return, keep angular recess corners crisp.
  if na.dot(prev)>.80:na=(na+prev).normalized()
  if nb.dot(next)>.80:nb=(nb+next).normalized()
  for k in n:
   var t0:=float(k)*TAU/n;var t1:=float(k+1)*TAU/n;var tm:=(t0+t1)*.5
   var a:=_basis(pa.x,pa.y,t0);var b:=_basis(pa.x,pa.y,t1);var c:=_basis(pb.x,pb.y,t1);var d:=_basis(pb.x,pb.y,t0)
   var dnorm:=_nr(tm,face_norm[i]);var an:=_nr(t0,na);var bn:=_nr(t1,na);var cn:=_nr(t1,nb);var dn:=_nr(t0,nb)
   # The axis closure is analytical: never make a hole or average radial normals on the pole.
   if pa.x==0.:an=Vector3(0.,signf(face_norm[i].y),0.);bn=an
   if pb.x==0.:dn=Vector3(0.,signf(face_norm[i].y),0.);cn=dn
   var r0:=maxf(.0001,pa.x);var r1:=maxf(.0001,pb.x)
   var uv0:=Vector2(t0*r0,sdist[i])/metric;var uv1:=Vector2(t1*r0,sdist[i])/metric;var uv2:=Vector2(t1*r1,sdist[i+1])/metric;var uv3:=Vector2(t0*r1,sdist[i+1])/metric
   _emit(st,a,b,c,[an,bn,cn],[uv0,uv1,uv2],dnorm);_emit(st,a,c,d,[an,cn,dn],[uv0,uv2,uv3],dnorm)
 st.index();st.commit(dst);dst.surface_set_name(dst.get_surface_count()-1,sname)
static func create(near:bool)->ArrayMesh:
 if _cache.has(near):return _cache[near]
 var dst:=ArrayMesh.new();var n:=56 if near else 24
 _surf(dst,rim(near),n,IVORY,"01_MouldedIvoryReturn",1.)
 _surf(dst,baffle(near),40 if near else 20,POWDER,"02_DeepFoldedBaffle",.064)
 _surf(dst,seat(near),28 if near else 16,GASKET,"03_CompressedSealSeat",1.)
 _surf(dst,lens(near),36 if near else 16,OPTIC,"04_CrownedRecessedOpal",1.)
 _surf(dst,bright_lip(near),40 if near else 24,STAINLESS,"05_BurnishedMouthLine",1.)
 dst.resource_name="Calder original near" if near else "Calder original far";_cache[near]=dst;return dst
