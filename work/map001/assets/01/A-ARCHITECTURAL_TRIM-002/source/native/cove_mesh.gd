@tool
extends PrimitiveMesh
## A-ARCHITECTURAL_TRIM-002. A 2m prefabricated plaster wall/ceiling cove.
## +X run, +Y up, +Z room face. Origin = left, lower, rear mounting datum.
@export var distant: bool=false:
	set(v): distant=v;request_update()
@export var inside_left: bool=false:
	set(v): inside_left=v;request_update()
@export var inside_right: bool=false:
	set(v): inside_right=v;request_update()
@export var mirror_run_uv: bool=false:
	set(v): mirror_run_uv=v;request_update()
@export var return_right_to_wall: bool=false:
	set(v): return_right_to_wall=v;request_update()
@export var cap_left: bool=true:
	set(v): cap_left=v;request_update()
@export var cap_right: bool=true:
	set(v): cap_right=v;request_update()
const ReturnUV=preload("cove_return_uv.gd")
const RUN=2.0
const TILE_METRES=2.0
func section() -> PackedVector2Array:
	# (projection,height) in metres. The toe and top rebate are separate physical
	# returns. Rolled lower lip -> concave sweep -> upper shelf -> open shadow groove.
	var a:=PackedVector2Array([Vector2(0,0),Vector2(.012,0),Vector2(.017,.002),Vector2(.019,.005),Vector2(.019,.009),
	Vector2(.017,.012),Vector2(.013,.014),Vector2(.013,.021),Vector2(.016,.023),Vector2(.019,.026),Vector2(.020,.030)])
	var steps:int=5 if distant else 15
	for step in range(1,steps+1):
		var t:=PI*.5*float(step)/steps
		a.append(Vector2(.020+.104*(1.-cos(t)),.030+.104*sin(t)))
	a.append_array(PackedVector2Array([Vector2(.133,.134),Vector2(.139,.136),Vector2(.141,.139),Vector2(.141,.143),
	Vector2(.138,.146),Vector2(.131,.148),Vector2(.131,.157),Vector2(.135,.160),Vector2(.147,.160),
	Vector2(.150,.162),Vector2(.152,.165),Vector2(.152,.181),Vector2(.150,.184),Vector2(0,.184)]))
	return a
func ends(q:Vector2,left:bool)->float:
	return (q.x if inside_left else 0.) if left else (RUN-.152 if return_right_to_wall else (RUN-q.x if inside_right else RUN))
func pos(q:Vector2,left:bool)->Vector3:return Vector3(ends(q,left),q.y,q.x)
func vert(s:SurfaceTool,p:Vector3,n:Vector3,t:Vector2)->void:
	s.set_normal(n);s.set_uv(t);s.add_vertex(p)
func tri(s:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,na:Vector3,nb:Vector3,nc:Vector3,ta:Vector2,tb:Vector2,tc:Vector2)->void:
	# One explicit Godot-clockwise test also covers reversed cap/miter end planes.
	var cr:= (c-a).cross(b-a)
	if cr.length_squared()<1e-22:return # At zero radius the rounded terminal collapses exactly onto the wall.
	var correct:bool=cr.dot(na+nb+nc)>0.
	vert(s,a,na,ta)
	if correct:vert(s,b,nb,tb);vert(s,c,nc,tc)
	else:vert(s,c,nc,tc);vert(s,b,nb,tb)
