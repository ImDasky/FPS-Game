@tool
extends MeshInstance3D
## Optional true geometry inspection coupon. Never instance this high LOD across a window.
const NX:=8
const NY:=8
const PX:=0.0014
const PY:=0.0016
const RX:=0.00013
const RY:=0.000145
const LIFT:=0.0001375
const SEGS:=8
const SIDES:=12
func _ready() -> void:
	if mesh==null: build()
func build() -> void:
	var verts:=PackedVector3Array()
	var normals:=PackedVector3Array()
	var uv:=PackedVector2Array()
	var idx:=PackedInt32Array()
	for axis in 2:
		var warp:=axis==0
		var count:int=NX if warp else NY
		var along:int=NY if warp else NX
		var spacing:float=PY if warp else PX
		var radius:float=RX if warp else RY
		for strand in count:
			var start:=verts.size()
			var sign:=1.0 if strand%2==0 else -1.0
			if not warp: sign=-sign
			for step in along*SEGS+1:
				var t:=float(step)/SEGS
				var phase:=PI*(t-0.5)
				var z:=sign*LIFT*cos(phase)
				var dz:float=-sign*LIFT*PI/spacing*sin(phase)
				var center:=Vector3((strand+.5)*PX,t*PY,z) if warp else Vector3(t*PX,(strand+.5)*PY,z)
				var a:=Vector3.RIGHT if warp else Vector3.UP
				var b:=Vector3(0,-dz,1).normalized() if warp else Vector3(dz,0,-1).normalized()
				for si in SIDES:
					var th:=TAU*float(si)/SIDES
					var n:Vector3=a*cos(th)+b*sin(th);var v:Vector3=center+n*radius
					verts.append(v);normals.append(n);uv.append(Vector2(v.x/0.14,v.y/0.16))
				if step==along*SEGS: continue
				for si in SIDES:
					var k:=start+step*SIDES+si;var l:=start+step*SIDES+(si+1)%SIDES
					# Native front faces wind clockwise when viewed from outside.
					idx.append_array(PackedInt32Array([k,l,k+SIDES,l,l+SIDES,k+SIDES]))
			for end in 2:
				var step:int=end*along*SEGS
				var t:float=float(step)/SEGS
				var z:float=sign*LIFT*cos(PI*(t-0.5))
				var dz:float=-sign*LIFT*PI/spacing*sin(PI*(t-0.5))
				var along_axis:=Vector3(0,1,dz).normalized() if warp else Vector3(1,0,dz).normalized()
				var cap_n:Vector3=along_axis*(1.0 if end==1 else -1.0)
				var center:=Vector3((strand+.5)*PX,t*PY,z) if warp else Vector3(t*PX,(strand+.5)*PY,z)
				var ci:=verts.size();verts.append(center);normals.append(cap_n);uv.append(Vector2(center.x/0.14,center.y/0.16))
				for si in SIDES:
					var ref:=start+step*SIDES+si;verts.append(verts[ref]);normals.append(cap_n);uv.append(uv[ref])
				for si in SIDES:
					var ia:=ci+1+si;var ib:=ci+1+(si+1)%SIDES
					if (verts[ia]-center).cross(verts[ib]-center).dot(cap_n)>0:
						idx.append_array(PackedInt32Array([ci,ib,ia]))
					else: idx.append_array(PackedInt32Array([ci,ia,ib]))
	var ar:=[];ar.resize(Mesh.ARRAY_MAX);ar[Mesh.ARRAY_VERTEX]=verts;ar[Mesh.ARRAY_NORMAL]=normals
	ar[Mesh.ARRAY_TEX_UV]=uv;ar[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar)
	var coat:=StandardMaterial3D.new();coat.albedo_color=Color(0.18,0.20,0.19,1)
	coat.roughness=0.48;coat.metallic=0.0;m.surface_set_material(0,coat);mesh=m
