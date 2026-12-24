@tool
extends PrimitiveMesh
## A-INT-003 original modular wall, 2×3×0.15m. +Z faces service room.
## Finished wall isn't a single flat plane; open sockets disclose the real leaves.
@export_enum("Front board and formed lip","Rear board","Niche lining","Recess back","Cast sill","End channels") var part:int=0:
 set(value):part=value;request_update()
@export var distant:bool=false:
 set(value):distant=value;request_update()
@export var scan_phase:=Vector2.ZERO:
 set(value):scan_phase=value;request_update()
const CX=1.04
const CY=1.47
const W=.63
const H=.36
const R=.024
const PITCH=2.
func _v(st:SurfaceTool,p:Vector3,n:Vector3,uv:Vector2)->void:
 st.set_normal(n);st.set_uv(uv+scan_phase);st.add_vertex(p)
func _tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,aa:Vector2,bb:Vector2,cc:Vector2,normal:Vector3)->void:
 if (c-a).cross(b-a).dot(normal)>0:
  _v(st,a,normal,aa);_v(st,b,normal,bb);_v(st,c,normal,cc)
 else:
  _v(st,a,normal,aa);_v(st,c,normal,cc);_v(st,b,normal,bb)
func _angles()->PackedFloat32Array:
 var dd={};var n:=3 if distant else 8
 # Include all exact modular outer corners AND dense radius samples at real corners
 # of the aperture, so outer joins are square and rounded returns don't polygonize.
 for sx in [-1.,1.]:
  for sy in [-1.,1.]:
   var cw:float=(2.-CX) if sx>0 else CX;var ch:float=(3.-CY) if sy>0 else CY
   dd[roundi(fposmod(atan2(sy*ch,sx*cw),TAU)*1.e6)]=fposmod(atan2(sy*ch,sx*cw),TAU)
   for i in range(n+1):
    var t:float=float(i)/n*PI*.5;var px:float=sx*(W-R+R*cos(t));var py:float=sy*(H-R+R*sin(t));var theta:=fposmod(atan2(py,px),TAU)
    dd[roundi(theta*1.e6)]=theta
 # Cardinal directions anchor the middle of the horizontal/vertical spans.
 for t0 in [0.,PI*.5,PI,PI*1.5]:dd[roundi(t0*1.e6)]=t0
 var ang:=PackedFloat32Array(dd.values());ang.sort()
 # Our developed chart's unavoidable perimeter seam belongs beneath the sill, not at the middle of the visible right-hand reveal.
 var cut:=0
 for i in ang.size():
  if absf(ang[i]-1.5*PI)<.00001:cut=i;break
 var z:=PackedFloat32Array()
 for i in ang.size():z.append(ang[(i+cut)%ang.size()])
 return z
func _ring_pt(a:float,w:float,h:float,rad:float,z:float)->Vector3:
 var x:=cos(a);var y:=sin(a);var ax:=absf(x);var ay:=absf(y)
 if w<0:
  w=2.-CX if x>=0 else CX;h=3.-CY if y>=0 else CY
 var d:=minf(w/maxf(.00000001,ax),h/maxf(.00000001,ay))
 if rad>.000001 and d*ax>w-rad and d*ay>h-rad:
  var cc:=Vector2(w-rad,h-rad);var unit:=Vector2(ax,ay);var dot:=cc.dot(unit);d=dot+sqrt(maxf(0.,dot*dot-cc.length_squared()+rad*rad))
 var p:=Vector3(CX+d*x,CY+d*y,z)
 if rad==0:
  if absf(p.x)<.000003:p.x=0
  if absf(p.x-2.)<.000003:p.x=2.
  if absf(p.y)<.000003:p.y=0
  if absf(p.y-3.)<.000003:p.y=3.
 return p
