@tool
extends PrimitiveMesh
## Original, editable decorative rooftop cap. All coordinates in metres.
## Straight socket from (0,0,0) to (2,0,0); return socket to (1,0,-1).
## Joint centered on an occupied socket, only ONE joint per 6mm connection.
@export_enum("Straight", "Return", "Joint") var kind: int=0:
 set(value):kind=value;request_update()
@export var distant: bool=false:
 set(value):distant=value;request_update()
@export_range(0.0,1.0,0.01) var handling_loss: float=1.0:
 set(value):handling_loss=clampf(value,0.,1.);request_update()
@export var scan_phase: Vector2=Vector2.ZERO:
 set(value):scan_phase=value;request_update()
# Physical cross section in (offset-from-support-centre, height over actual seat).
# Start is bearing centre. Outer two false kerfs are NOT drawn textures: undercut below.
const HALF = [
 Vector2(0,0), Vector2(.133,0),Vector2(.1385,0),Vector2(.141,.0006),
 Vector2(.143,.0022),Vector2(.1457,.0079),Vector2(.1475,.0091),Vector2(.1506,.0091),Vector2(.1527,.0079),Vector2(.1553,.0023),Vector2(.157,.0007),Vector2(.16,0),
 Vector2(.164,0),Vector2(.167,.0009),Vector2(.1693,.0029),Vector2(.1706,.0054),Vector2(.171,.0084),
 Vector2(.171,.066),Vector2(.171,.077),Vector2(.1704,.0825),Vector2(.1688,.0864),
 Vector2(.1666,.0894),Vector2(.1638,.0919),Vector2(.1603,.0937),Vector2(.156,.0947),
 Vector2(.14,.0962),Vector2(.10,.0998),Vector2(.051,.1043),Vector2(.013,.1075),Vector2(.005,.1078),Vector2(0,.1079)]
const LO = [0,2,5,7,9,11,12,14,16,18,21,24,28,30]
const PITCH=1.4
func section()->PackedVector2Array:
 var h:=PackedVector2Array()
 if distant:
  for k in LO:h.append(HALF[k])
 else:
  for p0 in HALF:h.append(p0)
 var p:=h.duplicate()
 for j in range(h.size()-2,0,-1):p.append(Vector2(-h[j].x,h[j].y))
 return p
func stations()->PackedFloat32Array:
 if kind==2:return PackedFloat32Array([-.003,0,.003])
 var s:=PackedFloat32Array([.003,.0044,.0062,.0085,.61,.676,.686,.694,.700,.707,.716,.728,.80,1.11,1.9915,1.9938,1.9956,1.997])
 if distant:s=PackedFloat32Array([.003,.0085,1.9915,1.997])
 if kind==1:
  # Use nominal parameter [0,.974], [.974,1.026], [1.026,2] for rounded plan miter.
  var ring:=PackedFloat32Array()
  for u in s:
   if u<.932:ring.append(u)
  var n:int=3 if distant else 8
  for j in range(n+1):ring.append(.974+.052*float(j)/n)
  for u in s:
   if u>1.04:ring.append(u)
  return ring
 return s
func _bulge(x:float,xc:float,r:float)->float:
 if absf(x-xc)>=r:return 0.
 return .5+.5*cos(PI*(x-xc)/r)
func _point(u:float,p:Vector2)->Vector3:
 var d:=p.x;var h:=p.y
 if kind==2:
  var seal:=.9758+.004*(1.-absf(u/.003))
  d*=seal;h=.052+(h-.052)*.963
  return Vector3(u,h,d)
 var enddist:=minf(u-.003,1.997-u)
 var e:=clampf(enddist/.0055,0.,1.);var bevel:float=1.-(1.-e)*(1.-e)
 d*=lerpf(.981,1.,bevel);h=.052+(h-.052)*lerpf(.962,1.,bevel)
 if not distant and d>.152 and h>.066:
  # One shallow pick-up bruise only, from two contiguous contact facets on the outward arris.
  var bruise:=_bulge(u,.695,.021)*_bulge(h,.090,.017)*maxf(0.,(d-.152)/.019)
  var second:=_bulge(u,.708,.012)*_bulge(h,.091,.010)*maxf(0.,(d-.152)/.019)
  d-=(.0032*bruise+.0015*second)*handling_loss;h-=(.0015*bruise+.0007*second)*handling_loss
 if kind==0:return Vector3(u,h,d)
 var fillet:=.014+.004*(d+.171)/.342
 var cx:=1.+d-fillet;var cz:=d-fillet
 if u<.974:
  var x:=lerpf(.003,cx,(u-.003)/.971)
  return Vector3(x,h,d)
 if u>1.026:
  var z:=lerpf(cz,-.997,(u-1.026)/.971)
  return Vector3(1.+d,h,z)
 var theta:=clampf((u-.974)/.052,0.,1.)*.5*PI
 return Vector3(cx+fillet*sin(theta),h,cz+fillet*cos(theta))

