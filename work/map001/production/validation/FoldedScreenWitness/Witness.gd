@tool
extends Node3D
## Detached receiving test, not an inventory prop. Model coordinates X/Y across the face, +Z towards viewer.
const PAINT=preload("../../../assets/03/K-PAINTED_SURFACE-003/production/MAT_URB_ServiceEnamel_Rolled_003.tres")
const SCREEN=preload("../../../assets/03/K-FABRIC-003/production/PF_URB_WindowScreen_Insert.tscn")
const AHX=.118
const AHY=.064
const OHX=.2
const OHY=.13
const THICK=.0012
const INNER_BEND=.003
const OUTER_BEND=.004
const HEM=.00185
const DEPTH=.021
const CORNER_STEPS=8
const COUNT=36
var profile:Array[Dictionary]=[]
var shell:MeshInstance3D
var heads:MeshInstance3D
var insert:MeshInstance3D
var stations:Array=[]
func _ready()->void:
	if get_node_or_null("FoldedEnamelShell")==null:build()
func prof(x:float,y:float,z:float,r:float,unx:float,uny:float,unr:float)->void:
	profile.append({"x":x,"y":y,"z":z,"r":r,"ux":unx,"uy":uny,"ur":unr})
func define_profile()->void:
	profile.clear()
	var r:float=INNER_BEND;var arc:float=PI*.5*r;var tail:=.009-r
	prof(AHX,AHY,-.009,.006,AHX+r-arc-tail,AHY+r-arc-tail,.006)
	for k in 9:
		var t:=float(k)*PI/16.;var o:=r*(1.-cos(t))
		var rem:float=(PI*.5-t)*r
		prof(AHX+o,AHY+o,-r+r*sin(t),.006+o*.4,AHX+r-rem,AHY+r-rem,.006+o*.4)
	for k in 4:
		var f:=float(k+1)/4.;var hx:=lerpf(AHX+r,OHX-OUTER_BEND,f);var hy:=lerpf(AHY+r,OHY-OUTER_BEND,f);var cr:=lerpf(.006+r*.4,.009,f)
		prof(hx,hy,0.,cr,hx,hy,cr)
	r=OUTER_BEND;var devx:float=OHX-r;var devy:float=OHY-r
	for k in range(1,9):
		var t:=float(k)*PI/16.;var o:=r*sin(t)
		prof(OHX-r+o,OHY-r+o,-r*(1.-cos(t)),.009+o,devx+r*t,devy+r*t,.009+r*t)
	devx+=r*PI/2.;devy+=r*PI/2.
	var straight:float=DEPTH-HEM-r
	devx+=straight;devy+=straight
	prof(OHX,OHY,-DEPTH+HEM,.009+r,devx,devy,.009+r*PI*.5+straight)
	for k in range(1,15):
		var t:=float(k)*PI/14.;var o:=HEM*(1.-cos(t))
		prof(OHX-o,OHY-o,-DEPTH+HEM-HEM*sin(t),.009+r-o,devx+HEM*t,devy+HEM*t,.009+r*PI*.5+straight+HEM*t)
	devx+=HEM*PI;devy+=HEM*PI
	var back:=.0065
	prof(OHX-2.*HEM,OHY-2.*HEM,-DEPTH+HEM+back,.009+r-2.*HEM,devx+back,devy+back,.009+r*PI*.5+straight+HEM*PI+back)
func direction(a:Dictionary,b:Dictionary)->Vector2:
	return Vector2(((b.x-a.x)+(b.y-a.y))*.5,b.z-a.z).normalized()
func radial(i:int)->Vector2:
	var c:int=i/(CORNER_STEPS+1);var j:int=i%(CORNER_STEPS+1);var ang:=float(c)*PI/2.+float(j)*PI/(2.*CORNER_STEPS)
	return Vector2(cos(ang),sin(ang))
