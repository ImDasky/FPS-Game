extends Node3D
## ORIGINAL EDITABLE FICTIONAL GAME-ART FAMILY; decorative static meshes only.
## These are NOT protective barriers or engineering specifications.
enum Style { DIAMOND_OPENWORK, PIERCED_MEDALLIONS, HORIZONTAL_VANES }
@export var style: Style = Style.DIAMOND_OPENWORK
@export var terminal_only: bool = false
const WIDTH=2.0
const HEIGHT=0.966
const FINISH=preload("res://MAT_URB_Zinc_Weathered_001.tres")
var part_records: Dictionary={}
var _current:SurfaceTool
var _ntri:int
var _part_records:Array
func _face(p0:Vector3,p1:Vector3,p2:Vector3,t0:Vector2,t1:Vector2,t2:Vector2)->void:
 var n=(p1-p0).cross(p2-p0).normalized()
 assert(n.length_squared()>0.9)
 # Godot clockwise triangle, explicit actual outward authored normal.
 _current.set_normal(n)
 _current.set_uv(t0)
 _current.add_vertex(p0)
 _current.set_normal(n)
 _current.set_uv(t2)
 _current.add_vertex(p2)
 _current.set_normal(n)
 _current.set_uv(t1)
 _current.add_vertex(p1)
 _ntri+=1
func _outline(w:float,t:float,r:float)->Array[Vector2]:
 var x=w*0.5
 var y=t*0.5
 if r==0.0:return [Vector2(-x,-y),Vector2(x,-y),Vector2(x,y),Vector2(-x,y)]
 return [Vector2(-x+r,-y),Vector2(x-r,-y),Vector2(x,-y+r),Vector2(x,y-r),Vector2(x-r,y),Vector2(-x+r,y),Vector2(-x,y-r),Vector2(-x,-y+r)]
func _beveled_part(label:String,a:Vector3,b:Vector3,w:float,t:float,near:bool,roll:float=0.0)->void:
 var d=(b-a).normalized()
 var u=d.cross(Vector3.FORWARD).normalized()
 if u.length_squared()<0.5:u=d.cross(Vector3.RIGHT).normalized()
 u=u.rotated(d,roll)
 var v=d.cross(u).normalized()
 var L=a.distance_to(b)
 var bevel=minf(minf(w,t)*0.16,L*0.16) if near else 0.0
 var poly=_outline(w,t,bevel)
 var steps:Array=[0.0,bevel,L-bevel,L] if near else [0.0,L]
 var rings:Array=[]
 var bounds=AABB(a,Vector3.ZERO)
 var first=true
 var start_tri=_ntri
 var perimeter:Array[float]=[0.0]
 for i in range(poly.size()):perimeter.append(perimeter[-1]+poly[i].distance_to(poly[(i+1)%poly.size()]))
 for k in range(steps.size()):
  var ring:Array[Vector3]=[]
  # End shoulders recess the end outline while preserving exact centered mating plane.
  var shrink=0.76 if near and (k==0 or k==steps.size()-1) else 1.0
  for xy in poly:
   var p=a+d*steps[k]+u*xy.x*shrink+v*xy.y*shrink
   ring.append(p)
   if first:bounds=AABB(p,Vector3.ZERO);first=false
   else:bounds=bounds.expand(p)
  rings.append(ring)
 for k in range(rings.size()-1):
  for i in range(poly.size()):
   var j=(i+1)%poly.size()
   var f0=Vector2(perimeter[i],steps[k]);var f1=Vector2(perimeter[i+1],steps[k]);var f2=Vector2(perimeter[i+1],steps[k+1]);var f3=Vector2(perimeter[i],steps[k+1])
   _face(rings[k][i],rings[k][j],rings[k+1][j],f0,f1,f2)
   _face(rings[k][i],rings[k+1][j],rings[k+1][i],f0,f2,f3)
 for i in range(poly.size()):
  var j=(i+1)%poly.size()
  _face(a,rings[0][j],rings[0][i],Vector2.ZERO,poly[j],poly[i])
  _face(b,rings[-1][i],rings[-1][j],Vector2.ZERO,poly[i],poly[j])
 _part_records.append({"name":label,"triangles":_ntri-start_tri,"first_triangle":start_tri,"a":[a.x,a.y,a.z],"b":[b.x,b.y,b.z],"bounds":[[bounds.position.x,bounds.position.y,bounds.position.z],[bounds.end.x,bounds.end.y,bounds.end.z]]})
func part(label:String,a:Vector3,b:Vector3,w:float,t:float,near:bool,roll:float=0.0)->void:
 _beveled_part(label,a,b,w,t,near,roll)
func _shared_post(near:bool)->void:
 part("Physical shoe",Vector3(0,0,0),Vector3(0,0.018,0),0.112,0.104,near)
 part("Formed decorative upright",Vector3(0,0.018,0),Vector3(0,0.936,0),0.048,0.046,near)
 part("Pressed shallow crown",Vector3(0,0.936,0),Vector3(0,HEIGHT,0),0.054,0.052,near)
