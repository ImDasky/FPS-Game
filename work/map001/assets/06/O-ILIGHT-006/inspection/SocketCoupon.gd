@tool
extends Node3D
## Detached receiver only; the game project's held uncut ceiling is not changed.
@export var cut:=true
func _ready()->void:
 var m:=ArrayMesh.new();var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);var N:=96
 for i in N:
  var t0:=TAU*float(i)/N;var t1:=TAU*float(i+1)/N
  var p:=Vector3(cos(t0),0,sin(t0));var q:=Vector3(cos(t1),0,sin(t1))
  var ro0:=minf(.22/maxf(absf(p.x),.00001),.19/maxf(absf(p.z),.00001))
  var ro1:=minf(.22/maxf(absf(q.x),.00001),.19/maxf(absf(q.z),.00001))
  var inner:=.058 if cut else 0.
  var a:=p*inner;var b:=q*inner;var c:=q*ro1;var d:=p*ro0;var up:=Vector3.UP*.017
  _quad(st,d,c,b,a,Vector3.DOWN);_quad(st,a+up,b+up,c+up,d+up,Vector3.UP)
  if cut:_quad(st,a,b,b+up,a+up,-(p+q).normalized())
  _quad(st,d,d+up,c+up,c,(p+q).normalized())
 st.index();st.commit(m);var visual:=MeshInstance3D.new();visual.name="ActualNativeCoupon";visual.mesh=m;add_child(visual)
func _quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3)->void:
 for tr in [[a,b,c],[a,c,d]]:
  var x:Vector3=tr[0];var y:Vector3=tr[1];var z:Vector3=tr[2];var cp:Vector3=(y-x).cross(z-x)
  if cp.length_squared()<1.e-20:continue
  var ord:=[0,2,1] if cp.dot(n)>0 else [0,1,2]
  for j in ord:st.set_normal(n);st.set_uv(Vector2(tr[j].x,tr[j].z));st.add_vertex(tr[j])