func _face_distance(u:float,pos:Vector3,datum:float)->float:
 # Develop scan around either public/private arris. The outgoing leg is measured
 # against its own longitudinal axis, not cumulative offset-ring length (that
 # would shear the aggregate on the outgoing drip and the upper weather arris).
 if u<=.974:return pos.x
 var radius:=.014+.004*(datum+.171)/.342
 var mx:=1.+datum-radius;var mz:=datum-radius
 if u>=1.026:return mx+radius*.5*PI+mz-pos.z
 var th:float=(u-.974)/.052*.5*PI
 var px:=mx+radius*sin(th);var pz:=mz+radius*cos(th)
 return mx+radius*th+(pos.x-px)*cos(th)-(pos.z-pz)*sin(th)

func _emit(st:SurfaceTool,v:Vector3,n:Vector3,uv:Vector2)->void:
 st.set_normal(n);st.set_uv(uv);st.add_vertex(v)
func _create_mesh_array()->Array:
 var pp:=section();var rings:Array=[];var us:=stations();var count:=pp.size();var dev:=PackedFloat32Array([0.])
 for j in range(count):dev.append(dev[-1]+pp[j].distance_to(pp[(j+1)%count]))
 var lengths:Array=[]
 for i in range(us.size()):
  var row:=PackedVector3Array();var lent:=PackedFloat32Array()
  for j in range(count):
   row.append(_point(us[i],pp[j]))
   lent.append(0 if i==0 else float(lengths[i-1][j])+(row[j] as Vector3).distance_to(rings[i-1][j]))
  rings.append(row);lengths.append(lent)
 var ff:Array=[]
 for i in range(us.size()-1):
  var normals:=PackedVector3Array()
  for j in range(count):
   var k:=(j+1)%count;var a:Vector3=rings[i][j];var b:Vector3=rings[i+1][j];var c:Vector3=rings[i+1][k];var dd:Vector3=rings[i][k]
   # Profile runs from centre towards +Z along bearing, then up face and over crown.
   normals.append(((b-a).cross(c-a)+(c-a).cross(dd-a)).normalized())
  ff.append(normals)
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for i in range(us.size()-1):
  for j in range(count):
   var k:=(j+1)%count;var ii:=[i,i+1,i+1,i,i,i+1];var jj:=[j,k,j,j,k,k];var face:Vector3=ff[i][j]
   var top:bool=minf(pp[j].y,pp[k].y)>.0945
   var bottom:bool=maxf(pp[j].y,pp[k].y)<.00015
   for a0 in range(6):
    var row:int=ii[a0];var col:int=jj[a0];var p:Vector3=rings[row][col];var n:=Vector3.ZERO
    for x in [row-1,row]:
     if x<0 or x>=ff.size():continue
     for y in [posmod(col-1,count),col]:
      var test:Vector3=ff[x][y]
      if face.dot(test)>.87:n+=test
    var uv:=Vector2((lengths[row][col] as float)+.284,dev[count] if col==0 and j==count-1 else dev[col]) / PITCH + Vector2(.13,.37)
    if kind==1:
     var datum:float=.165 if pp[j].x+pp[k].x>0. else -.165
     uv.x=(_face_distance(us[row],p,datum)+.284)/PITCH+.13
    if top:uv=Vector2(p.x,-p.z)/PITCH+Vector2(.31,.44)
    if bottom:uv=Vector2(p.x,p.z)/PITCH+Vector2(.31,.22)
    _emit(st,p,n.normalized(),uv+scan_phase)
 var idx:=Geometry2D.triangulate_polygon(pp)
 for end in [false,true]:
  var i:=us.size()-1 if end else 0
  var normal:=Vector3.RIGHT if end else Vector3.LEFT
  if end and kind==1:normal=Vector3.FORWARD
  for a in range(0,idx.size(),3):
   var order:=[idx[a],idx[a+1],idx[a+2]]
   var va:Vector3=rings[i][order[0]];var vb:Vector3=rings[i][order[1]];var vc:Vector3=rings[i][order[2]]
   if (vc-va).cross(vb-va).dot(normal)<0.:order=[order[0],order[2],order[1]]
   for j in order:_emit(st,rings[i][j],normal,pp[j]/PITCH+Vector2(.61,.26)+scan_phase)
 st.generate_tangents();st.index();return st.commit_to_arrays()