func _crossrings(st:SurfaceTool,desc:Array,ang:PackedFloat32Array,closed:bool,fill_end:bool=false)->void:
 # X/Y half spans, Z radius, W depth; (-1,-1,0,z) is asymmetric outer rectangle.
 var rows:Array=[];var lengths:Array=[];var dev:=PackedFloat32Array([0.]);var n:=ang.size()
 for i in range(desc.size()):
  var q:Vector4=desc[i];var rr:=PackedVector3Array();var ll:=PackedFloat32Array([0.])
  for aa in ang:rr.append(_ring_pt(aa,q.x,q.y,q.z,q.w))
  for j in range(n):ll.append(ll[-1]+rr[j].distance_to(rr[(j+1)%n]))
  rows.append(rr);lengths.append(ll)
  if i>0:
   var prev:Vector4=desc[i-1];dev.append(dev[-1]+Vector2(q.x-prev.x,q.w-prev.w).length())
 var nominal:=PackedVector2Array();var ref_cum:=PackedFloat32Array([0.]);var chart_axes:=PackedVector2Array()
 for angle0 in ang:
  var ref:=_ring_pt(angle0,W,H,R,0);nominal.append(Vector2(ref.x,ref.y))
 for j in n:
  ref_cum.append(ref_cum[-1]+nominal[j].distance_to(nominal[(j+1)%n]))
  var aa:Vector2=(nominal[j]-nominal[posmod(j-1,n)]).normalized();var bb:Vector2=(nominal[(j+1)%n]-nominal[j]).normalized();chart_axes.append((aa+bb).normalized())
 var ff:Array=[];var m:=rows.size() if closed else rows.size()-1
 for i in range(m):
  var h0:=(i+1)%rows.size();var ns:=PackedVector3Array()
  for j in range(n):
   var k:=(j+1)%n;var a:Vector3=rows[i][j];var b:Vector3=rows[i][k];var c:Vector3=rows[h0][k];var d:Vector3=rows[h0][j]
   ns.append(((b-a).cross(d-a)+(c-b).cross(d-b)).normalized())
  ff.append(ns)
 for i in range(m):
  var h0:=(i+1)%rows.size()
  for j in range(n):
   var k:=(j+1)%n;var face:Vector3=ff[i][j];var iids:=[i,h0,i,i,h0,h0];var jids:=[j,k,k,j,j,k]
   for l in range(6):
    var ri:int=iids[l];var cj:int=jids[l];var p:Vector3=rows[ri][cj];var nr:=Vector3.ZERO
    for ri0 in [ri-1,ri]:
     var rj:int=posmod(ri0,m) if closed else ri0
     if rj<0 or rj>=m:continue
     for ci in [posmod(cj-1,n),cj]:
      var nn:Vector3=ff[rj][ci];if nn.dot(face)>.871:nr+=nn
    var uv:=Vector2((lengths[ri][n] if j==n-1 and cj==0 else lengths[ri][cj]),dev[ri])/PITCH+Vector2(.071,.233)
    if part in [0,2]:
     var u:float=ref_cum[n] if j==n-1 and cj==0 else ref_cum[cj]
     u+=(Vector2(p.x,p.y)-nominal[cj]).dot(chart_axes[cj])
     uv.x=u/PITCH+.071
    if absf(face.z)>.925:uv=Vector2(p.x,-p.y)/PITCH+Vector2(.287,.173)
    if part==0 and desc[i].x<0. and desc[h0].x<0.:
     # Side socket thickness, separate true metric chart.
     uv=Vector2((p.y if absf(face.x)>.5 else p.x),p.z)/PITCH+Vector2(.33,.61)
    _v(st,p,nr.normalized(),uv)
 if fill_end:
  for end in [false,true]:
   var j:=rows.size()-1 if end else 0;var nz:=Vector3.BACK if end else Vector3.FORWARD;var cc:=Vector3(CX,CY,desc[j].w)
   for i in range(n):
    var a:Vector3=rows[j][i];var b:Vector3=rows[j][(i+1)%n];_tri(st,cc,a,b,Vector2(cc.x,-cc.y)/PITCH,Vector2(a.x,-a.y)/PITCH,Vector2(b.x,-b.y)/PITCH,nz)
