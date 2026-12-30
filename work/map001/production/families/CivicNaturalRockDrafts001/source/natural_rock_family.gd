extends Node3D
## Two original natural-rock peripheral hardscape decoration candidates.
## No synthetic noise as physical microgeometry: exact retained photogrammetry height sampling.
enum Form { WATERWORN_COBBLE, UPRIGHT_WEATHERED_STONE }
@export var form:Form=Form.WATERWORN_COBBLE
@export var source_relief:=true
@export var has_static_game_collision:=true
const STONE=preload("res://MAT_URB_Stone_Plinth_001.tres")
const GRID="res://civic-natural-rock-drafts/natural-ground-relief-grid.json"
var samples:Array
var sample_digest:String
var _material:StandardMaterial3D
var _st:SurfaceTool
var _tri:int
var mesh_records:Dictionary={}
# Explicit hand-authored broad wear contours. Not random rock presets or copied scans.
const COBBLE_PROFILE=[[0.0,0.54],[0.018,0.72],[0.041,0.92],[0.075,1.0],[0.111,0.94],[0.141,0.76],[0.166,0.49],[0.180,0.19],[0.184,0.04]]
const UPRIGHT_PROFILE=[[0.0,0.61],[0.035,0.86],[0.103,0.98],[0.178,1.0],[0.245,0.91],[0.31,0.76],[0.353,0.53],[0.37,0.24],[0.377,0.075]]
const CLEAVAGE_OUTLINE=[Vector2(0.93,0.03),Vector2(0.77,0.69),Vector2(0.06,0.90),Vector2(-0.72,0.72),Vector2(-1.0,0.04),Vector2(-0.83,-0.61),Vector2(-0.08,-0.99),Vector2(0.70,-0.73)]
func _offset()->float:return 0.283 if form==Form.WATERWORN_COBBLE else 0.617
func _height()->float:return 0.184 if form==Form.WATERWORN_COBBLE else 0.377
func _radius_at(h:float)->float:
 var p=COBBLE_PROFILE if form==Form.WATERWORN_COBBLE else UPRIGHT_PROFILE
 for i in range(p.size()-1):
  if h<=p[i+1][0]:
   var t=clampf((h-p[i][0])/(p[i+1][0]-p[i][0]),0.0,1.0)
   if form==Form.WATERWORN_COBBLE:t=smoothstep(0.0,1.0,t)
   return lerpf(p[i][1],p[i+1][1],t)
 return p[-1][1]
func _macro(theta:float,t:float)->Vector3:
 var h=t*_height();var radius=_radius_at(h)
 if form==Form.WATERWORN_COBBLE:
  var e=1.0+0.085*cos(theta*2.0+0.38)+0.044*sin(theta*3.0-0.5)
  var skew=0.019*t*t
  return Vector3(0.176*radius*e*cos(theta)+skew,h+0.007*t*t*radius*sin(theta+0.38),0.138*radius*(1.0+0.056*sin(theta*2.0-0.5))*sin(theta)-0.013*t)
 # Distinct polygonal cleavage broad faces, inclined shoulders, lean in upper portion.
 var walk=theta/TAU*CLEAVAGE_OUTLINE.size();var i=floori(walk)%CLEAVAGE_OUTLINE.size()
 var outline=CLEAVAGE_OUTLINE[i].lerp(CLEAVAGE_OUTLINE[(i+1)%CLEAVAGE_OUTLINE.size()],walk-floorf(walk))
 return Vector3(outline.x*0.132*radius+0.030*t*t,h+outline.x*0.018*t*t*radius+outline.y*0.009*t*radius,outline.y*0.109*radius-0.018*t*t)
func _sample(x:float,y:float)->float:
 var ix=(fposmod(x+_offset(),1.0)*128.0)-0.5;var iy=(fposmod(y+_offset(),1.0)*128.0)-0.5
 var x0=floori(ix);var y0=floori(iy);var fx=ix-floorf(ix);var fy=iy-floorf(iy)
 var a=float(samples[posmod(y0,128)*128+posmod(x0,128)])/65535.0
 var b=float(samples[posmod(y0,128)*128+posmod(x0+1,128)])/65535.0
 var c=float(samples[posmod(y0+1,128)*128+posmod(x0,128)])/65535.0
 var d=float(samples[posmod(y0+1,128)*128+posmod(x0+1,128)])/65535.0
 return lerpf(lerpf(a,b,fx),lerpf(c,d,fx),fy)
func _displaced(theta:float,t:float)->Vector3:
 var p=_macro(theta,t)
 if not source_relief or t==0.0:return p
 # actual macro normal approximate for metric blended projection; real source-derived mesh offset.
 var ctr=Vector3(0.019*t*t if form==Form.WATERWORN_COBBLE else 0.030*t*t,_height()*0.43,-0.012*t)
 var normal=Vector3((p.x-ctr.x)/0.17,(p.y-ctr.y)/_height(),(p.z-ctr.z)/0.14).normalized()
 var w=normal.abs();w=Vector3(w.x*w.x,w.y*w.y,w.z*w.z);w/=maxf(w.x+w.y+w.z,1e-8)
 var height=_sample(p.z,p.y)*w.x+_sample(p.x,p.z)*w.y+_sample(p.x,p.y)*w.z
 var amount=(height-0.5)*0.008*smoothstep(0.0,0.055,p.y)
 return p+normal*amount
