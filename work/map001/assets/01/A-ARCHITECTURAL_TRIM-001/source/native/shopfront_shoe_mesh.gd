@tool
extends PrimitiveMesh
## Editable cast-stone shopfront pilaster shoe. Dimensions in metres; +Z is the
## public/street face, -Z is the host wall. No displacement texture is needed for
## the moulding, recessed wash, shoulders, rounded corners or local edge losses.
@export var distant: bool = false:
	set(value):
		distant = value
		request_update()

# Four dimensions per station: height, half-width, street projection, corner radius.
# Sequence: seating sole, heel, in-cut neck/quirk, lip, double-curved shoulder,
# recessed finish break, upper cast socket. The top and rear are true flat seats.
const STATIONS = [
	Vector4(0.000,0.243,0.235,0.019), Vector4(0.004,0.247,0.239,0.020),
	Vector4(0.009,0.250,0.242,0.021), Vector4(0.062,0.250,0.242,0.021),
	Vector4(0.068,0.249,0.241,0.022), Vector4(0.071,0.246,0.238,0.022),
	Vector4(0.074,0.240,0.228,0.020), Vector4(0.076,0.232,0.216,0.019),
	Vector4(0.079,0.231,0.214,0.018), Vector4(0.089,0.231,0.214,0.018),
	Vector4(0.092,0.233,0.219,0.019), Vector4(0.094,0.239,0.230,0.020),
	Vector4(0.098,0.241,0.233,0.020), Vector4(0.104,0.241,0.233,0.020),
	Vector4(0.109,0.239,0.230,0.021), Vector4(0.114,0.235,0.225,0.021),
	Vector4(0.121,0.231,0.218,0.022), Vector4(0.134,0.228,0.209,0.022),
	Vector4(0.153,0.223,0.200,0.023), Vector4(0.166,0.217,0.194,0.024),
	Vector4(0.174,0.211,0.189,0.023), Vector4(0.179,0.206,0.186,0.022),
	Vector4(0.184,0.204,0.184,0.020), Vector4(0.191,0.204,0.184,0.019),
	Vector4(0.193,0.201,0.181,0.019), Vector4(0.197,0.201,0.181,0.018),
	Vector4(0.199,0.204,0.184,0.018), Vector4(0.314,0.204,0.184,0.018),
	Vector4(0.318,0.203,0.183,0.018), Vector4(0.320,0.201,0.181,0.017)
]
# Retain at least one station for every genuine lip/undercut; avoid an unrelated
# distant block. Indices are editable rather than a hidden GLB payload.
const COARSE = [0,2,3,5,7,9,12,13,15,17,19,22,23,24,25,26,27,29]
const TEX_METRES = 1.4

func _foot(p: Vector4, arc: int, front: int) -> PackedVector2Array:
	var w: float = p.y
	var d: float = p.z
	var r: float = p.w
	var ring := PackedVector2Array([Vector2(-w,0), Vector2(w,0), Vector2(w,d-r)])
	for n in range(1,arc+1):
		var t := 0.5*PI*float(n)/float(arc)
		ring.append(Vector2(w-r+r*cos(t), d-r+r*sin(t)))
	for n in range(1,front+1):
		ring.append(Vector2(lerpf(w-r, -w+r,float(n)/float(front)), d))
	for n in range(1,arc+1):
		var t := 0.5*PI+0.5*PI*float(n)/float(arc)
		ring.append(Vector2(-w+r+r*cos(t), d-r+r*sin(t)))
	return ring

func _loss(x: float, y: float, x0: float, y0: float, rx: float, ry: float) -> float:
	var q := Vector2((x-x0)/rx, (y-y0)/ry).length()
	return 0.5+0.5*cos(PI*q) if q < 1.0 else 0.0

func _pos(p: Vector4, v: Vector2) -> Vector3:
	var depth := v.y
	var height := p.x
	# Three localized handling/scuff losses in two exposed arrises; rear/floor seats
	# and broad faces are untouched. No random chips/no noise over every edge.
	if not distant and v.y >= p.z-0.00001:
		depth -= 0.0032*_loss(v.x,p.x,-0.142,0.070,0.024,0.008)
		depth -= 0.0017*_loss(v.x,p.x,-0.129,0.070,0.009,0.005)
		depth -= 0.0026*_loss(v.x,p.x,0.087,0.101,0.019,0.009)
	return Vector3(v.x,height,depth)

