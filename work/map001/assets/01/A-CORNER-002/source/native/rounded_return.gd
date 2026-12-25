@tool
extends PrimitiveMesh
## Editable interior gypsum-return module: start socket (0, Y, [0, .15]);
## outgoing socket ([.35,.50], Y,-.50). Real face & inner leaf are closed,
## with separate 18 mm outer board and 13 mm inner board; never fill cavity with a fake face.
@export_enum("Outer formed plaster and substrate","Inner finished return","Concealed formed channels") var part:int=0:
 set(value):part=value;request_update()
@export var distant:bool=false:
 set(value):distant=value;request_update()
@export_range(0.,1.,.05) var local_trowel:float=.90:
 set(value):local_trowel=clampf(value,0,1);request_update()
@export var scan_phase:=Vector2.ZERO:
 set(value):scan_phase=value;request_update()
func pt(t:float,i:int,count:int,yy:float)->Vector2:
 var r:=.027-t if part==0 else .006+(.15-t)
 var c:=Vector2(.5-t-r,.15-t-r)
 if i==0:return Vector2(0,.15-t)
 if i==count+2:return Vector2(.50-t,-.50)
 var a:=((i-1.)/count)*PI*.5;var radial:=Vector2(sin(a),cos(a))
 var actual:=r
 if part==0 and t<.0001:
  # One bounded hand-finished divot in the exposed plaster at shoulder height.
  # No noise. Zero at either tangent joint and at the two module sockets.
  var av:=clampf((a-.15)/1.24,0,1);var hv:=clampf((yy-.82)/.73,0,1)
  var body:=pow(sin(PI*av),2.)*pow(sin(PI*hv),2.)
  actual-=.00175*local_trowel*body
 return c+radial*actual
func uvface(a:Vector2,y:float)->Vector2:return Vector2(a.x,-y)/2.+Vector2(.287,.173)+scan_phase
func vertex(st:SurfaceTool,p:Vector3,n:Vector3,uv:Vector2)->void:st.set_normal(n);st.set_uv(uv);st.add_vertex(p)
func emit(st:SurfaceTool,p:Array,n:Array,uv:Array,dir:Vector3)->void:
 var p0:Vector3=p[0];var p1:Vector3=p[1];var p2:Vector3=p[2]
 var seq=[0,1,2] if (p2-p0).cross(p1-p0).dot(dir)>0.0 else [0,2,1]
 for a in seq:vertex(st,p[a],n[a],uv[a])
func quad(st:SurfaceTool,pp:Array,nn:Array,uu:Array,dir:Vector3)->void:
 for tr in [[0,1,2],[0,2,3]]:
  emit(st,[pp[tr[0]],pp[tr[1]],pp[tr[2]]],[nn[tr[0]],nn[tr[1]],nn[tr[2]]],[uu[tr[0]],uu[tr[1]],uu[tr[2]]],dir)
func ring_point(q:Vector2,yy:float)->Vector3:return Vector3(q.x,yy,q.y)
func surface_normal(t:float,i:int,count:int,yy:float,side:float)->Vector3:
 if i==0:return Vector3.BACK*side
 if i==count+2:return Vector3.RIGHT*side
 var a:float=(i-1.)/count*PI*.5
 # Radius variation is smooth and physically tiny but its shading must follow its true derivative,
 # not an undeformed cylinder. Use an analytic finite difference of the SAME continuous surface.
 var r:=.027-t if part==0 else .006+(.15-t)
 var rad:=r;var da:=0.;var dy:=0.
 if part==0 and t<.0001 and a>.15 and a<1.39 and yy>.82 and yy<1.55:
  var av:float=(a-.15)/1.24;var hv:float=(yy-.82)/.73;var f:float=.00175*local_trowel
  rad-=f*pow(sin(PI*av),2.)*pow(sin(PI*hv),2.)
  da=-f*PI/1.24*sin(2.*PI*av)*pow(sin(PI*hv),2.)
  dy=-f*PI/.73*sin(2.*PI*hv)*pow(sin(PI*av),2.)
 var tangent:=Vector3(rad*cos(a)+da*sin(a),0.,-rad*sin(a)+da*cos(a))
 var yup:=Vector3(dy*sin(a),1.,dy*cos(a))
 return tangent.cross(yup).normalized()*side
