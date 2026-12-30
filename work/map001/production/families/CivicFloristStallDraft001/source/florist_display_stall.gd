extends "res://civic-skyline-landmark-drafts/skyline_landmark_family.gd"
## Original entirely passive open-sided flower vendor game-art display, empty containers only.
## No operating equipment, canopy, real merchant operation, fluid/plant system or real construction.
const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")
var exact_compaction:Dictionary={}
var actual_vessels:Array=[]
func _beam(role:String,label:String,a:Vector3,b:Vector3,w:float,d:float)->void:
 var y=(b-a).normalized();var x=y.cross(Vector3.FORWARD).normalized()
 if x.length_squared()<.5:x=y.cross(Vector3.RIGHT).normalized()
 var z=x.cross(y).normalized();var length=a.distance_to(b);var tr=Transform3D(Basis(x,y,z),a)
 var t=minf(minf(w,d)*.12,length*.1)
 var levels=[[0.0,w*.94,d*.94],[t,w,d],[length-t,w,d],[length,w*.94,d*.94]] if _near else [[0.0,w,d],[length,w,d]]
 _profile(role,label,levels,tr,_near)
func _lathe(role:String,label:String,center:Vector3,levels:Array,closed_loop:bool)->void:
 # True closed shell walls, separate rim and bucket interior floor; no painted open mask.
 var count=32 if _near else 16;var start=int(_counts[role]);var rings=[]
 for r in levels:
  var ring=[]
  for i in range(count):
   var u=TAU*float(i)/count;ring.append(center+Vector3(cos(u)*r[1],r[0],sin(u)*r[1]))
  rings.append(ring)
 var steps=levels.size() if closed_loop else levels.size()-1
 for k in range(steps):
  var kn=(k+1)%levels.size()
  var dy:float=levels[kn][0]-levels[k][0];var dr:float=levels[kn][1]-levels[k][1]
  for i in range(count):
   var j=(i+1)%count;var a=TAU*(i+.5)/count;var outward=Vector3(cos(a)*dy,-dr,sin(a)*dy)
   _face(role,rings[k][i],rings[k][j],rings[kn][j],outward);_face(role,rings[k][i],rings[kn][j],rings[kn][i],outward)
 if not closed_loop:
  for i in range(count):
   var j=(i+1)%count
   _face(role,center+Vector3(0,levels[0][0],0),rings[0][i],rings[0][j],Vector3.DOWN)
   _face(role,center+Vector3(0,levels[-1][0],0),rings[-1][i],rings[-1][j],Vector3.UP)
 _reg(role,label,start)
func _vessel(x:float,z:float,y:float,h:float,k:int)->void:
 var center=Vector3(x,y,z)
 var rows=[[0,.078],[.012,.081],[h-.018,.104],[h-.009,.108],[h,.109],[h+.004,.107],[h+.004,.100],[h,.097],[h-.010,.098],[.013,.070]] if _near else [[0,.078],[.012,.081],[h-.009,.108],[h+.004,.107],[h+.004,.100],[h-.010,.098],[.013,.070]]
 _lathe("Zinc","Actual physically hollow open flower display vessel %d"%k,center,rows,false)
 _lathe("Zinc","Separate actual open annular vessel receiving cradle %d"%k,center,[[-.008,.108],[.008,.108],[.008,.064],[-.008,.064]],true)
 actual_vessels.append({"index":k,"x":x,"z":z,"base_y":y,"height":h})
func _display()->void:
 # An actual three-stepped-depth vendor arrangement: lower front and upper rear hollow vessel receivers.
 # Four physically grounded separate rack feet and angled side linking members.
 for x in [-.225,.225]:
  for z in [-.58,.58]:
   _place("Cast","Original separate grounded vendor rack foot",Vector3(x,.012,z),Vector3(.066,.024,.066))
   _beam("Zinc","Actual fixed vendor stand vertical frame",Vector3(x,.018,z),Vector3(x,.424 if x<0 else .674,z),.038,.038)
  _beam("Zinc","Actual lower side rail",Vector3(x,.18,-.58),Vector3(x,.18,.58),.032,.030)
 for z in [-.58,.58]:
  _beam("Zinc","Actual shaped side joining low and raised rack",Vector3(-.225,.414,z),Vector3(.225,.664,z),.043,.039)
 # Four front and three rear actual hollow container stations; no plants/missing placeholder flowers.
 for tier in [0,1]:
  var x=-.125 if tier==0 else .130;var y=.405 if tier==0 else .655
  for side in [-1.0,1.0]:
   _beam("Zinc","Actual continuous receiving cradle support rail %d side%d"%[tier,int(side)],Vector3(x+side*.077,y-.015,-.58),Vector3(x+side*.077,y-.015,.58),.038,.038)
  var zs=[-.405,-.135,.135,.405] if tier==0 else [-.31,0.0,.31]
  for j in range(zs.size()):
   _vessel(x,zs[j],y,.235 if tier==0 else .270,j if tier==0 else j+4)
func _rack_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={};actual_vessels=[]
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 _display()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root);var opt=OPT.new()
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index();var mesh=opt._exact_native_compact(st.commit(),role)
  var m=MeshInstance3D.new();m.name=role;m.mesh=mesh;m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=0.0 if near else 12.0;m.visibility_range_end=12.0 if near else 0.0;root.add_child(m)
 exact_compaction[str(root.name)]=opt.exact_native_compaction_records.duplicate(true);opt.free()
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true),"vessel_stations":actual_vessels.duplicate(true)}
 return root
func _ready()->void:
 var a=_rack_tier(true);var b=_rack_tier(false);var bounds=AABB();var first=true;var faces=PackedVector3Array()
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
   if root==b:faces.append_array(m.mesh.get_faces())
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
 var body=StaticBody3D.new();body.name="StaticFloristArtwork";body.collision_layer=1;body.collision_mask=0;add_child(body)
 var c=CollisionShape3D.new();var shape=ConcavePolygonShape3D.new();shape.set_faces(faces);c.shape=shape;body.add_child(c)
