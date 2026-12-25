@tool
extends PrimitiveMesh
@export var dims:=Vector3.ONE:
 set(val):dims=val;request_update()
@export var origin:=Vector3.ZERO:
 set(val):origin=val;request_update()
func _create_mesh_array()->Array:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for axis in 3:
  for s in [-1.,1.]:
   var n:=Vector3.ZERO;n[axis]=s;var a:=(axis+1)%3;var b:=(axis+2)%3
   var pp:=PackedVector3Array();var uu:=PackedVector2Array()
   for t in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
    var p:=origin;p[axis]+=.5*s*dims[axis];p[a]+=.5*t.x*dims[a];p[b]+=.5*t.y*dims[b]
    pp.append(p)
    uu.append(([Vector2(p.z,-p.y),Vector2(p.x,-p.z),Vector2(p.x,-p.y)][axis])/2.+Vector2(.287,.173))
   var ix=[0,1,2,0,2,3] if (pp[2]-pp[0]).cross(pp[1]-pp[0]).dot(n)>0 else [0,2,1,0,3,2]
   for k in ix:st.set_normal(n);st.set_uv(uu[k]);st.add_vertex(pp[k])
 st.generate_tangents();st.index();return st.commit_to_arrays()