func _face(a:Vector3,b:Vector3,c:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,dir:Vector3,na:Vector3=Vector3.ZERO,nb:Vector3=Vector3.ZERO,nc:Vector3=Vector3.ZERO)->void:
 var normal=(b-a).cross(c-a).normalized()
 assert(normal.length_squared()>0.9)
 var flip=normal.dot(dir)<0.0
 if flip:normal=-normal
 var n0=normal if na.length_squared()<0.5 or na.dot(normal)<0.2 else na
 var n1=normal if nb.length_squared()<0.5 or nb.dot(normal)<0.2 else nb
 var n2=normal if nc.length_squared()<0.5 or nc.dot(normal)<0.2 else nc
 _st.set_uv(ua);_st.set_normal(n0);_st.add_vertex(a)
 _st.set_uv(ub if flip else uc);_st.set_normal(n1 if flip else n2);_st.add_vertex(b if flip else c)
 _st.set_uv(uc if flip else ub);_st.set_normal(n2 if flip else n1);_st.add_vertex(c if flip else b)
 _tri+=1
func _tier(near:bool)->MeshInstance3D:
 var sides=64 if near else 24
 var bands=28 if near else 12
 var ring:Array=[]
 for i in range(bands+1):
  var t=float(i)/float(bands)
  var row:Array[Vector3]=[]
  for j in range(sides):row.append(_displaced(TAU*float(j)/float(sides),t))
  ring.append(row)
 # Native decoded smooth normals for waterworn stone. Upright deliberately retains large cleavage face structure.
 var normals:Array=[]
 for i in range(bands+1):
  var nr:Array[Vector3]=[]
  for j in range(sides):
   var tang:Vector3=ring[i][(j+1)%sides]-ring[i][posmod(j-1,sides)]
   var vert:Vector3=ring[mini(i+1,bands)][j]-ring[maxi(i-1,0)][j]
   var n=vert.cross(tang).normalized()
   var ref=Vector3(ring[i][j].x,ring[i][j].y-_height()*0.43,ring[i][j].z)
   if n.dot(ref)<0:n=-n
   nr.append(n)
  normals.append(nr)
 _st=SurfaceTool.new();_st.begin(Mesh.PRIMITIVE_TRIANGLES);_st.set_smooth_group(-1);_tri=0
 for i in range(bands):
  for j in range(sides):
   var k=(j+1)%sides
   var a:Vector3=ring[i][j];var b:Vector3=ring[i][k];var c:Vector3=ring[i+1][k];var d:Vector3=ring[i+1][j]
   var du=Vector3((a.x+b.x+c.x+d.x)*0.25,0,(a.z+b.z+c.z+d.z)*0.25)
   # Upper/inclined broad face direction; rock cap handled separately.
   du.y=((a.y+b.y+c.y+d.y)*0.25-_height()*0.43)*0.4
   var u0=Vector2(TAU*0.14*float(j)/sides,float(i)/bands*_height());var u1=Vector2(TAU*0.14*float(j+1)/sides,float(i)/bands*_height())
   var u2=Vector2(u1.x,float(i+1)/bands*_height());var u3=Vector2(u0.x,u2.y)
   _face(a,b,c,u0,u1,u2,du,normals[i][j],normals[i][k],normals[i+1][k])
   _face(a,c,d,u0,u2,u3,du,normals[i][j],normals[i+1][k],normals[i+1][j])
 var top=Vector3.ZERO
 for q in ring[-1]:top+=q
 top/=float(sides)
 for j in range(sides):
  var k=(j+1)%sides;var a:Vector3=ring[0][j];var b:Vector3=ring[0][k]
  _face(Vector3.ZERO,a,b,Vector2.ZERO,Vector2(a.x,a.z),Vector2(b.x,b.z),Vector3.DOWN)
  var c:Vector3=ring[-1][j];var d:Vector3=ring[-1][k]
  _face(top,c,d,Vector2(top.x,top.z),Vector2(c.x,c.z),Vector2(d.x,d.z),Vector3.UP,normals[-1][j],normals[-1][j],normals[-1][k])
 var m=MeshInstance3D.new();m.name="Near" if near else "Far"
 _st.generate_tangents();m.mesh=_st.commit();m.mesh.surface_set_material(0,_material)
 m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 if near:m.visibility_range_end=10.0
 else:m.visibility_range_begin=10.0
 mesh_records[str(m.name)]={"triangles":_tri,"physical_sides":sides,"physical_vertical_bands":bands}
 add_child(m);return m
func _ready()->void:
 var raw=JSON.parse_string(FileAccess.get_file_as_string(GRID))
 assert(raw.original_sha256=="18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200")
 samples=raw.grid_uint16;sample_digest=raw.raw_grid_sha256
 assert(samples.size()==16384)
 _material=STONE.duplicate()
 _material.uv1_triplanar=true;_material.uv1_world_triplanar=false
 _material.uv1_offset=Vector3.ONE*_offset()
 var a=_tier(true);var b=_tier(false)
 var bounds=a.mesh.get_aabb().merge(b.mesh.get_aabb());a.custom_aabb=bounds;b.custom_aabb=bounds
 if has_static_game_collision:
  var body=StaticBody3D.new();body.name="StaticRockSceneProxy";body.collision_layer=1;body.collision_mask=0
  add_child(body)
  var shape=CollisionShape3D.new();shape.shape=b.mesh.create_convex_shape();body.add_child(shape)