func _normal_side(a: Vector3,b: Vector3,c: Vector3) -> Vector3:
	return (c-a).cross(b-a).normalized()

func _v(s: SurfaceTool, p: Vector3, uv: Vector2, n: Vector3) -> void:
	s.set_normal(n)
	s.set_uv(uv)
	s.add_vertex(p)

func _create_mesh_array() -> Array:
	var lists: Array = []
	if distant:
		for i in COARSE: lists.append(STATIONS[i])
	else:
		lists.assign(STATIONS)
	var rings: Array = []
	var lengths: Array = []
	var sv := PackedFloat32Array([0.0])
	var side_sv := PackedFloat32Array([0.0])
	var arc: int = 3 if distant else 7
	var span: int = 7 if distant else 42
	for i in range(lists.size()):
		var p: Vector4 = lists[i]
		var foot := _foot(p, arc, span)
		var ring := PackedVector3Array()
		var lenlist := PackedFloat32Array([0.0])
		for v in foot: ring.append(_pos(p,v))
		for j in range(ring.size()):
			lenlist.append(lenlist[-1]+ring[j].distance_to(ring[(j+1)%ring.size()]))
		rings.append(ring)
		lengths.append(lenlist)
		if i:
			var prev: Vector4 = lists[i-1]
			sv.append(sv[-1]+Vector2(p.z-prev.z,p.x-prev.x).length())
			side_sv.append(side_sv[-1]+Vector2(p.y-prev.y,p.x-prev.x).length())
	var count: int = rings[0].size()
	var front_start: int = 2 + arc
	var front_end: int = front_start + span
	var faces: Array = []
	for i in range(lists.size()-1):
		var band := PackedVector3Array()
		for j in range(count):
			var k := (j+1)%count
			var a: Vector3 = rings[i][j]; var b: Vector3 = rings[i][k]
			var c: Vector3 = rings[i+1][k]; var d: Vector3 = rings[i+1][j]
			band.append((_normal_side(a,b,c)+_normal_side(a,c,d)).normalized())
		faces.append(band)
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(faces.size()):
		for j in range(count):
			var k := (j+1)%count
			var jj := [j,k,k,j,k,j]
			var ii := [i,i,i+1,i,i+1,i+1]
			var f: Vector3 = faces[i][j]
			for h in range(6):
				var y: int=ii[h]; var x: int=jj[h]
				var adj := [posmod(x-1,count), x]
				var n := Vector3.ZERO
				for bi in [y-1,y]:
					if bi < 0 or bi >= faces.size(): continue
					for si in adj:
						var candidate: Vector3=faces[bi][si]
						if f.dot(candidate)>0.82: n+=candidate
				n=n.normalized()
				var u: float = lengths[y][count] if x==0 and j==count-1 else lengths[y][x]
				# Anchor the face UV at its middle, NOT the remote rear corner: changing
				# profile perimeters are then not added as horizontal shear across the front.
				var centre: float = 0.5 * (lengths[y][front_start] + lengths[y][front_end])
				var meter_uv := Vector2(u-centre,sv[y])
				# Split the returned side charts at the middle of each rolled corner.
				# Measuring each against its own physical meridian avoids "swept" side pores.
				if j > 0 and j < 2 + (arc+1)/2:
					meter_uv=Vector2(u-lengths[y][1]-.438,side_sv[y])
				elif j >= front_end+(arc+1)/2:
					meter_uv=Vector2(u-lengths[y][count]+.438,side_sv[y])
				if j == 0: # hidden wall seat: planar, metre-for-metre
					var pos:Vector3 = rings[y][x]
					meter_uv = Vector2(pos.x,pos.y)
				_v(s,rings[y][x],meter_uv/TEX_METRES+Vector2(0.743,0.144),n)
	for cap in [0,lists.size()-1]:
		var nn := Vector3.DOWN if cap==0 else Vector3.UP
		var mid := Vector3(0,lists[cap].x,lists[cap].z*0.45)
		for j in range(count):
			var a: Vector3=rings[cap][j]; var b: Vector3=rings[cap][(j+1)%count]
			var vertices := [mid,b,a] if cap==0 else [mid,a,b]
			for pt in vertices:
				_v(s,pt,Vector2(pt.x,pt.z)/TEX_METRES+Vector2(0.5,0.38),nn)
	s.generate_tangents()
	s.index()
	return s.commit_to_arrays()
