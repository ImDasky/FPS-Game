extends Node3D
## Original distinct three natural weather-rounded cobble cluster on peripheral hardscape.
## Three independent hand-authored macro forms; real existing licensed photo height source
## microrelief, not synthetic random contours or copies of the earlier single rock shapes.
@export var source_relief:=true
@export var has_static_game_collision:=true
const STONE=preload("res://MAT_URB_Stone_Plinth_001.tres")
const GRID="res://civic-natural-rock-drafts/natural-ground-relief-grid.json"
const SPECS=[
 {"name":"LowLens","half_axes":[0.082,0.060],"height":0.067,"radii":[0.55,0.81,0.98,0.95,0.72,0.33,0.07],"outline":[0.94,1.07,0.96,1.03,0.90,1.08,0.97,1.01],"lean_m":[0.008,-0.004],"tilt_m":0.0025,"phase":0.173,"relief_m":0.007,"yaw":0.18,"pack_dir":[0.0,0.0]},
 {"name":"RoundedShoulder","half_axes":[0.101,0.076],"height":0.087,"radii":[0.50,0.77,0.99,1.0,0.80,0.35,0.09],"outline":[1.07,0.88,1.05,0.94,1.02,0.93,1.13,0.98],"lean_m":[-0.013,0.009],"tilt_m":0.0041,"phase":0.449,"relief_m":0.008,"yaw":-0.52,"pack_dir":[1.0,0.14]},
 {"name":"SquatRoundedPebble","half_axes":[0.067,0.061],"height":0.061,"radii":[0.63,0.85,0.95,1.0,0.75,0.43,0.11],"outline":[1.02,0.96,1.09,0.90,0.98,1.05,0.93,1.04],"lean_m":[0.003,0.007],"tilt_m":0.0020,"phase":0.731,"relief_m":0.006,"yaw":0.74,"pack_dir":[0.08,1.0]}
]
var source_grid:Array
var sample_digest:String
var stone_data={}
var _st:SurfaceTool
var _tri:int
func profile(s,t:float)->float:
 var rows=s.radii;var j=min(int(floor(t*(rows.size()-1))),rows.size()-2);var u=t*(rows.size()-1)-j
 return lerpf(rows[j],rows[j+1],smoothstep(0.0,1.0,u))
func outline(s,theta:float)->float:
 var rows=s.outline;var w=fposmod(theta,TAU)/TAU*rows.size();var j=floori(w)%rows.size()
 return lerpf(rows[j],rows[(j+1)%rows.size()],smoothstep(0.0,1.0,w-floor(w)))
func macro(s,theta:float,t:float)->Vector3:
 var r=profile(s,t);var e=outline(s,theta)
 # Independent explicitly authored rounded low profiles with asymmetric leaning top,
 # no copy or scaling of previous Wrenford/Alderfen source forms.
 return Vector3(s.half_axes[0]*r*e*cos(theta)+s.lean_m[0]*t*t,t*s.height+s.tilt_m*t*t*r*cos(theta+.38),s.half_axes[1]*r*e*sin(theta)+s.lean_m[1]*t*t)
func sample(s,x:float,y:float)->float:
 var ix=fposmod(x+s.phase,1.0)*128.0-.5;var iy=fposmod(y+s.phase,1.0)*128.0-.5
 var x0=floori(ix);var y0=floori(iy);var fx=ix-floorf(ix);var fy=iy-floorf(iy)
 var a=float(source_grid[posmod(y0,128)*128+posmod(x0,128)])/65535.0
 var b=float(source_grid[posmod(y0,128)*128+posmod(x0+1,128)])/65535.0
 var c=float(source_grid[posmod(y0+1,128)*128+posmod(x0,128)])/65535.0
 var d=float(source_grid[posmod(y0+1,128)*128+posmod(x0+1,128)])/65535.0
 return lerpf(lerpf(a,b,fx),lerpf(c,d,fx),fy)
func displaced(s,theta:float,t:float)->Vector3:
 var p=macro(s,theta,t)
 if not source_relief or t==0.:return p
 var center=Vector3(s.lean_m[0]*t*t,s.height*.42,s.lean_m[1]*t*t)
 var n=Vector3((p.x-center.x)/s.half_axes[0],(p.y-center.y)/(s.height*.65),(p.z-center.z)/s.half_axes[1]).normalized()
 var w=n.abs();w=Vector3(w.x*w.x,w.y*w.y,w.z*w.z);w/=maxf(w.x+w.y+w.z,1e-8)
 var h=sample(s,p.z,p.y)*w.x+sample(s,p.x,p.z)*w.y+sample(s,p.x,p.y)*w.z
 return p+n*(h-.5)*s.relief_m*smoothstep(0.0,.026,p.y)