func _create_mesh_array()->Array:
	var sec:=section();var count:=sec.size();var length:=PackedFloat32Array([0.]);var normals:=PackedVector3Array()
	for i in range(count):
		var delta:Vector2=sec[(i+1)%count]-sec[i]
		length.append(length[-1]+delta.length());normals.append(Vector3(0,-delta.x,delta.y).normalized())
	var s:=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(count):
		var k: int=(i+1)%count
		var nn:Vector3=normals[i];var n0:=nn;var n1:=nn
		var prev:Vector3=normals[posmod(i-1,count)];var nxt:Vector3=normals[k]
		if nn.dot(prev)>.875:n0=(nn+prev).normalized()
		if nn.dot(nxt)>.875:n1=(nn+nxt).normalized()
		var a:=pos(sec[i],true);var b:=pos(sec[i],false);var c:=pos(sec[k],false);var d:=pos(sec[k],true)
		var t0:=length[i]/TILE_METRES+.133;var t1:=length[i+1]/TILE_METRES+.133
		var sign_u:float=-1 if mirror_run_uv else 1
		var ua:=Vector2(sign_u*a.x/TILE_METRES+.27,t0);var ub:=Vector2(sign_u*b.x/TILE_METRES+.27,t0)
		var uc:=Vector2(sign_u*c.x/TILE_METRES+.27,t1);var ud:=Vector2(sign_u*d.x/TILE_METRES+.27,t1)
		tri(s,a,b,c,n0,n0,n1,ua,ub,uc);tri(s,a,c,d,n0,n1,n1,ua,uc,ud)
	# Optional formed termination: the actual calliper cross-section sweeps 90°
	# in plan into the wall, rather than leaving a conspicuous raw flat end.
	if return_right_to_wall:
		var steps:int=3 if distant else 8
		for i in range(count):
			var k: int=(i+1)%count;var q0:=sec[i];var q1:=sec[k]
			var f:Vector3=normals[i];var n0:=f;var n1:=f
			var prev:Vector3=normals[posmod(i-1,count)];var nxt:Vector3=normals[k]
			if f.dot(prev)>.875:n0=(f+prev).normalized()
			if f.dot(nxt)>.875:n1=(f+nxt).normalized()
			for step in range(steps):
				var t0:=.5*PI*step/steps;var t1:=.5*PI*(step+1)/steps
				var pp: Array[Vector3]=[];var np: Array[Vector3]=[];var uvp:Array[Vector2]=[]
				for j in range(4):
					var q:Vector2=q0 if j<2 else q1;var nn:Vector3=n0 if j<2 else n1
					var t:float=t0 if j==0 or j==3 else t1
					pp.append(Vector3(RUN-.152+q.x*sin(t),q.y,q.x*cos(t)))
					np.append(Vector3(nn.z*sin(t),nn.y,nn.z*cos(t)).normalized())
					# Continuous developed shell; fixed starting meridian matches the straight strip.
					var row:int=i if j<2 else k;var column:int=step if j==0 or j==3 else step+1
					var aidx:int=2*(row*(steps+1)+column)
					var uu:float=ReturnUV.FAR[aidx] if distant else ReturnUV.NEAR[aidx]
					var vv:float=ReturnUV.FAR[aidx+1] if distant else ReturnUV.NEAR[aidx+1]
					var wrap:float=RUN-.152+uu
					uvp.append(Vector2((-wrap if mirror_run_uv else wrap)/TILE_METRES+.27,vv/TILE_METRES+.133))
				tri(s,pp[0],pp[1],pp[2],np[0],np[1],np[2],uvp[0],uvp[1],uvp[2])
				tri(s,pp[0],pp[2],pp[3],np[0],np[2],np[3],uvp[0],uvp[2],uvp[3])
	var caps:=Geometry2D.triangulate_polygon(sec)
	for left in [true,false]:
		if (left and not cap_left) or (not left and not cap_right):continue
		var normal:=Vector3(-1,0,1).normalized() if left and inside_left else (Vector3(1,0,1).normalized() if (not left and inside_right) else (Vector3.LEFT if left else Vector3.RIGHT))
		for t in range(0,caps.size(),3):
			var q0:=sec[caps[t]];var q1:=sec[caps[t+1]];var q2:=sec[caps[t+2]]
			if (not left) and return_right_to_wall:
				tri(s,Vector3(RUN-.152+q0.x,q0.y,0),Vector3(RUN-.152+q1.x,q1.y,0),Vector3(RUN-.152+q2.x,q2.y,0),Vector3.FORWARD,Vector3.FORWARD,Vector3.FORWARD,q0/TILE_METRES,q1/TILE_METRES,q2/TILE_METRES)
			else:
				tri(s,pos(q0,left),pos(q1,left),pos(q2,left),normal,normal,normal,q0/TILE_METRES,q1/TILE_METRES,q2/TILE_METRES)
	s.generate_tangents();s.index();return s.commit_to_arrays()
