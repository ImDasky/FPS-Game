extends Node3D
## Fictional decorative urban sculpture family. Not real-world protective or structural design.
enum Style { LAYERED_LEDGE, PIERCED_CELLS }
@export var style:Style=Style.LAYERED_LEDGE
const CAST=preload("res://MAT_URB_Concrete_Cast_001.tres")
const LENGTH=2.0
const SEATS=[0.25,0.90,1.55]
var part_records:Dictionary={}
var _st:SurfaceTool
var _records:Array
var _ct:int
func _face(a:Vector3,b:Vector3,c:Vector3,u:Vector2,v:Vector2,w:Vector2,dir:Vector3=Vector3.ZERO)->void:
 var normal=(b-a).cross(c-a).normalized()
 assert(normal.length_squared()>0.9)
 # Orient actual triangle toward authored exterior if given, Godot clockwise.
 var flip=dir.length_squared()>0.0 and normal.dot(dir)<0.0
 if flip:normal=-normal
 _st.set_normal(normal);_st.set_uv(u);_st.add_vertex(a)
 _st.set_normal(normal);_st.set_uv(v if flip else w);_st.add_vertex(b if flip else c)
 _st.set_normal(normal);_st.set_uv(w if flip else v);_st.add_vertex(c if flip else b)
 _ct+=1
func _record(label:String,start:int,kind:String)->void:_records.append({"name":label,"start":start,"triangles":_ct-start,"kind":kind})
func _outline(w:float,d:float,n:int)->PackedVector2Array:
 var a=w*0.5;var b=d*0.5
 if n==4:return PackedVector2Array([Vector2(-a,-b),Vector2(a,-b),Vector2(a,b),Vector2(-a,b)])
 var c=minf(w,d)*0.14
 return PackedVector2Array([Vector2(-a+c,-b),Vector2(a-c,-b),Vector2(a,-b+c),Vector2(a,b-c),Vector2(a-c,b),Vector2(-a+c,b),Vector2(-a,b-c),Vector2(-a,-b+c)])
func _foot(x:float,near:bool,top:float)->void:
 # Separate cast decorative seated base: actual ground-contact polygons; no protective use.
 var start=_ct
 var p=_outline(0.176,0.204,8 if near else 4);var stations:Array=[0.0,0.017,top-0.018,top] if near else [0.0,top]
 var rings:Array=[]
 for i in range(stations.size()):
  var scale=0.80 if i==stations.size()-1 else (0.86 if i==0 else 1.0)
  var ring=[]
  for q in p:ring.append(Vector3(x+q.x*scale,stations[i],q.y*scale))
  rings.append(ring)
 for k in range(rings.size()-1):
  for i in range(p.size()):
   var j=(i+1)%p.size()
   var a:Vector3=rings[k][i];var b:Vector3=rings[k][j];var c:Vector3=rings[k+1][j];var d:Vector3=rings[k+1][i]
   var normal=(Vector3((a.x+b.x)*0.5-x,0,(a.z+b.z)*0.5)).normalized()
   var u0=Vector2(float(i)*0.03,stations[k]);var u1=Vector2(float(i+1)*0.03,stations[k]);var u2=Vector2(float(i+1)*0.03,stations[k+1]);var u3=Vector2(float(i)*0.03,stations[k+1])
   _face(a,b,c,u0,u1,u2,normal);_face(a,c,d,u0,u2,u3,normal)
 for i in range(p.size()):
  var j=(i+1)%p.size()
  _face(Vector3(x,0,0),rings[0][i],rings[0][j],Vector2.ZERO,p[i],p[j],Vector3.DOWN)
  _face(Vector3(x,top,0),rings[-1][i],rings[-1][j],Vector2.ZERO,p[i],p[j],Vector3.UP)
 _record("Separate actual cast seated foot",start,"foot")