func _edge_frame(near:bool)->void:
 part("Continuous lower decorative frame",Vector3(0.024,0.135,0),Vector3(1.976,0.135,0),0.044,0.034,near)
 part("Continuous upper decorative frame",Vector3(0.024,0.870,0),Vector3(1.976,0.870,0),0.044,0.034,near)
func _diamond(near:bool)->void:
 # Rhombic openwork motifs: real open center, no flat opacity masks.
 for i in range(4):
  var x=0.055+0.48*i
  var p=[Vector3(x,0.5025,0),Vector3(x+0.2225,0.848,0),Vector3(x+0.445,0.5025,0),Vector3(x+0.2225,0.157,0)]
  for j in range(4):part("Rhombus %d leg %d"%[i,j],p[j],p[(j+1)%4],0.028,0.021,near)
  if i<3:part("Openwork bridging note %d"%i,p[2],Vector3(x+0.48,0.5025,0),0.026,0.021,near)
 part("Entry openwork bridge",Vector3(0.024,0.5025,0),Vector3(0.055,0.5025,0),0.026,0.021,near)
 part("Exit openwork bridge",Vector3(1.94,0.5025,0),Vector3(1.976,0.5025,0),0.026,0.021,near)
func _medallions(near:bool)->void:
 # Square cast-cell appearance: actual open recesses made from closed independent parts.
 # Distinct from closely spaced vertical slats. Every cell has a genuine through opening.
 for k in range(3):
  var xl=0.073+k*0.625
  var xr=xl+0.604
  for row in range(2):
   var y0=0.18+row*0.325
   var y1=y0+0.30
   var p=[Vector3(xl,y0,0),Vector3(xr,y0,0),Vector3(xr,y1,0),Vector3(xl,y1,0)]
   for j in range(4):part("Pierced cell %d:%d rim %d"%[k,row,j],p[j],p[(j+1)%4],0.053,0.041,near)
  part("Cell %d lower frame web"%k,Vector3(xl,0.135,0),Vector3(xl,0.18,0),0.039,0.039,near)
  part("Cell %d upper frame web"%k,Vector3(xr,0.805,0),Vector3(xr,0.870,0),0.039,0.039,near)
  if k<2:part("Cell boundary relief tie %d"%k,Vector3(xr,0.4925,0),Vector3(xl+0.625,0.4925,0),0.038,0.036,near)
 part("Entry plaque mount",Vector3(0.024,0.33,0),Vector3(0.073,0.33,0),0.04,0.04,near)
 part("Exit plaque mount",Vector3(1.927,0.655,0),Vector3(1.976,0.655,0),0.04,0.04,near)
func _vanes(near:bool)->void:
 # Broad shallow overlapping-looking, open horizontal rolled blades.
 # Fictional static sight-screen styling; no operative mechanism.
 for i in range(5):
  var y=0.23+i*0.137
  part("Horizontal inclined decorative vane %d"%i,Vector3(0.024,y,0),Vector3(1.976,y,0),0.105,0.018,near,-0.48)
  part("Vane %d lower rolled-edge read"%i,Vector3(0.024,y-0.035,0.021),Vector3(1.976,y-0.035,0.021),0.017,0.015,near)
func _tier(near:bool)->MeshInstance3D:
 _current=SurfaceTool.new()
 _current.begin(Mesh.PRIMITIVE_TRIANGLES)
 _current.set_smooth_group(-1)
 _ntri=0
 _part_records=[]
 _shared_post(near)
 if not terminal_only:
  _edge_frame(near)
  match style:
   Style.DIAMOND_OPENWORK:_diamond(near)
   Style.PIERCED_MEDALLIONS:_medallions(near)
   Style.HORIZONTAL_VANES:_vanes(near)
 _current.generate_tangents()
 # Deliberately non-indexed, all closed component triangles retained for native audit.
 var m=_current.commit()
 m.surface_set_material(0,FINISH)
 var mesh=MeshInstance3D.new()
 var label="Near" if near else "Far"
 mesh.name=label
 mesh.mesh=m
 mesh.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 if near:mesh.visibility_range_end=14.0
 else:mesh.visibility_range_begin=14.0
 part_records[label]=_part_records.duplicate(true)
 add_child(mesh)
 return mesh
func _ready()->void:
 var n=_tier(true)
 var f=_tier(false)
 var a=n.mesh.get_aabb().merge(f.mesh.get_aabb())
 n.custom_aabb=a;f.custom_aabb=a
 var next=Marker3D.new()
 next.name="NextSharedPost";next.position=Vector3(WIDTH,0,0);add_child(next)
 var base=Marker3D.new();base.name="EntryGridPost";add_child(base)
 # Explicit simplified actual game prop player collision proxy; decorative only.
 var body=StaticBody3D.new();body.name="SimplifiedStaticPlayerBarrier"
 body.collision_layer=1;body.collision_mask=0;add_child(body)
 var cs=CollisionShape3D.new();var b=BoxShape3D.new()
 b.size=Vector3(0.112 if terminal_only else 2.032,HEIGHT,0.112)
 cs.shape=b;cs.position=Vector3(0.0 if terminal_only else 0.968,HEIGHT*0.5,0)
 body.add_child(cs)
