@tool
extends RefCounted
## A detachable metric validation receiver, intentionally NO UV stream. No production mesh/inventory credit.
const H:=.022
const R:=.008
const SKIN:=.0012
const NROWS:=43
const NZ:=9
static func profile()->Array:
	var ret:=[]
	for j in range(9):
		var s:float=lerpf(-.030,0.,j/8.);ret.append([s,0.,0.,1.,s+.030])
	for j in range(1,27):
		var a:=PI*.5*j/26.;ret.append([R*sin(a),-R*(1.-cos(a)),sin(a),cos(a),.030+R*a])
	for j in range(1,9):
		var e:=.018*j/8.;ret.append([R,-R-e,1.,0.,.030+R*PI*.5+e])
	return ret
static func build()->ArrayMesh:
	var r:=profile();var v:=PackedVector3Array();var n:=PackedVector3Array();var id:=PackedInt32Array()
	for l in 2:
		var f:=1. if l==0 else -1.
		for row in r.size():
			for j in NZ:
				var t:float=j/float(NZ-1);var p:Array=r[row]
				v.append(Vector3(p[0]+p[2]*SKIN*.5*f,lerpf(-H,H,t),p[1]+p[3]*SKIN*.5*f));n.append(Vector3(p[2],0,p[3])*f)
		for i in r.size()-1:
			for j in NZ-1:
				var a:=l*r.size()*NZ+i*NZ+j;var b:=a+1;var c:=a+NZ;var dd:=c+1
				if l==0:id.append_array(PackedInt32Array([a,b,c,b,dd,c]))
				else:id.append_array(PackedInt32Array([a,c,b,b,c,dd]))
	var border:=[]
	for j in NZ:border.append(j)
	for i in range(1,r.size()):border.append(i*NZ+NZ-1)
	for j in range(NZ-2,-1,-1):border.append((r.size()-1)*NZ+j)
	for i in range(r.size()-2,0,-1):border.append(i*NZ)
	for k in border.size():
		var a:int=border[k];var b:int=border[(k+1)%border.size()];var off:=r.size()*NZ;var d:=v.size();var normal:Vector3=(v[b]-v[a]).cross(v[a+off]-v[a]).normalized()
		for ix in [a,b,a+off,b+off]:v.append(v[ix]);n.append(normal)
		id.append_array(PackedInt32Array([d,d+2,d+1,d+1,d+2,d+3]))
	var arr:=[];arr.resize(Mesh.ARRAY_MAX);arr[Mesh.ARRAY_VERTEX]=v;arr[Mesh.ARRAY_NORMAL]=n;arr[Mesh.ARRAY_INDEX]=id
	var out:=ArrayMesh.new();out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr);return out
