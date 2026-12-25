@tool
extends PrimitiveMesh
## Original four-sided recessed Map001 picture frame. Geometry constructed in metres.
@export_enum('Bottom rail','Right rail','Head rail','Left rail','Two face aprons','Removable glass beads') var part:=0:
 set(val):part=val;request_update()
@export var distant:=false:
 set(val):distant=val;request_update()
const W=1.248
const H=1.224
const TILE=.064
const EZ=Vector3(0,0,1)
const T=[Vector3.RIGHT,Vector3.UP,Vector3.LEFT,Vector3.DOWN]
const R=[Vector3.UP,Vector3.LEFT,Vector3.DOWN,Vector3.RIGHT]
func _emit(st:SurfaceTool,p:Vector3,n:Vector3,uv:Vector2)->void:
 st.set_normal(n);st.set_uv(uv);st.add_vertex(p)
func _tri(st:SurfaceTool,p:Array,n:Array,u:Array)->void:
 var nn:Vector3=(n[0]+n[1]+n[2]).normalized()
 var ix=[0,1,2] if (p[2]-p[0]).cross(p[1]-p[0]).dot(nn)>0 else [0,2,1]
 for i in ix:_emit(st,p[i],n[i],u[i])
func _v2(x:Array)->PackedVector2Array:
 var r:=PackedVector2Array();for i in x:r.append(Vector2(i[0]*.001,i[1]*.001))
 return r
func _profile(k:int)->PackedVector2Array:
 # d positive toward clear aperture; z positive toward exterior. Bare slot floor d33
 # Twin open-backed returned roll cavities on the concealed d2 mounting face, not a solid bar.
 # over z62.3..77.7mm. Finite seal contact faces at z66 / 74mm are kept straight.
 match k:
  0:return _v2([[2,28],[28,28],[34,29.5],[36,32],[36,37.2],[45,37.2],[49.5,39.2],[51.2,42.2],[51.2,55.7],[49.8,58.4],[46,60.2],[41.5,60.2],[41.5,62.3],[33,62.3],[33,77.7],[41.5,77.7],[41.5,79.8],[45.8,79.8],[50.2,82.2],[51.3,85],[51.3,91.6],[49.8,94.8],[44,98.8],[38,100.5],[8.2,100.5],[2,98.8],[2,96.2],[28.2,96.2],[29.3,95.2],[29.3,66.7],[28.5,65.4],[2,65.4],[2,61.7],[28.5,61.7],[29.3,60.8],[29.3,33.0],[28.3,32.1],[2,32.1]])
  1:return _v2([[2,99.05],[7.65,99.05],[10.8,101.05],[10.8,107.8],[9.9,109.2],[6.7,110.8],[6.7,144.40],[5.8,147.9],[3.2,150.0],[-15.8,150.0],[-17.8,150.8],[-18.4,152.2],[-18.4,153.5],[-17.1,154.2],[2.1,154.2],[6.6,151.75],[9.5,148.9],[10.4,145.2],[10.4,113.0],[13.1,111.7],[14.4,110.2],[14.4,105.7],[12.5,102.3],[9.1,100.5],[2,100.5]])
  2:return _v2([[2,28],[9.2,28],[12.8,26.7],[14.6,24.1],[14.6,20.7],[11.2,18.7],[9,17.6],[9,3.3],[6.9,0.4],[3.2,-2.0],[-13.3,-2.0],[-14.1,-1.25],[-14.1,-0.40],[-13.2,0.0],[2.8,0.0],[5.8,1.85],[6.4,3.4],[6.4,20.6],[7.3,21.7],[10.8,23.6],[10.8,24.3],[9.1,26.0],[2,26.55]])
  3:return _v2([[33.6,62.0],[40.9,62.0],[41.5,61.0],[42.1,60.15],[44.4,60.15],[46.5,61.2],[48.7,62.6],[51.5,63.55],[52.35,64.65],[52.35,65.45],[51.6,66.0],[49.4,66.0],[46.55,65.15],[43.9,64.8],[41.6,65.55],[39.9,65.55],[38.85,64.15],[35.1,64.15],[33.6,63.35]])
  _:
   var mirrored:=_profile(3)
   for i in mirrored.size():mirrored[i].y=.14-mirrored[i].y
   return mirrored
 return PackedVector2Array()
func _round(poly:PackedVector2Array,k:int)->PackedVector2Array:
 if distant:return poly
 var a:=PackedVector2Array();var rr:float=[.0014,.00064,.00046,.00021,.00021][k]
 for i in poly.size():
  var x:=poly[i];var p:=poly[posmod(i-1,poly.size())];var q:=poly[(i+1)%poly.size()]
  var r:=minf(rr,minf(x.distance_to(p),x.distance_to(q))*.29)
  var s:=x+x.direction_to(p)*r;var e:=x+x.direction_to(q)*r
  var div:=1 if distant else 4 if k==0 else 3
  for j in range(div+1):
   var t:=float(j)/div;a.append(s.lerp(x,t).lerp(x.lerp(e,t),t))
 return a
func _corner(i:int,d:float,z:float)->Vector3:
 match posmod(i,4):
  0:return Vector3(d,d,z)
  1:return Vector3(W-d,d,z)
  2:return Vector3(W-d,H-d,z)
 return Vector3(d,H-d,z)
static var _cap_cache:Dictionary={}
func _triqu(a:Vector2,b:Vector2,c:Vector2)->float:
 return absf((b-a).cross(c-a))/maxf(1.e-16,(b-a).length_squared()+(c-b).length_squared()+(a-c).length_squared())