func _sill(st:SurfaceTool)->void:
 # (projection, height-1.11m). Return nose has actual cast convexity and a short
 # bottom reveal. The thinner land is inside the lining, not a speculative block.
 var shape:=PackedVector2Array([Vector2(.039,.000),Vector2(.151,.000),Vector2(.159,-.0015),Vector2(.165,-.0013),Vector2(.169,.000),Vector2(.172,.0028),Vector2(.173,.0065),Vector2(.173,.0165),Vector2(.1723,.0205),Vector2(.1708,.023),Vector2(.1683,.0248),Vector2(.164,.0256),Vector2(.148,.0259),Vector2(.044,.0273),Vector2(.04,.0266),Vector2(.039,.025)])
 if distant:
  var q:=PackedVector2Array();for idx in [0,1,3,5,6,7,9,11,13,15]:q.append(shape[idx])
  shape=q
 var xs:=PackedFloat32Array([.409,.410,.412,.63,1.46,1.668,1.67,1.671]);if distant:xs=PackedFloat32Array([.409,.412,1.668,1.671])
 var rs=[];var ls:=PackedFloat32Array([0.]);var n:=shape.size()
 for i in n:ls.append(ls[-1]+shape[i].distance_to(shape[(i+1)%n]))
 for x in xs:
  var row:=PackedVector3Array();var ed:=minf(x-.409,1.671-x);var factor:=clampf(ed/.003,0,1)
  for a in shape:row.append(Vector3(x,1.123+(a.y-.013)*lerpf(.86,1.,factor),.106+(a.x-.106)*lerpf(.977,1.,factor)))
  rs.append(row)
 var ff=[]
 for i in xs.size()-1:
  var fs:=PackedVector3Array()
  for j in n:
   var k:=(j+1)%n;var a:Vector3=rs[i][j];var b:Vector3=rs[i+1][j];var c:Vector3=rs[i+1][k];var d:Vector3=rs[i][k]
   fs.append(((b-a).cross(c-a)+(c-a).cross(d-a)).normalized())
  ff.append(fs)
 for i in xs.size()-1:
  for j in n:
   var k:=(j+1)%n;var nr:Vector3=ff[i][j];var aa:=[i,i+1,i+1,i,i,i+1];var bb:=[j,k,j,j,k,k]
   for h in 6:
    var x0:int=aa[h];var y0:int=bb[h];var pp:Vector3=rs[x0][y0];var nn:=Vector3.ZERO
    for x in [x0-1,x0]:
     if x<0 or x>=ff.size():continue
     for y in [posmod(y0-1,n),y0]:
      var tr:Vector3=ff[x][y];if tr.dot(nr)>.85:nn+=tr
    var uv:=Vector2(pp.x,(ls[n] if j==n-1 and y0==0 else ls[y0]))/1.4 + Vector2(.18,.169)
    if absf(nr.y)>.87:uv=Vector2(pp.x,-pp.z)/1.4+Vector2(.18,.68)
    _v(st,pp,nn.normalized(),uv)
 var ix:=Geometry2D.triangulate_polygon(shape)
 for end in [false,true]:
  var rr:int=rs.size()-1 if end else 0;var nor:=Vector3.RIGHT if end else Vector3.LEFT
  for i in range(0,ix.size(),3):
   var a:Vector3=rs[rr][ix[i]];var b:Vector3=rs[rr][ix[i+1]];var c:Vector3=rs[rr][ix[i+2]];_tri(st,a,b,c,Vector2(a.z,-a.y)/1.4,Vector2(b.z,-b.y)/1.4,Vector2(c.z,-c.y)/1.4,nor)
