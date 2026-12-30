extends Node3D
## Original inert closed facade sculpture family, solely fictional game art.
## No passages, services, real fittings, electrical/plumbing function, or engineering.
enum Form { TRIPLE_SCULPTURE, RIBBED_SWAG, FLATTENED_OFFSET }
@export var form: Form = Form.TRIPLE_SCULPTURE
const FINISH=preload("res://MAT_URB_Zinc_Weathered_001.tres")
var part_records:Dictionary={}
var pads:Array[Vector2]=[]
var _st:SurfaceTool
var _count:int
var _records:Array
func _face(a:Vector3,b:Vector3,c:Vector3,ua:Vector2,ub:Vector2,uc:Vector2)->void:
 var n=(b-a).cross(c-a).normalized()
 assert(n.length_squared()>0.9)
 _st.set_normal(n);_st.set_uv(ua);_st.add_vertex(a)
 _st.set_normal(n);_st.set_uv(uc);_st.add_vertex(c)
 _st.set_normal(n);_st.set_uv(ub);_st.add_vertex(b)
 _count+=1
func _sweep(label:String,centers:Array[Vector3],radii:Array[Vector2],n:int)->void:
 var rings:Array=[]
 var dist:Array[float]=[0.0]
 var first=_count
 var bounds=AABB(centers[0],Vector3.ZERO)
 for i in range(centers.size()):
  var direction=(centers[mini(i+1,centers.size()-1)]-centers[maxi(i-1,0)]).normalized()
  var u=Vector3.BACK.cross(direction).normalized()
  if u.length_squared()<0.5:u=Vector3.UP.cross(direction).normalized()
  var v=direction.cross(u).normalized()
  var ring:Array[Vector3]=[]
  for j in range(n):
   var a=TAU*float(j)/float(n)
   var p=centers[i]+u*cos(a)*radii[i].x+v*sin(a)*radii[i].y
   ring.append(p);bounds=bounds.expand(p)
  rings.append(ring)
  if i>0:dist.append(dist[-1]+centers[i].distance_to(centers[i-1]))
 for i in range(rings.size()-1):
  for j in range(n):
   var k=(j+1)%n
   var y0=TAU*0.03*float(j)/float(n);var y1=TAU*0.03*float(j+1)/float(n)
   var v0=Vector2(dist[i],y0);var v1=Vector2(dist[i],y1);var v2=Vector2(dist[i+1],y1);var v3=Vector2(dist[i+1],y0)
   _face(rings[i][j],rings[i][k],rings[i+1][k],v0,v1,v2)
   _face(rings[i][j],rings[i+1][k],rings[i+1][j],v0,v2,v3)
 for j in range(n):
  var k=(j+1)%n
  var aa=TAU*float(j)/float(n);var bb=TAU*float(k)/float(n)
  var A=Vector2(cos(aa),sin(aa));var B=Vector2(cos(bb),sin(bb))
  _face(centers[0],rings[0][k],rings[0][j],Vector2.ZERO,B*radii[0],A*radii[0])
  _face(centers[-1],rings[-1][j],rings[-1][k],Vector2.ZERO,A*radii[-1],B*radii[-1])
 _records.append({"name":label,"start":first,"triangles":_count-first,"ring_count":rings.size(),"sides":n,"bounds":[[bounds.position.x,bounds.position.y,bounds.position.z],[bounds.end.x,bounds.end.y,bounds.end.z]]})
func _line(name:String,a:Vector3,b:Vector3,u:float,v:float,n:int,near:bool)->void:
 var d=(b-a).normalized()
 var shoulder=minf(0.003,a.distance_to(b)*0.2)
 # Avoid typed conditional array ambiguity: explicitly populate typed real points.
 var c:Array[Vector3]=[]
 var r:Array[Vector2]=[]
 c.append(a);r.append(Vector2(u,v)*0.76 if near else Vector2(u,v))
 if near:
  c.append(a+d*shoulder);r.append(Vector2(u,v))
  c.append(b-d*shoulder);r.append(Vector2(u,v))
 c.append(b);r.append(Vector2(u,v)*0.76 if near else Vector2(u,v))
 _sweep(name,c,r,n)
