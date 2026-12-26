extends RefCounted
## Geometry is not camera-facing: narrow at the root, loosening and turning
## in depth across each height, with asymmetric opening widths and real normals.
static var cache:Dictionary={}
static func mesh_for(k:int)->ArrayMesh:
 if cache.has(k):return cache[k]
 var out:=ArrayMesh.new();var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var rows:=16;var cols:=6
 var pos:=PackedVector3Array();var uvs:=PackedVector2Array()
 for iy in range(rows+1):
  var v:=float(iy)/rows;var s:=smoothstep(0.,1.,v)
  var angle:float=[-.25,.48,-.65][k]+float([1.52,-1.14,1.31][k])*s
  var w:float=.011+float([.050,.064,.047][k])*(.25*v+.75*pow(v,.7))
  var axis:=Vector3(cos(angle),0,sin(angle));var cross_axis:=Vector3(-sin(angle),0,cos(angle))
  var cx:float=float([.020,-.018,.027][k])*sin((.88*v+.10*k)*TAU)*v
  var cz:float=float([.017,.022,-.019][k])*sin((.76*v+.07*k)*TAU)*v
  var center:=Vector3(cx,float([.19,.157,.223][k])*v,cz)
  for ix in range(cols+1):
   var u:=float(ix)/cols; var q:=(u*2.-1.)*(128./96.) # physical original veil width, plus transparent mip gutters
   pos.append(center+axis*w*q+cross_axis*w*(.44*q*q-.20)*(1.-.30*v))
   uvs.append(Vector2((float(k)+u)/3.,1.-v))
 for iy in range(rows):
  for ix in range(cols):
   var a:=iy*(cols+1)+ix;var b:=a+1;var c:=a+cols+1;var d:=c+1
   for n in [a,c,b,b,c,d]:
    st.set_uv(uvs[n]);st.add_vertex(pos[n])
 st.generate_normals();st.index();st.commit(out);out.resource_name="Fell unbillboarded folded veil %d"%k;cache[k]=out;return out
