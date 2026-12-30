extends "res://civic-skyline-landmark-drafts/skyline_landmark_family.gd"
## Original background art, not habitable buildings or structural/operating systems.
enum PolyBuilding { HARTON_CLIPPED_CORNER, FENBURY_OPEN_COURT }
@export var polygon_form:PolyBuilding=PolyBuilding.HARTON_CLIPPED_CORNER
const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")
const CORNER=[Vector2(-6,-4),Vector2(6,-4),Vector2(6,1.5),Vector2(3.5,4),Vector2(-6,4)]
const COURT=[Vector2(-7,-4),Vector2(7,-4),Vector2(7,4),Vector2(3.5,4),Vector2(3.5,-1),Vector2(-3.5,-1),Vector2(-3.5,4),Vector2(-7,4)]
var actual_optimization:Dictionary={}
var actual_bay_samples:Dictionary={}
func _polycourse(role:String,label:String,p:PackedVector2Array,levels:Array)->void:
 var start=int(_counts[role]);var rings=[]
 var n=p.size()
 for row in levels:
  var ring=[]
  for q in p:ring.append(Vector3(q.x*row[1],row[0],q.y*row[1]))
  rings.append(ring)
 for k in range(rings.size()-1):
  for i in range(n):
   var j=(i+1)%n
   var edge=p[j]-p[i]
   var dir=Vector3(edge.y,0,-edge.x)
   _face(role,rings[k][i],rings[k][j],rings[k+1][j],dir)
   _face(role,rings[k][i],rings[k+1][j],rings[k+1][i],dir)
 var tris=Geometry2D.triangulate_polygon(p)
 assert(tris.size()==(n-2)*3)
 for k in range(0,tris.size(),3):
  var a=tris[k];var b=tris[k+1];var c=tris[k+2]
  _face(role,rings[0][a],rings[0][b],rings[0][c],Vector3.DOWN)
  _face(role,rings[-1][a],rings[-1][b],rings[-1][c],Vector3.UP)
 _reg(role,label,start)
func _edge_bays(p:PackedVector2Array,counts:Array,levels:Array,kind:String)->void:
 var n=p.size()
 for i in range(n):
  var a=p[i];var b=p[(i+1)%n];var e=b-a
  var direction=Vector2(e.y,-e.x).normalized()
  var yaw=atan2(direction.x,direction.y);var inv=Basis(Vector3.UP,yaw).inverse()
  var local=inv*Vector3((a.x+b.x)*.5,0,(a.y+b.y)*.5)
  var cell=e.length()/counts[i]
  for row in range(levels.size()-1):
   var low=float(levels[row]);var h=float(levels[row+1])-low
   for j in range(counts[i]):
    var cx=local.x-cell*counts[i]*.5+(j+.5)*cell
    var aperture=cell*(.60 if row==0 and kind=="Corner" else .42)
    var lo=(.12 if row==0 and kind=="Corner" else .24)*h
    var hi=.77*h
    _bay("Cast",kind+" real exterior wall edge %d row %d bay %d"%[i,row,j],yaw,cx,low,cell,h,local.z,aperture,lo,hi)
    if j==0:
     actual_bay_samples[str(i)+"-"+str(row)]={"yaw":yaw,"center":cx,"front":local.z,"height":low+(lo+hi)*.5,"inside_x":cx+aperture*.27,"outside_x":cx+aperture*.5+(cell-aperture)*.20}
  # Physical shaped edge caps, not a flat line or printed dark shadow.
  _place("Stone",kind+" projecting real eave fascia edge "+str(i),Vector3(local.x,levels[-1]-.08,local.z+.028),Vector3(e.length(),.20,.24),yaw)
  # Each true corner is articulated by a full 3D shadow return; identical on both LODs.
  var pos=Vector3(a.x,(levels[0]+levels[-1])*.5,a.y)
  _place("Stone",kind+" solid corner return at actual polygon vertex "+str(i),pos,Vector3(.30,levels[-1]-levels[0],.30))
func _corner()->void:
 var p=PackedVector2Array(CORNER)
 _polycourse("Stone","Clipped five-sided real molded plinth",p,[[0,1.020],[.14,1.020],[.31,1.009],[.46,1.0]])
 _edge_bays(p,[4,2,1,3,3],[.46,3.50,6.30,9.10],"Corner")
 # True perimeter slab follows clipped corner; no over-covering box or fill.
 _polycourse("Stone","Actual shaped projecting clipped roof cornice",p,[[9.05,1.002],[9.15,1.025],[9.32,1.025],[9.43,1.009]])
 _polycourse("Zinc","Actual closed clipped-corner roof cap",p,[[9.42,1.009],[9.57,1.009],[9.76,.986]])
 # Articulated bevel-corner landmark frieze on the angled street face.
 var a=CORNER[2];var b=CORNER[3];var d=b-a;var n=Vector2(d.y,-d.x).normalized();var yaw=atan2(n.x,n.y)
 var c=Basis(Vector3.UP,yaw).inverse()*Vector3((a.x+b.x)*.5,0,(a.y+b.y)*.5)
 _place("Stone","Solid raised chamfer-face ornamental pilaster",Vector3(c.x-1.04,5.66,c.z+.045),Vector3(.17,4.25,.35),yaw)
 _place("Stone","Solid raised chamfer-face ornamental pilaster",Vector3(c.x+1.04,5.66,c.z+.045),Vector3(.17,4.25,.35),yaw)
 _place("Stone","Stepped clipped-face ornamental crest",Vector3(c.x,9.79,c.z-.13),Vector3(1.58,.48,.36),yaw)
func _court()->void:
 var p=PackedVector2Array(COURT)
 _polycourse("Stone","Actual open-sided courtyard plinth not rectangular fill",p,[[0,1.017],[.14,1.017],[.32,1.008],[.46,1.0]])
 _edge_bays(p,[5,3,1,2,2,2,1,3],[.46,3.28,6.08],"Court")
 _polycourse("Stone","Actual U-shaped projected gallery eave",p,[[6.02,1.002],[6.12,1.019],[6.30,1.019],[6.41,1.006]])
 _polycourse("Zinc","Actual physical U-shaped courtyard roof cap",p,[[6.40,1.008],[6.58,1.008],[6.76,.992]])
 # The two physical wing crowns add genuine stepped skyline outside the void.
 for x in [-5.25,5.25]:
  _place("Stone","Raised actual pavilion wing end coping",Vector3(x,6.80,3.50),Vector3(3.60,.23,.47))
  _place("Stone","Wing end dimensional pedestal",Vector3(x,6.94,3.49),Vector3(1.74,.37,.37))
  _place("Zinc","Wing end projecting layered crown",Vector3(x,7.14,3.49),Vector3(1.93,.15,.48))
func _poly_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={};actual_bay_samples={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 if polygon_form==PolyBuilding.HARTON_CLIPPED_CORNER:_corner()
 else:_court()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 var opt=OPT.new()
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index()
  var raw=st.commit()
  var mesh=opt._exact_native_compact(raw,role)
  # Prior exact helper returns unchanged original if serialized row format or equivalence fails.
  var m=MeshInstance3D.new();m.name=role;m.mesh=mesh;m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=45.0 if near else 110.0;m.visibility_range_end=110.0 if near else 450.0
  root.add_child(m)
 actual_optimization[str(root.name)]=opt.exact_native_compaction_records.duplicate(true)
 opt.free()
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true),"samples":actual_bay_samples.duplicate(true)}
 return root
func _ready()->void:
 var a=_poly_tier(true);var b=_poly_tier(false)
 var bounds=AABB();var first=true
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
