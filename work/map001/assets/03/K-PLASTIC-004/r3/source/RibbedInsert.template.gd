@tool
extends MeshInstance3D
# Original game-art source. Metres / native Y up. U grows in +X, texture V down (+Z).
# The 6-mm profile includes the manufactured primary crown and the smaller secondary bead.
const NEAR := preload("MAT_URB_RibbedGraphite_004_Physical.tres")
const FAR := preload("MAT_URB_RibbedGraphite_004_Far.tres")
%%KNOTS%%
@export_range(1,48,1) var repeats: int = 12:
	set(n): repeats=clampi(n,1,48); if is_inside_tree(): rebuild()
@export_range(.012,2.,.001,"suffix:m") var length_m: float = .144:
	set(n): length_m=clampf(n,.012,2.); if is_inside_tree(): rebuild()
@export var macro_in_normal_only: bool = false:
	set(b): macro_in_normal_only=b; if is_inside_tree(): rebuild()
func _ready()->void:rebuild()
# Hermite height+analytic derivative. Points at end and start return original flat groove.
static func profile(x_mm:float)->Vector2:
	var x:=fposmod(x_mm,6.0)
	for i in range(K.size()-1):
		var a:=K[i];var b:=K[i+1];var dx:=b.x-a.x
		if x>b.x:continue
		var t:=(x-a.x)/dx;var s:=1.-t
		var h:float=(1.+2.*t)*s*s*a.y+t*s*s*dx*a.z+t*t*(3.-2.*t)*b.y+t*t*(t-1.)*dx*b.z
		var d:float=6.*t*s*(b.y-a.y)/dx+s*(1.-3.*t)*a.z+t*(3.*t-2.)*b.z
		return Vector2(h,d)
	return Vector2.ZERO
func rebuild()->void:
	mesh=make_insert(repeats,length_m,macro_in_normal_only)
static func make_insert(count:int,extent_z:float,flat:bool=false)->ArrayMesh:
	if count<1 or count>48 or not is_finite(extent_z) or extent_z<.012 or extent_z>2.:return null
	var xp:=PackedFloat64Array();var w:=count*.006
	if flat: xp.append(0.0);xp.append(w)
	else:
		# Explicit Hermite extrema; precomputed shared pitch stations bound physical chord error to 2 micrometres.
		for k in count:
			for u:float in X_SAMPLE:xp.append((k*6.+u)*.001)
		xp.append(w)
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(FAR if flat else NEAR)
	var n:=xp.size();var near_z:=-extent_z*.5;var far_z:=extent_z*.5
	for i in range(n-1):
		var a:=xp[i];var b:=xp[i+1];var ha:=profile(a*1000.) if not flat else Vector2.ZERO;var hb:=profile(b*1000.) if not flat else Vector2.ZERO
		var na:=Vector3(-ha.y,1.,0).normalized();var nb:=Vector3(-hb.y,1.,0).normalized()
		var a0:=Vector3(a-w*.5,ha.x*.001,near_z);var a1:=Vector3(a-w*.5,ha.x*.001,far_z);var b0:=Vector3(b-w*.5,hb.x*.001,near_z);var b1:=Vector3(b-w*.5,hb.x*.001,far_z)
		var t0:=Vector2(a/.072,0.);var t1:=Vector2(a/.072,extent_z/.048); var u0:=Vector2(b/.072,0.);var u1:=Vector2(b/.072,extent_z/.048)
		tri(st,a0,b0,b1,na,nb,nb,t0,u0,u1);tri(st,a0,b1,a1,na,nb,na,t0,u1,t1)
	st.generate_tangents();st.index();var out:=st.commit()
	# Separate exposed cut end, bottom and returns have a smooth bulk compound; do not paint top rib heights on the cross section.
	var side:=StandardMaterial3D.new();side.resource_name="Graphite elastomer, unpolished cut body";side.albedo_color=Color(48./255.,50./255.,50./255.);side.metallic=0;side.metallic_specular=.40;side.roughness=.72
	var es:=SurfaceTool.new();es.begin(Mesh.PRIMITIVE_TRIANGLES);es.set_material(side)
	var base:=-.0021 # nominal visual backing, not structural specification.
	for i in range(n-1):
		var x0:=xp[i]-w*.5;var x1:=xp[i+1]-w*.5;var h0:=profile(xp[i]*1000.).x*.001 if not flat else 0.;var h1:=profile(xp[i+1]*1000.).x*.001 if not flat else 0.
		for zz in [near_z,far_z]:
			var a:=Vector3(x0,h0,zz);var b:=Vector3(x1,h1,zz);var c:=Vector3(x1,base,zz);var d:=Vector3(x0,base,zz)
			var u:=Vector2(xp[i]/.072,(h0-base)/.048);var v:=Vector2(xp[i+1]/.072,(h1-base)/.048);var t:=Vector2(xp[i+1]/.072,0);var s:=Vector2(xp[i]/.072,0)
			if zz==near_z:tri(es,a,d,c,Vector3.FORWARD,Vector3.FORWARD,Vector3.FORWARD,u,s,t);tri(es,a,c,b,Vector3.FORWARD,Vector3.FORWARD,Vector3.FORWARD,u,t,v)
			else:tri(es,a,b,c,Vector3.BACK,Vector3.BACK,Vector3.BACK,u,v,t);tri(es,a,c,d,Vector3.BACK,Vector3.BACK,Vector3.BACK,u,t,s)
		# Bottom also subdivides along X so edge incidence agrees with end cap topology.
		var ba:=Vector3(x0,base,near_z);var bb:=Vector3(x1,base,near_z);var bc:=Vector3(x1,base,far_z);var bd:=Vector3(x0,base,far_z)
		quad(es,ba,bd,bc,bb,Vector3.DOWN)
	quad(es,Vector3(-w*.5,0.,near_z),Vector3(-w*.5,0.,far_z),Vector3(-w*.5,base,far_z),Vector3(-w*.5,base,near_z),Vector3.LEFT)
	quad(es,Vector3(w*.5,0.,near_z),Vector3(w*.5,base,near_z),Vector3(w*.5,base,far_z),Vector3(w*.5,0.,far_z),Vector3.RIGHT)
	es.generate_tangents();es.index();es.commit(out)
	return out
static func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3)->void:
	tri(st,a,b,c,n,n,n,Vector2.ZERO,Vector2(1,0),Vector2.ONE);tri(st,a,c,d,n,n,n,Vector2.ZERO,Vector2.ONE,Vector2(0,1))
static func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,n0:Vector3,n1:Vector3,n2:Vector3,uv0:Vector2,uv1:Vector2,uv2:Vector2)->void:
	st.set_uv(uv0);st.set_normal(n0);st.add_vertex(a);st.set_uv(uv1);st.set_normal(n1);st.add_vertex(b);st.set_uv(uv2);st.set_normal(n2);st.add_vertex(c)