func _cap_ids(poly:PackedVector2Array)->PackedInt32Array:
 # Constrained local Delaunay-like improvement in the actual 45-degree end plane.
 # Only strictly convex interior diagonal pairs can flip; existing boundary never moves.
 var key:='small' if distant else 'near'
 if _cap_cache.has(key):return _cap_cache[key]
 var mm:=PackedVector2Array();for pp in poly:mm.append(pp*1000.)
 var old=Geometry2D.triangulate_polygon(mm);var tr:Array=[];var vv:=PackedVector2Array()
 for p in poly:vv.append(Vector2(p.x*sqrt(2.),p.y))
 for j in range(0,old.size(),3):tr.append([old[j],old[j+1],old[j+2]])
 for passid in 32:
  var es={};var touch={};var flipped:=0
  for j in tr.size():
   for k in 3:
    var x:int=tr[j][k];var y:int=tr[j][(k+1)%3];var pair:=Vector2i(mini(x,y),maxi(x,y))
    if not es.has(pair):es[pair]=[]
    es[pair].append([j,tr[j][(k+2)%3]])
  for pair in es:
   var e:Array=es[pair];if e.size()!=2:continue
   var i:int=e[0][0];var j:int=e[1][0];if touch.has(i) or touch.has(j):continue
   var u:int=pair.x;var v:int=pair.y;var c:int=e[0][1];var d:int=e[1][1]
   var uv:=vv[v]-vv[u];var cd:=vv[d]-vv[c]
   if uv.cross(vv[c]-vv[u])*uv.cross(vv[d]-vv[u])>=-1.e-19 or cd.cross(vv[u]-vv[c])*cd.cross(vv[v]-vv[c])>=-1.e-19:continue
   var oldq:=minf(_triqu(vv[u],vv[v],vv[c]),_triqu(vv[u],vv[v],vv[d]))
   var nextq:=minf(_triqu(vv[c],vv[d],vv[u]),_triqu(vv[c],vv[d],vv[v]))
   if nextq<=oldq*1.00001+.000000001:continue
   tr[i]=[c,d,u];tr[j]=[d,c,v];touch[i]=true;touch[j]=true;flipped+=1
  if flipped==0:break
 var result:=PackedInt32Array();for tri in tr:for ix in tri:result.append(ix)
 _cap_cache[key]=result;return result
func _form(st:SurfaceTool,poly:PackedVector2Array,k:int,edges:Array,cap:bool)->void:
 var n:=poly.size();var sg:=0.;var lens:=PackedFloat32Array([0.])
 for j in n:
  sg+=poly[j].cross(poly[(j+1)%n]);lens.append(lens[-1]+poly[j].distance_to(poly[(j+1)%n]))
 sg=signf(sg);var ns:=PackedVector2Array()
 for j in n:
  var d:Vector2=poly[(j+1)%n]-poly[j];ns.append(sg*Vector2(d.y,-d.x).normalized())
 for ev in edges:
  var e:int=ev;var ta:Vector3=T[e];var ra:Vector3=R[e]
  for j in n:
   var j2:=(j+1)%n;var s=[j,j2,j2,j];var who=[e,e,e+1,e+1];var pp=[];var nn=[];var uu=[]
   for h in 4:
    var z:int=s[h];var q:Vector2=poly[z];var pos:=_corner(who[h],q.x,q.y);var nr:Vector2=ns[j]
    var qi:int=posmod(j+(1 if z==j2 else -1),n)
    if ns[j].dot(ns[qi])>.77:nr=(nr+ns[qi]).normalized()
    pp.append(pos);nn.append(ra*nr.x+EZ*nr.y)
    # Absolute local rail coordinate and physically developed profile length keep rolled
    # surfaces isotropic all the way to the mitre rather than shearing at the diagonal.
    var u:float=pos.dot(ta);var v:float=lens[n] if j==n-1 and z==0 else lens[z]
    var pitch:float=TILE if k<3 else .04;uu.append(Vector2(u,v)/pitch+Vector2(.37*e,.173*k))
   for ix in [[0,1,2],[0,2,3]]:_tri(st,[pp[ix[0]],pp[ix[1]],pp[ix[2]]],[nn[ix[0]],nn[ix[1]],nn[ix[2]]],[uu[ix[0]],uu[ix[1]],uu[ix[2]]])
  if cap:
   var it:=_cap_ids(poly)
   assert(it.size()==3*(n-2),'closed rail cross-section cap triangulation')
   for c in [0,1]:
    var end:int=e+c;var norm:Vector3=(ra+(ta if c==1 else -ta)).normalized()
    for f in range(0,it.size(),3):
     var pp=[];var uu=[]
     for h in 3:
      var q:Vector2=poly[it[f+h]];pp.append(_corner(end,q.x,q.y));uu.append(Vector2(q.x*sqrt(2.),q.y)/TILE)
     _tri(st,pp,[norm,norm,norm],uu)
func _create_mesh_array()->Array:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 if part<4:_form(st,_round(_profile(0),0),0,[part],true)
 elif part==4:
  for k in [1,2]:_form(st,_round(_profile(k),k),k,[0,1,2,3],false)
 else:
  for k in [3,4]:_form(st,_round(_profile(k),k),k,[0,1,2,3],false)
 st.generate_tangents();st.index();return st.commit_to_arrays()
