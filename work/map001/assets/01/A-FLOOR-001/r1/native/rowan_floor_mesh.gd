@tool
extends PrimitiveMesh
## Rowan: original world-space finger geometry from its own registered licensed boards, no photo planes.
## Shared Resource: all floor modules can instance the same built mesh. No per-finger draw calls or nodes.
@export var authored_cuts:JSON:
 set(q):authored_cuts=q;request_update()
@export var far_tier:bool=false:
 set(q):far_tier=q;request_update()
var vv:=PackedVector3Array()
var nn:=PackedVector3Array()
var uu:=PackedVector2Array()
var tt:=PackedFloat32Array()
var u2:=PackedVector2Array()
var ii:=PackedInt32Array()
const CONTACT=-0.014
# Unit y transform sends every rectangle through the same metre-native registered orientation as its four PBR channels.
func basis(p:Dictionary,x:float,z:float)->Vector2:
 var off=p.square_xz_mm;return Vector2(float(off[0])*.001,float(off[1])*.001)+(Vector2(.5-z,x) if int(p.clockwise_quarter_turn)==1 else Vector2(x,z))
func top_y(p:Dictionary,s:float,t:float)->float:
 var h=p.surface_heights_mm;var x=clampf(s*4.,0,4.);var y=clampf(t*8.,0,8.);var a=mini(floori(x),3);var b=mini(floori(y),7)
 return .001*lerpf(lerpf(h[b][a],h[b][a+1],x-a),lerpf(h[b+1][a],h[b+1][a+1],x-a),y-b)
func shape(p:Dictionary,s:float,t:float,inset:float,dy:float,base:bool=false)->Vector3:
 var a=p.sawn_bounds_mm;var x0=float(a[0])*.001;var x1=float(a[1])*.001;var z0=float(a[2])*.001;var z1=float(a[3])*.001
 var x=lerpf(x0+inset,x1-inset,s);var z=lerpf(z0+inset,z1-inset,t)
 # Actual tiny corner breaks, propagated only within the first ~1–2mm of a squared stave end.
 var rad=.00027;var ex=(1.-clampf(minf(s,1.-s)*(x1-x0)/.0016,0.,1.));var ez=(1.-clampf(minf(t,1.-t)*(z1-z0)/.0016,0.,1.))
 x+=(1. if s<.5 else -1.)*rad*ex*ez;z+=(1. if t<.5 else -1.)*rad*ex*ez
 var plan=basis(p,x,z);return Vector3(plan.x,CONTACT if base else top_y(p,s,t)+dy,plan.y)
func uv(p:Dictionary,s:float,t:float)->Vector2:
 var b=p.scanned_box_px;return Vector2(lerpf(b[0],b[1],s)/2048.,lerpf(b[2],b[3],t)/2048.)
func surf_basis(p:Dictionary,s:float,t:float)->Array:
 var a=p.sawn_bounds_mm;var sx=(float(a[1])-float(a[0]))*.001;var sz=(float(a[3])-float(a[2]))*.001;var ax=clampf(s-.0125,0.,1.);var bx=clampf(s+.0125,0.,1.);var az=clampf(t-.0125,0.,1.);var bz=clampf(t+.0125,0.,1.)
 var dx=(top_y(p,bx,t)-top_y(p,ax,t))/(sx*(bx-ax));var dz=(top_y(p,s,bz)-top_y(p,s,az))/(sz*(bz-az))
 var u=Vector3(0,dx,1) if int(p.clockwise_quarter_turn)==1 else Vector3(1,dx,0);var v=Vector3(-1,dz,0) if int(p.clockwise_quarter_turn)==1 else Vector3(0,dz,1);return [v.cross(u).normalized(),u.normalized()]
func lightatlas(k:int,u:float,v:float)->Vector2:
 # >1px margin even at outer row: 20×20 actual islands for 391 unique staves. Each cell separates face, coating edge, bottom.
 return Vector2((float(k%20)+.036+.928*u)/20.,(float(floori(float(k)/20.))+.036+.928*v)/20.)
func vert(v:Vector3,n:Vector3,t:Vector3,hs:float,uv0:Vector2,light:Vector2)->int:
 var id=vv.size();vv.append(v);nn.append(n);var tx=(t-n*n.dot(t)).normalized();tt.append(tx.x);tt.append(tx.y);tt.append(tx.z);tt.append(hs);uu.append(uv0);u2.append(light);return id
func quad(a:int,b:int,c:int,d:int):
 ii.append(a);ii.append(b);ii.append(c);ii.append(a);ii.append(c);ii.append(d)