func _profile(name:String,profile:PackedVector2Array,near:bool)->void:
 # Real authored y/z cross-section and sculpted shoulders. X-aligned decorative kit.
 var start=_ct
 var steps:Array=[0.0,0.025,0.11,1.89,1.975,2.0] if near else [0.0,0.025,1.975,2.0]
 var ring:Array=[]
 var center=Vector2.ZERO
 for v in profile:center+=v
 center/=float(profile.size())
 for i in range(steps.size()):
  var q=[]
  var shrink=0.94 if i==0 or i==steps.size()-1 else 1.0
  for uv in profile:
   var p=center+(uv-center)*shrink
   q.append(Vector3(steps[i],p.x,p.y))
  ring.append(q)
 for k in range(steps.size()-1):
  for i in range(profile.size()):
   var j=(i+1)%profile.size()
   var a:Vector3=ring[k][i];var b:Vector3=ring[k][j];var c:Vector3=ring[k+1][j];var d:Vector3=ring[k+1][i]
   var dir=Vector3(0,profile[j].y-profile[i].y,-(profile[j].x-profile[i].x))
   var x0=Vector2(steps[k],float(i)*0.035);var x1=Vector2(steps[k],float(i+1)*0.035);var x2=Vector2(steps[k+1],float(i+1)*0.035);var x3=Vector2(steps[k+1],float(i)*0.035)
   _face(a,b,c,x0,x1,x2,dir);_face(a,c,d,x0,x2,x3,dir)
 var inds=Geometry2D.triangulate_polygon(profile)
 assert(inds.size()==(profile.size()-2)*3)
 for i in range(0,inds.size(),3):
  var a=inds[i];var b=inds[i+1];var c=inds[i+2]
  _face(ring[0][a],ring[0][b],ring[0][c],profile[a],profile[b],profile[c],Vector3.LEFT)
  _face(ring[-1][a],ring[-1][b],ring[-1][c],profile[a],profile[b],profile[c],Vector3.RIGHT)
 _record(name,start,"profile")
func _ledge(near:bool)->void:
 for x in SEATS:_foot(x,near,0.152)
 # asymmetric lower molded body; actual profile distinguishes recess/deeper cap
 var body=PackedVector2Array([Vector2(0.148,-0.090),Vector2(0.17,-0.106),Vector2(0.29,-0.094),Vector2(0.332,-0.061),Vector2(0.332,0.071),Vector2(0.282,0.087),Vector2(0.17,0.099),Vector2(0.148,0.077)])
 var cap=PackedVector2Array([Vector2(0.327,-0.108),Vector2(0.366,-0.148),Vector2(0.408,-0.162),Vector2(0.432,-0.141),Vector2(0.432,0.139),Vector2(0.412,0.163),Vector2(0.387,0.163),Vector2(0.358,0.114),Vector2(0.327,0.076)])
 # Profiles listed in positive area y/z orientation.
 if Geometry2D.is_polygon_clockwise(body):body.reverse()
 if Geometry2D.is_polygon_clockwise(cap):cap.reverse()
 _profile("Molded recessed lower decorative body",body,near)
 _profile("Distinct cantilever-look sculpted cap ledge",cap,near)