func rounded(i:int,hx:float,hy:float,r:float)->Vector2:
	var c:int=i/(CORNER_STEPS+1)
	var sign_x:=1. if c==0 or c==3 else -1.;var sign_y:=1. if c<2 else -1.
	return Vector2(sign_x*(hx-r),sign_y*(hy-r))+r*radial(i)
func arrays(v:PackedVector3Array,n:PackedVector3Array,uv:PackedVector2Array,idx:PackedInt32Array)->ArrayMesh:
	# Godot supplies fallback tangents for missing data; they may be orthogonal to the actual UVs.
	# Reconstruct MikkTSpace on actual oriented triangle corners and split only true tangent seams.
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for id in idx:
		st.set_normal(n[id]);st.set_uv(uv[id]);st.add_vertex(v[id])
	st.generate_tangents()
	var mt:PackedFloat32Array=st.commit_to_arrays()[Mesh.ARRAY_TANGENT]
	var vv:=v.duplicate();var nn:=n.duplicate();var uu:=uv.duplicate();var out_i:=idx.duplicate()
	var tangent:=PackedFloat32Array();tangent.resize(vv.size()*4)
	var used:Dictionary={}
	for ci in idx.size():
		var id:int=idx[ci];var k:=ci*4;var tv:=Vector3(mt[k],mt[k+1],mt[k+2]);var tw:=mt[k+3];var chosen:=-1
		var alternatives:Array=used.get(id,[])
		for aid in alternatives:
			var ai:int=aid*4;var ex:=Vector3(tangent[ai],tangent[ai+1],tangent[ai+2])
			if signf(tangent[ai+3])==signf(tw) and ex.dot(tv)>.999999:chosen=aid;break
		if chosen<0:
			if alternatives.is_empty():chosen=id
			else:
				chosen=vv.size();vv.append(v[id]);nn.append(n[id]);uu.append(uv[id]);tangent.resize(vv.size()*4)
			var start:=4*chosen;tangent[start]=tv.x;tangent[start+1]=tv.y;tangent[start+2]=tv.z;tangent[start+3]=tw
			alternatives.append(chosen);used[id]=alternatives
		out_i[ci]=chosen
	var a:=[];a.resize(Mesh.ARRAY_MAX);a[Mesh.ARRAY_VERTEX]=vv;a[Mesh.ARRAY_NORMAL]=nn;a[Mesh.ARRAY_TEX_UV]=uu;a[Mesh.ARRAY_TANGENT]=tangent;a[Mesh.ARRAY_INDEX]=out_i
	var mesh_out:=ArrayMesh.new();mesh_out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);mesh_out.surface_set_material(0,PAINT);return mesh_out
func outward(indices:PackedInt32Array,a:int,b:int,c:int,v:PackedVector3Array,n:PackedVector3Array)->void:
	var cp:Vector3=(v[b]-v[a]).cross(v[c]-v[a])
	if cp.dot(n[a]+n[b]+n[c])>0:indices.append_array(PackedInt32Array([a,c,b]))
	else:indices.append_array(PackedInt32Array([a,b,c]))