func _stud(st:SurfaceTool,xbase:float,mirror:bool)->void:
 # Asset-local closed visible ends of two folded channels. No real load/service claim.
 var p=PackedVector2Array([Vector2(.006,.0132),Vector2(.043,.0132),Vector2(.043,.0202),Vector2(.0415,.0202),Vector2(.0415,.0147),Vector2(.0075,.0147),Vector2(.0075,.1304),Vector2(.0415,.1304),Vector2(.0415,.125),Vector2(.043,.125),Vector2(.043,.1319),Vector2(.006,.1319)])
 if mirror:
  for i in p.size():p[i]=Vector2(xbase-p[i].x,p[i].y)
 else:
  for i in p.size():p[i]=Vector2(xbase+p[i].x,p[i].y)
 var sides=[];for y in [0.,3.]:
  var rr:=PackedVector3Array();for pt in p:rr.append(Vector3(pt.x,y,pt.y))
  sides.append(rr)
 # Concave polygon cap triangulated by Godot, projected UVs real metres.
 var tri:=Geometry2D.triangulate_polygon(p)
 for end in [false,true]:
  var ri:int=1 if end else 0;var nn:=Vector3.UP if end else Vector3.DOWN
  for i in range(0,tri.size(),3):
   var a:Vector3=sides[ri][tri[i]];var b:Vector3=sides[ri][tri[i+1]];var c:Vector3=sides[ri][tri[i+2]];_tri(st,a,b,c,Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2(c.x,c.z),nn)
 var u:=0.
 for j in p.size():
  var k:=(j+1)%p.size();var a:Vector3=sides[0][j];var b:Vector3=sides[0][k];var c:Vector3=sides[1][k];var d:Vector3=sides[1][j];var q:Vector2=p[k]-p[j];var normal:=Vector3(q.y,0.,-q.x).normalized()*(1. if not mirror else -1.);var e:=u+q.length()
  _tri(st,a,b,c,Vector2(u,0),Vector2(e,0),Vector2(e,3),normal);_tri(st,a,c,d,Vector2(u,0),Vector2(e,3),Vector2(u,3),normal);u=e
func _create_mesh_array()->Array:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);var ang:=_angles()
 if part==0:
  var p=[Vector4(-1,-1,0,.150),Vector4(W+.004,H+.004,R+.004,.150),Vector4(W+.0023,H+.0023,R+.0023,.1495),Vector4(W+.001,H+.001,R+.001,.1485),Vector4(W+.00025,H+.00025,R+.00025,.1471),Vector4(W,H,R,.1454),Vector4(W,H,R,.132),Vector4(-1,-1,0,.132)]
  if distant:p=[p[0],p[1],p[3],p[5],p[6],p[7]]
  _crossrings(st,p,ang,true)
 elif part==1:
  var rectang:=PackedFloat32Array()
  for x0 in [0.,2.]:
   for y0 in [0.,3.]:rectang.append(fposmod(atan2(y0-CY,x0-CX),TAU))
  rectang.sort();_crossrings(st,[Vector4(-1,-1,0,0.),Vector4(-1,-1,0,.013)],rectang,false,true)
 elif part==2:
  var p=[Vector4(W,H,R,.132),Vector4(W,H,R,.128),Vector4(W-.0007,H-.0007,R,.055),Vector4(W-.001,H-.001,R,.050),Vector4(W-.0018,H-.0018,R-.0006,.0471),Vector4(W-.0037,H-.0037,R-.0014,.0444),Vector4(W-.006,H-.006,R-.002,.0423),Vector4(W+.009,H+.009,R+.009,.0423),Vector4(W+.009,H+.009,R+.009,.132)]
  if distant:p=[p[0],p[2],p[3],p[5],p[6],p[7],p[8]]
  _crossrings(st,p,ang,true)
 elif part==3:_crossrings(st,[Vector4(W+.006,H+.006,R+.006,.033),Vector4(W+.006,H+.006,R+.006,.0423)],ang,false,true)
 elif part==4:_sill(st)
 else:_stud(st,0,false);_stud(st,2,true)
 st.generate_tangents();st.index();return st.commit_to_arrays()