func _cell(x:float,near:bool)->void:
 # Rounded superellipse outer and ellipse inner. Actual through opening and physical front/back bevel.
 var n=24 if near else 12
 var start=_ct
 var rings:Array=[]
 var planes:Array=[-0.10,-0.083,0.083,0.10] if near else [-0.10,0.10]
 for k in range(planes.size()):
  var outer=[];var inner=[]
  var shoulder=near and (k==0 or k==planes.size()-1)
  var so=0.952 if shoulder else 1.0;var si=1.08 if shoulder else 1.0
  for i in range(n):
   var a=TAU*float(i)/float(n);var c=cos(a);var s=sin(a)
   outer.append(Vector3(x+signf(c)*pow(absf(c),0.58)*0.303*so,0.320+signf(s)*pow(absf(s),0.58)*0.202*so,planes[k]))
   inner.append(Vector3(x+c*0.185*si,0.320+s*0.116*si,planes[k]))
  rings.append([outer,inner])
 for k in range(rings.size()-1):
  for role in range(2):
   for i in range(n):
    var j=(i+1)%n
    var a:Vector3=rings[k][role][i];var b:Vector3=rings[k][role][j];var c:Vector3=rings[k+1][role][j];var d:Vector3=rings[k+1][role][i]
    var dir=Vector3((a.x+b.x)*0.5-x,(a.y+b.y)*0.5-0.320,0.0)*(1.0 if role==0 else -1.0)
    var uv0=Vector2(float(i)*0.033,planes[k]);var uv1=Vector2(float(i+1)*0.033,planes[k]);var uv2=Vector2(float(i+1)*0.033,planes[k+1]);var uv3=Vector2(float(i)*0.033,planes[k+1])
    _face(a,b,c,uv0,uv1,uv2,dir);_face(a,c,d,uv0,uv2,uv3,dir)
 for k in [0,rings.size()-1]:
  var dir=Vector3.FORWARD if k==0 else Vector3.BACK
  for i in range(n):
   var j=(i+1)%n
   var a:Vector3=rings[k][0][i];var b:Vector3=rings[k][0][j];var c:Vector3=rings[k][1][j];var d:Vector3=rings[k][1][i]
   _face(a,b,c,Vector2(a.x,a.y),Vector2(b.x,b.y),Vector2(c.x,c.y),dir)
   _face(a,c,d,Vector2(a.x,a.y),Vector2(c.x,c.y),Vector2(d.x,d.y),dir)
 _record("One real pierced rounded cast medallion",start,"actual_open_cell")
func _screen(near:bool)->void:
 for x in SEATS:_foot(x,near,0.128)
 var lower=PackedVector2Array([Vector2(0.124,-0.09),Vector2(0.14,-0.112),Vector2(0.169,-0.105),Vector2(0.183,-0.08),Vector2(0.183,0.08),Vector2(0.169,0.105),Vector2(0.14,0.112),Vector2(0.124,0.09)])
 var top=PackedVector2Array([Vector2(0.494,-0.085),Vector2(0.513,-0.105),Vector2(0.546,-0.097),Vector2(0.554,-0.059),Vector2(0.554,0.059),Vector2(0.546,0.097),Vector2(0.513,0.105),Vector2(0.494,0.085)])
 if Geometry2D.is_polygon_clockwise(lower):lower.reverse()
 if Geometry2D.is_polygon_clockwise(top):top.reverse()
 _profile("Molded continuous bottom sculpture band",lower,near)
 _profile("Molded continuous crown sculpture band",top,near)
 for x in [0.333,1.0,1.667]:_cell(x,near)
func _tier(near:bool)->MeshInstance3D:
 _st=SurfaceTool.new();_st.begin(Mesh.PRIMITIVE_TRIANGLES);_st.set_smooth_group(-1)
 _ct=0;_records=[]
 if style==Style.LAYERED_LEDGE:_ledge(near)
 else:_screen(near)
 _st.generate_tangents()
 var n=MeshInstance3D.new();n.name="Near" if near else "Far"
 n.mesh=_st.commit();n.mesh.surface_set_material(0,CAST)
 n.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 if near:n.visibility_range_end=14.0
 else:n.visibility_range_begin=14.0
 part_records[str(n.name)]=_records.duplicate(true)
 add_child(n);return n
func _ready()->void:
 var a=_tier(true);var b=_tier(false);var bounds=a.mesh.get_aabb().merge(b.mesh.get_aabb())
 a.custom_aabb=bounds;b.custom_aabb=bounds
 # Detached simplified native decorative scene collision, no protective-function claim.
 var body=StaticBody3D.new();body.name="SimplifiedDecorativeFixture";body.collision_layer=1;body.collision_mask=0;add_child(body)
 var sh=CollisionShape3D.new();var box=BoxShape3D.new()
 box.size=Vector3(2.0,0.432 if style==Style.LAYERED_LEDGE else 0.554,0.326 if style==Style.LAYERED_LEDGE else 0.224)
 sh.shape=box;sh.position=Vector3(1.0,box.size.y*0.5,0);body.add_child(sh)
 var seam=Marker3D.new();seam.name="NextTwoMetreStation";seam.position=Vector3(2,0,0);add_child(seam)
