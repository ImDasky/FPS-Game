extends "res://civic-skyline-landmark-drafts/skyline_landmark_family.gd"
## Original fictional separate civilian outdoor furnishings, not real-world construction instructions.
enum Furnishing { SQUARE_CAFE_TABLE, THREE_LEG_STOOL }
@export var furnishing:Furnishing=Furnishing.SQUARE_CAFE_TABLE
const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")
var exact_compaction:Dictionary={}
func _beam(role:String,label:String,a:Vector3,b:Vector3,w:float,d:float)->void:
 var y=(b-a).normalized();var x=y.cross(Vector3.FORWARD).normalized()
 if x.length_squared()<.5:x=y.cross(Vector3.RIGHT).normalized()
 var z=x.cross(y).normalized();var length=a.distance_to(b)
 var tr=Transform3D(Basis(x,y,z),a)
 var t=minf(minf(w,d)*.12,length*.1)
 var levels=[[0.0,w*.94,d*.94],[t,w,d],[length-t,w,d],[length,w*.94,d*.94]] if _near else [[0.0,w,d],[length,w,d]]
 _profile(role,label,levels,tr,_near)
func _round(role:String,label:String,levels:Array)->void:
 var start=int(_counts[role]);var n=32 if _near else 16;var rows=[]
 for lev in levels:
  var rr=[]
  for i in range(n):
   var a=TAU*float(i)/n;rr.append(Vector3(cos(a)*lev[1],lev[0],sin(a)*lev[1]))
  rows.append(rr)
 for k in range(rows.size()-1):
  for i in range(n):
   var j=(i+1)%n;var a:Vector3=rows[k][i];var b:Vector3=rows[k][j];var c:Vector3=rows[k+1][j];var d:Vector3=rows[k+1][i]
   var dir=Vector3(a.x+b.x+c.x+d.x,0,a.z+b.z+c.z+d.z);dir.y=(levels[k][1]-levels[k+1][1])*2.0
   _face(role,a,b,c,dir);_face(role,a,c,d,dir)
 for i in range(n):
  var j=(i+1)%n;_face(role,Vector3(0,levels[0][0],0),rows[0][i],rows[0][j],Vector3.DOWN);_face(role,Vector3(0,levels[-1][0],0),rows[-1][i],rows[-1][j],Vector3.UP)
 _reg(role,label,start)
func _table()->void:
 # Square thick physically shaped stone table top and independent four real supports, not round cast pedestal.
 _base("Stone","Actual broad square shaped stone tabletop",[[.714,.574,.574],[.721,.608,.608],[.736,.626,.626],[.754,.626,.626],[.767,.604,.604]])
 for sx in [-1.0,1.0]:
  for sz in [-1.0,1.0]:
   var a=Vector3(sx*.247,.018,sz*.247);var b=Vector3(sx*.225,.712,sz*.225)
   _place("Zinc","Actual ground-seated separate square table foot",Vector3(a.x,.012,a.z),Vector3(.064,.024,.064))
   _beam("Zinc","Actual inclined square table frame leg",a,b,.042,.042)
 for z in [-.225,.225]:_beam("Zinc","Physical front/back apron seated beneath stone slab",Vector3(-.25,.700,z),Vector3(.25,.700,z),.051,.043)
 for x in [-.225,.225]:_beam("Zinc","Physical side apron seated beneath stone slab",Vector3(x,.700,-.25),Vector3(x,.700,.25),.051,.043)
func _stool()->void:
 # Single separate backless formed circular-edge art seat supported by 3 genuinely splayed lower legs.
 _round("Zinc","Actual rounded physically rolled stool seat",[[.398,.142],[.405,.161],[.416,.179],[.433,.181],[.447,.174],[.452,.161]])
 var lower=[]
 for k in range(3):
  var yaw=TAU*k/3.0+.16
  var a=Vector3(.167,.018,0).rotated(Vector3.UP,yaw);var b=Vector3(.106,.418,0).rotated(Vector3.UP,yaw)
  _place("Zinc","Actual separate ground-seated stool foot "+str(k),Vector3(.167,.011,0),Vector3(.057,.022,.052),yaw)
  _beam("Zinc","Physically splayed nonfunctional stool supporting leg "+str(k),a,b,.036,.031)
  var v=a.lerp(b,.46);lower.append(v)
 for k in range(3):
  _beam("Zinc","Actual triangular lower stool frame link "+str(k),lower[k],lower[(k+1)%3],.024,.024)
func _art_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 if furnishing==Furnishing.SQUARE_CAFE_TABLE:_table()
 else:_stool()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 var opt=OPT.new()
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index();var mesh=opt._exact_native_compact(st.commit(),role)
  var m=MeshInstance3D.new();m.name=role;m.mesh=mesh;m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=0.0 if near else 12.0;m.visibility_range_end=12.0 if near else 0.0;root.add_child(m)
 exact_compaction[str(root.name)]=opt.exact_native_compaction_records.duplicate(true);opt.free()
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var n=_art_tier(true);var f=_art_tier(false);var bounds=AABB();var first=true;var faces=PackedVector3Array()
 for root in [n,f]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
   if root==f:faces.append_array(m.mesh.get_faces())
 for root in [n,f]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
 var body=StaticBody3D.new();body.name="StaticOutdoorFurniture";body.collision_layer=1;body.collision_mask=0;add_child(body)
 var cs=CollisionShape3D.new();var shape=ConcavePolygonShape3D.new();shape.set_faces(faces);cs.shape=shape;body.add_child(cs)