func _leaf(st:SurfaceTool)->void:
 var cnt:=(4 if distant else 10) if part==1 else (6 if distant else 22)
 var ys:=PackedFloat32Array([0.,.82,1.,1.19,1.36,1.55,3.]) if distant else PackedFloat32Array([0.,.32,.72,.82,.895,.97,1.045,1.12,1.185,1.26,1.335,1.41,1.485,1.55,1.75,2.36,3.])
 if part==1:ys=PackedFloat32Array([0.,3.])
 # Exact earlier alcove receiver is 18mm finished outer board and 13mm rear board.
 var shell:=[0.,.018] if part==0 else [.137,.15]
 var layers:Array=[];var dev:Array=[]
 for it in 2:
  var t=float(shell[it]);var yyrows:Array=[];var vvrows:Array=[]
  for y in ys:
   var row:=PackedVector2Array();var ll:=PackedFloat32Array([0.])
   for j in range(cnt+3):
    var q:=pt(t,j,cnt,y);if j>0:ll.append(ll[-1]+row[-1].distance_to(q))
    row.append(q)
   yyrows.append(row);vvrows.append(ll)
  layers.append(yyrows);dev.append(vvrows)
 for it in 2:
  var side:=1. if it==0 else -1.;var t:float=shell[it]
  for k in ys.size()-1:
   for j in cnt+2:
    var pp=[];var nn=[];var uv=[]
    for co in [Vector2i(j,k),Vector2i(j+1,k),Vector2i(j+1,k+1),Vector2i(j,k+1)]:
     var y:=ys[co.y];pp.append(ring_point(layers[it][co.y][co.x],y));nn.append(surface_normal(t,co.x,cnt,y,side))
     # Continuous approximately isometric strip UV; no axis-switch seam and no mirrored scan at 90°.
     # Inner visible wall's previous straight receiver uses a separate phase by its own prior native cap convention.
     var rr:=.027-t if part==0 else .006+(.15-t);var cx:=.50-t-rr;var cz:=.15-t-rr
     var dist:float=0. if co.x==0 else (cx+rr*PI*.5+cz+.50 if co.x==cnt+2 else cx+rr*(co.x-1.)/cnt*PI*.5)
     uv.append(Vector2(dist,-y)/2.+(Vector2(.287,.173) if part==0 else Vector2.ZERO)+scan_phase)
    var dir:Vector3=(nn[0]+nn[1]+nn[2]+nn[3]).normalized();quad(st,pp,nn,uv,dir)
 # Seal both modular end cuts and both floor/ceiling cuts, with true material thickness.
 for which in [0,cnt+2]:
  var dir:=Vector3.LEFT if which==0 else Vector3.FORWARD
  for k in ys.size()-1:
   var pp=[];var uu=[]
   for jk in [Vector2i(0,k),Vector2i(1,k),Vector2i(1,k+1),Vector2i(0,k+1)]:
    var q:Vector3=ring_point(layers[jk.x][jk.y][which],ys[jk.y]);pp.append(q);uu.append(Vector2(q.z if which==0 else q.x,-q.y)/2.+Vector2(.287,.173)+scan_phase)
   quad(st,pp,[dir,dir,dir,dir],uu,dir)
 for k in [0,ys.size()-1]:
  var dir:=Vector3.DOWN if k==0 else Vector3.UP
  for j in cnt+2:
   var pp=[];var uu=[]
   for ij in [Vector2i(0,j),Vector2i(0,j+1),Vector2i(1,j+1),Vector2i(1,j)]:
    var q:Vector3=ring_point(layers[ij.x][k][ij.y],ys[k]);pp.append(q);uu.append(Vector2(q.x,q.z)/2.+Vector2(.04,.75)+scan_phase)
   quad(st,pp,[dir,dir,dir,dir],uu,dir)
func _profile(st:SurfaceTool,shape:PackedVector2Array,yo:float,y1:float)->void:
 var n:=shape.size();var l:=0.
 var uv0:=Vector2(.13,.25)
 var rings=[]
 for y in [yo,y1]:
  var row:=PackedVector3Array();for pt0 in shape:row.append(ring_point(pt0,y))
  rings.append(row)
 # Original U-formed channel contour. Use polygon area centroid triangulation via ear clipping,
 # not a central fan that would close the genuine hollow of the U.
 var ids=Geometry2D.triangulate_polygon(shape)
 for k in range(0,ids.size(),3):
  for k0 in 2:
   var pp=[];var uu=[];var dir:=Vector3.DOWN if k0==0 else Vector3.UP
   for z in 3:
    var j:int=ids[k+z];pp.append(rings[k0][j]);uu.append(shape[j]+uv0)
   emit(st,pp,[dir,dir,dir],uu,dir)
 var clockwise:=Geometry2D.is_polygon_clockwise(shape)
 for j in n:
  var k:=(j+1)%n;var a:=shape[j];var b:=shape[k];var tangent:Vector2=(b-a).normalized();var normal:=Vector3(tangent.y,0,-tangent.x) if not clockwise else Vector3(-tangent.y,0,tangent.x)
  var el:=a.distance_to(b);var pp=[rings[0][j],rings[0][k],rings[1][k],rings[1][j]];var un=[Vector2(l,yo),Vector2(l+el,yo),Vector2(l+el,y1),Vector2(l,y1)]
  quad(st,pp,[normal,normal,normal,normal],un,normal);l+=el
func _metal(st:SurfaceTool)->void:
 # Exposed only at raw module ends; held back from either neighboring module to avoid hidden duplicate shells.
 var a:=PackedVector2Array([Vector2(.030,.016),Vector2(.068,.016),Vector2(.068,.131),Vector2(.030,.131),Vector2(.030,.1295),Vector2(.0665,.1295),Vector2(.0665,.0175),Vector2(.030,.0175)])
 var b:=PackedVector2Array()
 for q in a:b.append(Vector2(.35+q.y,-.50+q.x))
 _profile(st,a,.001,2.999);_profile(st,b,.001,2.999)
func _create_mesh_array()->Array:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 if part<2:_leaf(st)
 else:_metal(st)
 st.generate_tangents();st.index();return st.commit_to_arrays()