func _pad(p:Vector2,n:int,near:bool,stem_depth:float)->void:
 _line("Closed wall seat",Vector3(p.x,p.y,0.0),Vector3(p.x,p.y,0.014),0.036,0.046,n,near)
 _line("Solid decorative connector",Vector3(p.x,p.y,0.014),Vector3(p.x,p.y,stem_depth),0.024,0.024,n,near)
func _triple(n:int,near:bool)->void:
 pads=[Vector2(-0.29,0),Vector2(0.27,0)]
 for p in pads:
  _pad(p,n,near,0.055)
  _line("Shared sculpted vertical mounting strip",Vector3(p.x,-0.10,0.048),Vector3(p.x,0.10,0.048),0.018,0.017,n,near)
 for strand in range(3):
  var c:Array[Vector3]=[];var r:Array[Vector2]=[]
  var steps=12 if near else 6
  var xl=-0.44+strand*0.021;var xr=0.42-strand*0.023
  for i in range(steps+1):
   var t=float(i)/float(steps)
   c.append(Vector3(lerpf(xl,xr,t),(strand-1)*0.068+sin(t*PI)*0.008,0.074))
   r.append(Vector2(0.021,0.023))
  _sweep("Separate solid strand %d with sealed ends"%strand,c,r,n)
func _swag_y(x:float)->float:return 0.043-0.081*(1.0-pow(x/0.42,2.0))
func _swag(n:int,near:bool)->void:
 pads=[Vector2(-0.315,_swag_y(-0.315)),Vector2(0.315,_swag_y(0.315))]
 for p in pads:_pad(p,n,near,0.061)
 var c:Array[Vector3]=[];var r:Array[Vector2]=[]
 var steps=48 if near else 24
 for i in range(steps+1):
  var x=lerpf(-0.42,0.42,float(i)/float(steps))
  c.append(Vector3(x,_swag_y(x),0.076))
  var radius=0.035 if i%2==0 else 0.024
  r.append(Vector2(radius,radius))
 _sweep("Single sealed sculpted corrugated droop",c,r,n)
func _offset_y(x:float)->float:return 0.077*sin((x/0.43)*PI*0.5)
func _offset(n:int,near:bool)->void:
 pads=[Vector2(-0.31,_offset_y(-0.31)),Vector2(0.31,_offset_y(0.31))]
 for p in pads:_pad(p,n,near,0.075)
 var c:Array[Vector3]=[];var r:Array[Vector2]=[]
 var steps=24 if near else 8
 for i in range(steps+1):
  var x=lerpf(-0.43,0.43,float(i)/float(steps))
  c.append(Vector3(x,_offset_y(x),0.071))
  r.append(Vector2(0.047,0.020))
 _sweep("Broad flattened closed oval sweep",c,r,n)
 for x in [-0.37,0.37]:
  var pc:Array[Vector3]=[];var pr:Array[Vector2]=[]
  for j in range(3):
   var xx=x+(j-1)*0.012
   pc.append(Vector3(xx,_offset_y(xx),0.071))
   pr.append(Vector2(0.052,0.026 if j==1 else 0.023))
  _sweep("Raised decorative pressed band",pc,pr,n)
func _tier(near:bool)->MeshInstance3D:
 _st=SurfaceTool.new();_st.begin(Mesh.PRIMITIVE_TRIANGLES)
 _st.set_smooth_group(-1);_count=0;_records=[]
 var n=16 if near else 8
 match form:
  Form.TRIPLE_SCULPTURE:_triple(n,near)
  Form.RIBBED_SWAG:_swag(n,near)
  Form.FLATTENED_OFFSET:_offset(n,near)
 _st.generate_tangents()
 var mesh=MeshInstance3D.new()
 mesh.mesh=_st.commit();mesh.mesh.surface_set_material(0,FINISH)
 mesh.name="Near" if near else "Far"
 mesh.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 if near:mesh.visibility_range_end=12.0
 else:mesh.visibility_range_begin=12.0
 part_records[str(mesh.name)]=_records.duplicate(true)
 add_child(mesh);return mesh
func _ready()->void:
 var a=_tier(true);var b=_tier(false)
 var bounds=a.mesh.get_aabb().merge(b.mesh.get_aabb())
 a.custom_aabb=bounds;b.custom_aabb=bounds
 # Intentionally inert fixed above-eye scene art. No collision/light/scripts for machinery.
