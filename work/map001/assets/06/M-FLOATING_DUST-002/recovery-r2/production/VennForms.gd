extends RefCounted
## Three modeled decorative airborne speck families, each a genuinely folded/thin solid, not a camera-facing quad.
const XY = [
	[Vector2(-.96,-.52),Vector2(-.31,-.85),Vector2(.60,-.54),Vector2(.98,.13),Vector2(.34,.72),Vector2(-.72,.68)],
	[Vector2(-1.0,-.17),Vector2(-.36,-.57),Vector2(.34,-.48),Vector2(.96,.24),Vector2(.61,.49),Vector2(-.17,.11),Vector2(-.84,.21)],
	[Vector2(-.81,-.55),Vector2(.05,-.88),Vector2(.86,-.38),Vector2(.64,.42),Vector2(-.27,.91),Vector2(-.93,.21)]
]
static func forms(kind:int)->ArrayMesh:
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ring=XY[kind];var top=[];var bottom=[]
	for i in ring.size():
		var v:Vector2=ring[i]
		var bend=v.x*v.y*(.16 if kind!=1 else .12)+v.y*.08
		top.append(Vector3(v.x,v.y,bend+.21));bottom.append(Vector3(v.x*.92,v.y*.92,bend-.19))
	var a=Vector3(.02,-.018,.30);var b=Vector3(-.035,.017,-.27)
	for i in ring.size():
		var j=(i+1)%ring.size()
		_tri(st,a,top[i],top[j]);_tri(st,b,bottom[j],bottom[i])
		_tri(st,top[i],bottom[i],bottom[j]);_tri(st,top[i],bottom[j],top[j])
	var mesh=st.commit();mesh.resource_name=["Venn curled lamina","Venn ribbon lint","Venn angular drift grain"][kind]
	return mesh
static func _tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3):
	var n=(b-a).cross(c-a).normalized()
	for p in [a,b,c]:
		st.set_normal(n);st.set_color(Color.WHITE);st.add_vertex(p)
