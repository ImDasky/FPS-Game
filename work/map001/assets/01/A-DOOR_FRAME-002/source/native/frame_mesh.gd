@tool
extends PrimitiveMesh
## A-DOOR_FRAME-002: folded steel interior liner, decorative skin, +Y up, +Z forward face. Dimensions in m.
@export var distant:bool=false:
 set(v):distant=v;request_update()
@export var show_piece:int=-1:
 set(v):show_piece=v;request_update()
const W=1.248
const H=2.224
const SHEET=.0014
const TILE=.064
func centreline()->PackedVector2Array:
 # u inward from rough opening, z from rear partition face. Designed bend radii, not industrial tooling drawings.
 var c=PackedVector2Array([Vector2(-.030,-.0007),Vector2(-.036,-.0007),Vector2(-.036,-.0047),Vector2(-.014,-.0047),
 Vector2(-.011,-.0064),Vector2(-.006,-.0064),Vector2(-.003,-.0052),Vector2(.0035,-.0052),Vector2(.0070,-.0016),
 Vector2(.0070,.0505),Vector2(.0105,.0540),Vector2(.0208,.0540),Vector2(.0233,.0565),Vector2(.0233,.0700),
 Vector2(.0214,.0719),Vector2(.0100,.0719),Vector2(.0067,.0752),Vector2(.0067,.1450),Vector2(.004,.1485),
 Vector2(-.001,.1560),Vector2(-.005,.1600),Vector2(-.019,.1600),Vector2(-.0228,.1570),
 Vector2(-.046,.1570),Vector2(-.049,.1540),Vector2(-.049,.1507),Vector2(-.042,.1507)])
 var q:=PackedVector2Array([c[0]])
 for i in range(1,c.size()-1):
  var a:Vector2=c[i-1];var b:Vector2=c[i];var d:Vector2=c[i+1]
  var u:Vector2=(b-a).normalized();var v:Vector2=(d-b).normalized();var ang:=acos(clampf(u.dot(v),-1,1))
  if ang<.002:q.append(b);continue
  var r:float=.00085 if i<4 or i>=24 else .00165
  var off:float=minf(r*tan(ang*.5),minf(a.distance_to(b),d.distance_to(b))*.405)
  r=off/tan(ang*.5)
  var start:Vector2=b-u*off;var sgn:float=signf(u.cross(v));var ctr:Vector2=start+Vector2(-u.y,u.x)*sgn*r
  var n: int=1 if distant else maxi(2,ceili(ang/(PI/7.5)));var vec:Vector2=start-ctr
  for k in range(n+1):q.append(ctr+vec.rotated(sgn*ang*float(k)/n))
 q.append(c[-1]);return q
func section()->PackedVector2Array:
 # Actual 1.4mm sheet on both sides of the formed path. Keep all edge and back faces.
 var c:=centreline();var s:=PackedVector2Array();var t:=PackedVector2Array()
 for i in range(c.size()):
  var d0:Vector2=(c[i]-c[maxi(0,i-1)]).normalized()
  var d1:Vector2=(c[mini(i+1,c.size()-1)]-c[i]).normalized()
  if i==0:d0=d1
  if i==c.size()-1:d1=d0
  var n0:=Vector2(-d0.y,d0.x);var n1:=Vector2(-d1.y,d1.x);var n:Vector2=(n0+n1).normalized()
  var w:Vector2=n*SHEET*.5/maxf(.2,n.dot(n1))
  s.append(c[i]+w);t.append(c[i]-w)
 t.reverse();s.append_array(t);return s
func map_point(p:int,u:float,z:float,t:float)->Vector3:
 # Exact 45° depth-dependent mitres at three folded lengths. Narrow pressed edge breaks occur only next to mating plane.
 var cep:float
 if p==1:
  var xx:float=lerpf(u,W-u,t);cep=minf(xx-u,(W-u)-xx)
  if not distant and z>.1513:z-=.00034*clampf(1.-cep/.00082,0.,1.)
  elif not distant and z<-.0008:z+=.00024*clampf(1.-cep/.00082,0.,1.)
  return Vector3(xx,H-u,z)
 var yy:float=(H-u)*t;cep=H-u-yy
 if not distant and z>.1513:z-=.00034*clampf(1.-cep/.00082,0.,1.)
 elif not distant and z<-.0008:z+=.00024*clampf(1.-cep/.00082,0.,1.)
 return Vector3(u if p==0 else W-u,yy,z)