func face(a:Vector3,b:Vector3,c:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,dir:Vector3,na:Vector3=Vector3.ZERO,nb:Vector3=Vector3.ZERO,nc:Vector3=Vector3.ZERO):
 var normal=(b-a).cross(c-a).normalized();assert(normal.length_squared()>.9)
 var flip=normal.dot(dir)<0.;if flip:normal=-normal
 var n0=normal if na.length_squared()<.5 or na.dot(normal)<.2 else na
 var n1=normal if nb.length_squared()<.5 or nb.dot(normal)<.2 else nb
 var n2=normal if nc.length_squared()<.5 or nc.dot(normal)<.2 else nc
 _st.set_uv(ua);_st.set_normal(n0);_st.add_vertex(a)
 _st.set_uv(ub if flip else uc);_st.set_normal(n1 if flip else n2);_st.add_vertex(b if flip else c)
 _st.set_uv(uc if flip else ub);_st.set_normal(n2 if flip else n1);_st.add_vertex(c if flip else b);_tri+=1
func tier(s,near:bool,mat:StandardMaterial3D)->MeshInstance3D:
 var sides=48 if near else 20;var bands=24 if near else 10
 var ring=[]
 for i in range(bands+1):
  var row=[];for j in range(sides):row.append(displaced(s,TAU*float(j)/sides,float(i)/bands))
  ring.append(row)
 var normals=[]
 for i in range(bands+1):
  var row=[]
  for j in range(sides):
   var v:Vector3=ring[i][j];var tang:Vector3=ring[i][(j+1)%sides]-ring[i][posmod(j-1,sides)];var rise:Vector3=ring[mini(i+1,bands)][j]-ring[maxi(i-1,0)][j];var n=rise.cross(tang).normalized();var ref=v-Vector3(s.lean_m[0]*.2,s.height*.42,s.lean_m[1]*.2)
   if n.dot(ref)<0.:n=-n
   row.append(n)
  normals.append(row)
 _st=SurfaceTool.new();_st.begin(Mesh.PRIMITIVE_TRIANGLES);_st.set_smooth_group(-1);_tri=0
 for i in range(bands):
  for j in range(sides):
   var k=(j+1)%sides;var a:Vector3=ring[i][j];var b:Vector3=ring[i][k];var c:Vector3=ring[i+1][k];var d:Vector3=ring[i+1][j]
   var avg=(a+b+c+d)*.25;var dir=Vector3(avg.x-s.lean_m[0]*.2,(avg.y-s.height*.42)*.4,avg.z-s.lean_m[1]*.2)
   var u0=Vector2(TAU*s.half_axes[0]*float(j)/sides,float(i)/bands*s.height);var u1=Vector2(TAU*s.half_axes[0]*float(j+1)/sides,float(i)/bands*s.height);var u2=Vector2(u1.x,float(i+1)/bands*s.height);var u3=Vector2(u0.x,u2.y)
   face(a,b,c,u0,u1,u2,dir,normals[i][j],normals[i][k],normals[i+1][k])
   face(a,c,d,u0,u2,u3,dir,normals[i][j],normals[i+1][k],normals[i+1][j])
 var top=Vector3.ZERO;for p in ring[-1]:top+=p
 top/=float(sides);top.y+=.0004
 for j in range(sides):
  var k=(j+1)%sides;var a:Vector3=ring[0][j];var b:Vector3=ring[0][k];var c:Vector3=ring[-1][j];var d:Vector3=ring[-1][k]
  face(Vector3.ZERO,a,b,Vector2.ZERO,Vector2(a.x,a.z),Vector2(b.x,b.z),Vector3.DOWN)
  face(top,c,d,Vector2(top.x,top.z),Vector2(c.x,c.z),Vector2(d.x,d.z),Vector3.UP,Vector3.UP,normals[-1][j],normals[-1][k])
 var m=MeshInstance3D.new();m.name="Near" if near else "Far";_st.generate_tangents();m.mesh=_st.commit();m.mesh.surface_set_material(0,mat);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 m.visibility_range_begin=0. if near else 7.;m.visibility_range_end=7. if near else 0.
 return m