func make_one(p:Dictionary,k:int):
 var U=([0.,1.] if far_tier else [0.,.028,.5,.972,1.]);var V=([0.,.5,1.] if far_tier else [0.,.006,.25,.5,.75,.994,1.]);var nx=U.size();var ny=V.size();var geom:=PackedInt32Array();var border:Array=[]
 var a=p.sawn_bounds_mm;var ww=(float(a[1])-float(a[0]))*.001;var ll=(float(a[3])-float(a[2]))*.001
 for j in range(ny):
  for i in range(nx):
   var st=Vector2(U[i],V[j]);var tan=surf_basis(p,st.x,st.y)
   geom.append(vert(shape(p,st.x,st.y,.00081,0),tan[0],tan[1],-1,uv(p,st.x,st.y),lightatlas(k,.02+.96*st.x,.018+.59*st.y)))
 for j in range(ny-1):
  for i in range(nx-1):quad(geom[j*nx+i],geom[j*nx+i+1],geom[(j+1)*nx+i+1],geom[(j+1)*nx+i])
 for i in range(nx-1):border.append(Vector2(U[i],0))
 for j in range(ny-1):border.append(Vector2(1,V[j]))
 for i in range(nx-1,0,-1):border.append(Vector2(U[i],1))
 for j in range(ny-1,0,-1):border.append(Vector2(0,V[j]))
 var total=2*(ww+ll);var ar:=PackedFloat32Array([0.]);var ssum:float=0.
 for j in range(border.size()):
  var e:Vector2=border[(j+1)%border.size()]-border[j];ssum+=Vector2(ww*e.x,ll*e.y).length();ar.append(ssum/total)
 var rings:Array=[];var levels=([[.00081,0.,0.],[.00034,-.00052,.94],[.00034,0.,1.]] if far_tier else [[.00081,0.,0.],[.00052,-.00012,.45],[.00034,-.00057,.97],[.00034,0.,1.]])
 for level in range(levels.size()):
  var row:=PackedInt32Array();var spec=levels[level];var low=level==levels.size()-1
  for j in range(border.size()+1):
   var h=j%border.size();var st:Vector2=border[h];var localout=Vector2((-1. if st.x==0 else 1. if st.x==1 else 0.),(-1. if st.y==0 else 1. if st.y==1 else 0.)).normalized();var off=Vector2(-localout.y,localout.x) if int(p.clockwise_quarter_turn)==1 else localout;var tan=surf_basis(p,st.x,st.y);var normal=(tan[0] as Vector3).lerp(Vector3(off.x,0.,off.y),float(spec[2])).normalized()
   var tangent=Vector3(-off.y,0.,off.x) if absf(normal.dot(tan[1]))>.92 else tan[1] as Vector3
   # True secondary UV travel; short-edge joint faces are not stretched over the top or stacked with bottom.
   var at=ar[j] if j<border.size() else 1.;var n2=.67+.16*float(level)/(levels.size()-1)
   var unwind:float=(.008 if low else .00014*level)
   var uv0=uv(p,st.x,st.y)+Vector2(localout.x*unwind,localout.y*unwind)
   row.append(vert(shape(p,st.x,st.y,spec[0],spec[1],low),normal,tangent,-1.,uv0,lightatlas(k,.012+.976*at,n2)))
  rings.append(row)
 for row in range(rings.size()-1):
  for j in range(border.size()):quad(rings[row][j],rings[row+1][j],rings[row+1][j+1],rings[row][j+1])
 var btm:=PackedInt32Array()
 for s in border:
  var st:Vector2=s;btm.append(vert(shape(p,st.x,st.y,.00034,0,true),Vector3.DOWN,Vector3.RIGHT,1.,uv(p,st.x,st.y),lightatlas(k,.03+.94*st.x,.875+.106*st.y)))
 var c=vert(shape(p,.5,.5,.00034,0,true),Vector3.DOWN,Vector3.RIGHT,1.,uv(p,.5,.5),lightatlas(k,.5,.928))
 for j in range(border.size()):
  ii.append(c);ii.append(btm[(j+1)%border.size()]);ii.append(btm[j])
func _create_mesh_array()->Array:
 var out:Array=[];out.resize(Mesh.ARRAY_MAX)
 if authored_cuts==null:return out
 vv=PackedVector3Array();nn=PackedVector3Array();uu=PackedVector2Array();tt=PackedFloat32Array();u2=PackedVector2Array();ii=PackedInt32Array()
 var staves:Array=authored_cuts.data.staves
 for k in range(staves.size()):make_one(staves[k],k)
 out[Mesh.ARRAY_VERTEX]=vv;out[Mesh.ARRAY_NORMAL]=nn;out[Mesh.ARRAY_TEX_UV]=uu;out[Mesh.ARRAY_TEX_UV2]=u2;out[Mesh.ARRAY_TANGENT]=tt;out[Mesh.ARRAY_INDEX]=ii;return out