func tx(s:SurfaceTool,p:Vector3,n:Vector3,t:Vector2)->void:s.set_normal(n);s.set_uv(t);s.add_vertex(p)
func tri(s:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,na:Vector3,nb:Vector3,nc:Vector3,ua:Vector2,ub:Vector2,uc:Vector2)->void:
 var cross:Vector3=(c-a).cross(b-a)
 if cross.length_squared()<1.e-23:return
 tx(s,a,na,ua)
 if cross.dot(na+nb+nc)>=0:tx(s,b,nb,ub);tx(s,c,nc,uc)
 else:tx(s,c,nc,uc);tx(s,b,nb,ub)
func normal3(piece:int,r:Vector2)->Vector3:
 return Vector3(r.x if piece==0 else (-r.x if piece==2 else 0.),-r.x if piece==1 else 0.,r.y)
func perimeter(s:SurfaceTool,sec:PackedVector2Array,piece:int)->void:
 var leng:=PackedFloat32Array([0.]);var nrm:=PackedVector2Array();var count:=sec.size();var area:=0.
 for i in range(count):var a:=sec[i];var b:=sec[(i+1)%count];area+=a.cross(b)
 for i in range(count):
  var d:Vector2=sec[(i+1)%count]-sec[i];leng.append(leng[-1]+d.length());nrm.append(Vector2(d.y,-d.x).normalized()*signf(area))
 # The rails only need subdivisions at their tiny exposed join edge; long runs stay long.
 var levels:=PackedFloat32Array([0.,.99952,1.]) if piece!=1 else PackedFloat32Array([0.,.00083,.99917,1.])
 if distant:levels=PackedFloat32Array([0.,1.])
 for i in range(count):
  var j: int=(i+1)%count;var n:Vector2=nrm[i];var a:Vector2=n;var b:Vector2=n
  if n.dot(nrm[posmod(i-1,count)])>.91:a=(n+nrm[posmod(i-1,count)]).normalized()
  if n.dot(nrm[j])>.91:b=(n+nrm[j]).normalized()
  var na:=normal3(piece,a);var nb:=normal3(piece,b)
  for k in range(levels.size()-1):
   var p0:=map_point(piece,sec[i].x,sec[i].y,levels[k]);var p1:=map_point(piece,sec[i].x,sec[i].y,levels[k+1])
   var p2:=map_point(piece,sec[j].x,sec[j].y,levels[k+1]);var p3:=map_point(piece,sec[j].x,sec[j].y,levels[k])
   # Traverse the physical front of the frame continuously through all three lengths.
   var u0:float=p0.y if piece==0 else (H+p0.x if piece==1 else (2.*H+W-p0.y))
   var u1:float=p1.y if piece==0 else (H+p1.x if piece==1 else (2.*H+W-p1.y))
   var u2:float=p2.y if piece==0 else (H+p2.x if piece==1 else (2.*H+W-p2.y))
   var u3:float=p3.y if piece==0 else (H+p3.x if piece==1 else (2.*H+W-p3.y))
   # Non-directional coat preserves local real-world density; explicit physical miters are legitimate individual part seams.
   var ua:=Vector2(u0,leng[i])/TILE;var ub:=Vector2(u1,leng[i])/TILE;var uc:=Vector2(u2,leng[i+1])/TILE;var ud:=Vector2(u3,leng[i+1])/TILE
   var an:=na;var bn:=nb
   if not distant and (k==levels.size()-2 or (piece==1 and k==0)) and (sec[i].y>.1513 and sec[j].y>.1513 or sec[i].y<-.0008 and sec[j].y<-.0008):
    var fn:Vector3=(p2-p0).cross(p1-p0).normalized()
    if fn.dot(na+nb)<0:fn=-fn
    an=fn;bn=fn
   tri(s,p0,p1,p2,an,an,bn,ua,ub,uc);tri(s,p0,p2,p3,an,bn,bn,ua,uc,ud)
 # Only exposed floor ends need caps. Both miters meet physically, so no duplicated hidden cap surfaces between members.
 if piece!=1:
  var ii:=Geometry2D.triangulate_polygon(sec)
  for k in range(0,ii.size(),3):
   var aa:=sec[ii[k]];var bb:=sec[ii[k+1]];var cc:=sec[ii[k+2]];var no:=Vector3.DOWN
   tri(s,map_point(piece,aa.x,aa.y,0),map_point(piece,bb.x,bb.y,0),map_point(piece,cc.x,cc.y,0),no,no,no,aa/TILE,bb/TILE,cc/TILE)
func _create_mesh_array()->Array:
 var s:=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES);var q:=section()
 for piece in [0,1,2]:
  if show_piece<0 or piece==show_piece:perimeter(s,q,piece)
 s.generate_tangents();s.index();return s.commit_to_arrays()