func sheet()->ArrayMesh:
	define_profile();var v:=PackedVector3Array();var n:=PackedVector3Array();var uv:=PackedVector2Array();var idx:=PackedInt32Array();var sides:=profile.size()
	stations=[]
	for layer in 2:
		var sign_layer:=1.0 if layer==0 else -1.0
		for row in sides:
			var p:Dictionary=profile[row];var tan:Vector2
			if row==0: tan=direction(p,profile[1])
			elif row==sides-1: tan=direction(profile[row-1],p)
			else: tan=(direction(profile[row-1],p)+direction(p,profile[row+1])).normalized()
			var no:=Vector2(-tan.y,tan.x)
			for j in COUNT:
				var rxy:=radial(j);var planar:=rounded(j,p.x,p.y,p.r)+rxy*no.x*(THICK*.5*sign_layer)
				var nz:float=p.z+no.y*(THICK*.5*sign_layer)
				v.append(Vector3(planar.x,planar.y,nz));n.append(Vector3(rxy.x*no.x,rxy.y*no.x,no.y)*sign_layer)
				uv.append(rounded(j,p.ux,p.uy,p.ur)/.384)
			if layer==0:stations.append({"z":p.z,"halfwidth":p.x,"outer_first":row*COUNT,"inner_first":(sides+row)*COUNT})
		for row in sides-1:
			for j in COUNT:
				var a:=layer*sides*COUNT+row*COUNT+j;var b:=layer*sides*COUNT+row*COUNT+(j+1)%COUNT;var c:=a+COUNT;var dd:=b+COUNT
				outward(idx,a,b,c,v,n);outward(idx,b,dd,c,v,n)
	for end in 2:
		var row:=0 if end==0 else sides-1;var p:Dictionary=profile[row]
		var tang:=direction(p,profile[1]) if end==0 else direction(profile[row-1],p)
		tang*=(-1.0 if end==0 else 1.0)
		var begin:=v.size()
		# The 1.2 mm cut end is its own developed strip. Split only its UV seam, not the physical shape.
		var cumulative:Array[float]=[0.]
		for j in COUNT:
			var first:=row*COUNT+j
			var nxt:=row*COUNT+(j+1)%COUNT
			cumulative.append(cumulative[-1]+v[first].distance_to(v[nxt]))
		for layer in 2:
			for j in range(COUNT+1):
				var jj:=j%COUNT
				var src:=(layer*sides+row)*COUNT+jj
				var rr:=radial(jj)
				v.append(v[src]);n.append(Vector3(rr.x*tang.x,rr.y*tang.x,tang.y));uv.append(Vector2(cumulative[j],float(layer)*THICK)/.384)
		for j in COUNT:
			var a:=begin+j;var b:=a+1
			outward(idx,a,b,a+COUNT+1,v,n);outward(idx,b,b+COUNT+1,a+COUNT+1,v,n)
	return arrays(v,n,uv,idx)
func hardware()->ArrayMesh:
	var v:=PackedVector3Array();var n:=PackedVector3Array();var uv:=PackedVector2Array();var idx:=PackedInt32Array()
	var rads=[.00070,.0020,.0033,.00375,.00390];var zvals=[.00165,.00178,.00137,.00094,.00055]
	for cx in [-.165,.165]:
		for cy in [-.096,.096]:
			var first:=v.size();v.append(Vector3(cx,cy,zvals[0]));n.append(Vector3.BACK);uv.append(Vector2(cx,cy)/.384)
			for ring in rads.size():
				var qa:=maxi(0,ring-1);var qb:=mini(rads.size()-1,ring+1)
				var slope:float=(zvals[qb]-zvals[qa])/(rads[qb]-rads[qa])
				for j in 28:
					var t:=TAU*float(j)/28.;var p:=Vector3(cx+rads[ring]*cos(t),cy+rads[ring]*sin(t),zvals[ring]);v.append(p)
					n.append(Vector3(-slope*cos(t),-slope*sin(t),1).normalized());uv.append(Vector2(p.x,p.y)/.384)
				for j in 28:
					var a:=first+1+ring*28+j;var b:=first+1+ring*28+(j+1)%28
					if ring==0:outward(idx,first,b,a,v,n)
					else:outward(idx,a,b,a-28,v,n);outward(idx,b,b-28,a-28,v,n)
	return arrays(v,n,uv,idx)
func build()->void:
	shell=MeshInstance3D.new();shell.name="FoldedEnamelShell";shell.mesh=sheet();add_child(shell)
	heads=MeshInstance3D.new();heads.name="FourPaintedCapturedHeads";heads.mesh=hardware();add_child(heads)
	insert=SCREEN.instantiate() as MeshInstance3D;insert.name="InsetScreen";insert.set("pane_size_m",Vector2(2.*AHX+.004,2.*AHY+.004));insert.position.z=-.011;add_child(insert)