func plan_hull(node:Node3D)->PackedVector2Array:
 var pt=PackedVector2Array();var rot=Basis(Vector3.UP,node.rotation.y)
 for name in ["Near","Far"]:
  var m=node.get_node(name).mesh as ArrayMesh;var v=m.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
  for p in v:var q=rot*p;pt.append(Vector2(q.x,q.z))
 return Geometry2D.convex_hull(pt)
func shifted(p:PackedVector2Array,d:Vector2)->PackedVector2Array:
 var q=PackedVector2Array();for x in p:q.append(x+d)
 return q
func inte(p,axis):
 var a=INF;var b=-INF;for x in p:var y=x.dot(axis);a=min(a,y);b=max(b,y)
 return Vector2(a,b)
func sep(a,b)->float:
 var best=-INF
 for p in [a,b]:
  for j in range(p.size()-1):
   var e=p[j+1]-p[j];if e.length_squared()<1e-14:continue
   var n=Vector2(-e.y,e.x).normalized();var x=inte(a,n);var y=inte(b,n);best=max(best,max(x.x-y.y,y.x-x.y))
 return best
func separation(candidate,prior):
 var d=INF;for q in prior:d=min(d,sep(candidate,q))
 return d
func _ready():
 var data=JSON.parse_string(FileAccess.get_file_as_string(GRID));assert(data.original_sha256=="18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200")
 source_grid=data.grid_uint16;assert(source_grid.size()==16384);var raw=PackedByteArray();raw.resize(source_grid.size()*2)
 for i in range(source_grid.size()):raw.encode_u16(i*2,int(source_grid[i]))
 var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(raw);sample_digest=hash.finish().hex_encode();assert(sample_digest==data.raw_grid_sha256 and sample_digest=="8190ba355c167f493945f87e20440e145ff20346921eeb0117699e327972f63c")
 var nodes=[];var prior=[]
 for s in SPECS:
  var mat=STONE.duplicate()as StandardMaterial3D;mat.uv1_triplanar=true;mat.uv1_world_triplanar=false;mat.uv1_offset=Vector3.ONE*s.phase
  var n=Node3D.new();n.name=s.name;n.rotation.y=s.yaw;add_child(n);var near=tier(s,true,mat);var far=tier(s,false,mat);n.add_child(near);n.add_child(far);var bounds=near.mesh.get_aabb().merge(far.mesh.get_aabb());near.custom_aabb=bounds;far.custom_aabb=bounds;nodes.append(n)
  var hull=plan_hull(n);var c=Vector2.ZERO;for j in range(hull.size()-1):c+=hull[j]
  c/=float(hull.size()-1);var offset=-c;var base=shifted(hull,offset)
  if not prior.is_empty():
   var dir=Vector2(s.pack_dir[0],s.pack_dir[1]).normalized();var maxlim=0.;var m=inte(base,dir)
   for p in prior:maxlim=max(maxlim,inte(p,dir).y-m.x+.0065)
   var lo=0.;var hi=maxlim;assert(separation(shifted(base,dir*hi),prior)>=.0059)
   for j in range(36):
    var d=(lo+hi)*.5;if separation(shifted(base,dir*d),prior)>=.006:hi=d
    else:lo=d
   offset+=dir*hi
  n.position=Vector3(offset.x,0.,offset.y);prior.append(shifted(hull,offset))
 var bb=Rect2(prior[0][0],Vector2.ZERO);for h in prior:for q in h:bb=bb.expand(q)
 var center=bb.get_center()
 for n in nodes:n.position-=Vector3(center.x,0.,center.y)
 var body:StaticBody3D
 if has_static_game_collision:
  body=StaticBody3D.new();body.name="StaticCobbleClusterProxy";body.collision_layer=1;body.collision_mask=0;add_child(body)
 for n in nodes:
  var m=n.get_node("Near").mesh;var f=n.get_node("Far").mesh;stone_data[n.name]={"near_triangles":m.get_faces().size()/3,"far_triangles":f.get_faces().size()/3,"actual_local_position_m":[n.position.x,n.position.y,n.position.z],"yaw_rad":n.rotation.y}
  if has_static_game_collision:
   var col=CollisionShape3D.new();col.name=n.name+"Convex";col.shape=f.create_convex_shape();col.transform=n.transform;body.add_child(col)
