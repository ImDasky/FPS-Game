extends Node3D
## Isolated non-live exact original decorative transition candidate.
enum Landmark { BELFORD_CLOCK_TOWER, ALDERLINE_STEPPED_TOWER }
@export var landmark:Landmark=Landmark.BELFORD_CLOCK_TOWER
const MATS={"Plaster":preload("res://MAT_URB_Plaster_Painted_001.tres")}
var actual_records:Dictionary={}
var _tools:Dictionary
var _counts:Dictionary
var _roles:Dictionary
var _near:bool
func _uv(v:Vector3,n:Vector3)->Vector2:
 if absf(n.y)>=maxf(absf(n.x),absf(n.z)):return Vector2(v.x,v.z)
 if absf(n.x)>absf(n.z):return Vector2(v.z,v.y)
 return Vector2(v.x,v.y)
func _face(role:String,a:Vector3,b:Vector3,c:Vector3,direction:Vector3)->void:
 var normal=(b-a).cross(c-a).normalized();assert(normal.length_squared()>0.9)
 var flip=normal.dot(direction)<0.0
 if flip:normal=-normal
 var st:SurfaceTool=_tools[role]
 st.set_normal(normal);st.set_uv(_uv(a,normal));st.add_vertex(a)
 st.set_normal(normal);st.set_uv(_uv(b if flip else c,normal));st.add_vertex(b if flip else c)
 st.set_normal(normal);st.set_uv(_uv(c if flip else b,normal));st.add_vertex(c if flip else b)
 _counts[role]=int(_counts[role])+1
func _reg(role:String,name:String,start:int)->void:_roles[role].append({"part":name,"first_triangle":start,"triangles":int(_counts[role])-start})
enum Transition { PARTITION_HEAD_SKIN_CLOSURE, FACADE_REAR_SOFFIT_COVE }
@export var transition:Transition=Transition.PARTITION_HEAD_SKIN_CLOSURE
const OPT=preload("res://civic-head-transition-isolated-candidate/exact_native_compact_utility.gd")
var exact_compaction:Dictionary={}
func _length()->float:return 2.0 if transition==Transition.PARTITION_HEAD_SKIN_CLOSURE else 4.0
func _cross_section(near:bool)->PackedVector2Array:
 # Profile coordinates in (z,y) at original nominal head pivot y=0.
 # Actual original partition skin z=.132–.150, original y0 top/ceiling y+.0015–+.0045.
 # Tiny intentional overlap of the actual front skin and ceiling seat; no rear skin/core fill.
 if transition==Transition.PARTITION_HEAD_SKIN_CLOSURE:
  return PackedVector2Array([Vector2(.131,-.001),Vector2(.132,-.002),Vector2(.150,-.002),Vector2(.154,-.001),Vector2(.154,.003),Vector2(.151,.0055),Vector2(.132,.0055),Vector2(.131,.0045)] if near else [Vector2(.131,-.002),Vector2(.153,-.002),Vector2(.153,.0055),Vector2(.131,.0055)])
 # Actual original Wicklow rear face z≈0 and Merrin soffit y=0 at inner 20–60mm.
 # Two physically joined orthogonal seats and a dimensional molded inner cove surface.
 return PackedVector2Array([Vector2(.001,-.072),Vector2(.001,.0015),Vector2(-.060,.0015),Vector2(-.060,-.007),Vector2(-.049,-.009),Vector2(-.037,-.015),Vector2(-.025,-.025),Vector2(-.015,-.040),Vector2(-.009,-.055),Vector2(-.007,-.072)] if near else [Vector2(.001,-.072),Vector2(.001,.0015),Vector2(-.060,.0015),Vector2(-.060,-.007),Vector2(-.027,-.024),Vector2(-.010,-.054),Vector2(-.007,-.072)])
func _extrude(role:String,label:String,p:PackedVector2Array,l:float)->void:
 var start=int(_counts[role]);var rings=[];var area=0.0
 for i in range(p.size()):area+=p[i].cross(p[(i+1)%p.size()])
 var signv=1.0 if area>0.0 else -1.0
 for x in [0.0,l]:
  var ring=[]
  for yz in p:ring.append(Vector3(x,yz.y,yz.x))
  rings.append(ring)
 for i in range(p.size()):
  var j=(i+1)%p.size();var d=p[j]-p[i];var dir=Vector3(0,-d.x,d.y)*signv
  _face(role,rings[0][i],rings[0][j],rings[1][j],dir)
  _face(role,rings[0][i],rings[1][j],rings[1][i],dir)
 var t=Geometry2D.triangulate_polygon(p);assert(t.size()==(p.size()-2)*3)
 for j in range(0,t.size(),3):
  _face(role,rings[0][t[j]],rings[0][t[j+1]],rings[0][t[j+2]],Vector3.LEFT)
  _face(role,rings[1][t[j]],rings[1][t[j+1]],rings[1][t[j+2]],Vector3.RIGHT)
 _reg(role,label,start)
func _make(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools["Plaster"]=st;_counts["Plaster"]=0;_roles["Plaster"]=[]
 _extrude("Plaster","Physical head skin closure" if transition==Transition.PARTITION_HEAD_SKIN_CLOSURE else "Physical molded orthogonal facade/ceiling art transition",_cross_section(near),_length())
 st.generate_tangents();st.index();var opt=OPT.new();var mesh=opt._exact_native_compact(st.commit(),"Plaster")
 var name="Near" if near else "Far";exact_compaction[name]=opt.exact_native_compaction_records.duplicate(true);opt.free()
 var root=Node3D.new();root.name=name;add_child(root)
 var m=MeshInstance3D.new();m.name="Plaster";m.mesh=mesh;m.mesh.surface_set_material(0,MATS["Plaster"]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 m.visibility_range_end=11.0 if near else 0.0;m.visibility_range_begin=0.0 if near else 11.0;root.add_child(m)
 actual_records[name]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var a=_make(true);var b=_make(false);var m:MeshInstance3D=a.get_child(0);var n:MeshInstance3D=b.get_child(0)
 var bounds=m.mesh.get_aabb().merge(n.mesh.get_aabb());m.custom_aabb=bounds;n.custom_aabb=bounds
 var start=Marker3D.new();start.name="StartHeadDatum";add_child(start)
 var finish=Marker3D.new();finish.name="NextHeadDatum";finish.position=Vector3(_length(),0,0);add_child(finish)
 # Art seam finish only, inside existing receiver envelope/high soffit. Original wall and ceiling collision
 # remain authoritative. No added collision bodies or altered native gameplay.
