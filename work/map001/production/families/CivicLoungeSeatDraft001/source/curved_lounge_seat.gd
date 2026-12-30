extends "res://civic-skyline-landmark-drafts/skyline_landmark_family.gd"
## Original fictional armless continuous formed outdoor lounge-seat game artwork; fixed static prop, not a mechanism.
const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")
var exact_compaction:Dictionary={}
func _beam(role:String,label:String,a:Vector3,b:Vector3,w:float,d:float)->void:
 var y=(b-a).normalized();var x=y.cross(Vector3.FORWARD).normalized()
 if x.length_squared()<.5:x=y.cross(Vector3.RIGHT).normalized()
 var z=x.cross(y).normalized();var length=a.distance_to(b);var tr=Transform3D(Basis(x,y,z),a)
 var t=minf(minf(w,d)*.12,length*.1)
 var levels=[[0.0,w*.94,d*.94],[t,w,d],[length-t,w,d],[length,w*.94,d*.94]] if _near else [[0.0,w,d],[length,w,d]]
 _profile(role,label,levels,tr,_near)
func _shell()->void:
 # Fully modeled curving seat/back cross-section, coordinates (z,y).
 var top=[Vector2(.340,.400),Vector2(.240,.360),Vector2(.120,.340),Vector2(-.020,.338),Vector2(-.150,.360),Vector2(-.250,.420),Vector2(-.330,.520),Vector2(-.370,.640),Vector2(-.380,.730)]
 var bottom=[Vector2(-.405,.727),Vector2(-.398,.630),Vector2(-.357,.505),Vector2(-.275,.402),Vector2(-.165,.340),Vector2(-.020,.312),Vector2(.120,.310),Vector2(.240,.330),Vector2(.340,.372)]
 var p=PackedVector2Array(top+bottom if _near else [top[0],top[1],top[2],top[3],top[5],top[7],top[8],bottom[0],bottom[1],bottom[3],bottom[5],bottom[6],bottom[7],bottom[8]])
 var start=int(_counts["Zinc"]);var rings=[];var area=0.0
 for i in range(p.size()):area+=p[i].cross(p[(i+1)%p.size()])
 var signv=1.0 if area>0.0 else -1.0
 # Real subtly rounded lateral shell edge near; actual same same planar curve at far.
 var xs=[-.245,-.237,.237,.245] if _near else [-.245,.245]
 var ctr=Vector2.ZERO
 for v in p:ctr+=v
 ctr/=float(p.size())
 for k in range(xs.size()):
  var ring=[]
  var shrink=.994 if _near and (k==0 or k==xs.size()-1) else 1.0
  for v in p:
   var yz=ctr+(v-ctr)*shrink;ring.append(Vector3(xs[k],yz.y,yz.x))
  rings.append(ring)
 for k in range(rings.size()-1):
  for i in range(p.size()):
   var j=(i+1)%p.size();var d=p[j]-p[i];var dir=Vector3(0,-d.x,d.y)*signv
   _face("Zinc",rings[k][i],rings[k][j],rings[k+1][j],dir);_face("Zinc",rings[k][i],rings[k+1][j],rings[k+1][i],dir)
 var t=Geometry2D.triangulate_polygon(p);assert(t.size()==(p.size()-2)*3)
 for k in range(0,t.size(),3):
  _face("Zinc",rings[0][t[k]],rings[0][t[k+1]],rings[0][t[k+2]],Vector3.LEFT)
  _face("Zinc",rings[-1][t[k]],rings[-1][t[k+1]],rings[-1][t[k+2]],Vector3.RIGHT)
 _reg("Zinc","Actual continuous sculpted solid-thickness curved seat and back shell",start)
func _lounge()->void:
 _shell()
 for sx in [-1.0,1.0]:
  var x=sx*.185
  for z in [-.31,.27]:
   var a=Vector3(x,.019,z)
   _place("Cast","Actual ground-seated sculptural lounge separate foot",Vector3(x,.012,z),Vector3(.074,.024,.067))
   var b=Vector3(x,.435 if z<0 else .343,-.275 if z<0 else .225)
   _beam("Zinc","Actual individual angled metal lounge support",a,b,.048,.047)
  _beam("Zinc","Low physical side frame connecting lower seating supports",Vector3(x,.083,-.295),Vector3(x,.083,.252),.038,.038)
func _tier_lounge(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 _lounge()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root);var opt=OPT.new()
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index();var mesh=opt._exact_native_compact(st.commit(),role)
  var m=MeshInstance3D.new();m.name=role;m.mesh=mesh;m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=0.0 if near else 12.0;m.visibility_range_end=12.0 if near else 0.0;root.add_child(m)
 exact_compaction[str(root.name)]=opt.exact_native_compaction_records.duplicate(true);opt.free()
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var n=_tier_lounge(true);var f=_tier_lounge(false);var first=true;var bounds=AABB();var tris=PackedVector3Array()
 for root in [n,f]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
   if root==f:tris.append_array(m.mesh.get_faces())
 for root in [n,f]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
 var b=StaticBody3D.new();b.name="StaticOutdoorLounge";b.collision_layer=1;b.collision_mask=0;add_child(b)
 var cs=CollisionShape3D.new();var sh=ConcavePolygonShape3D.new();sh.set_faces(tris);cs.shape=sh;b.add_child(cs)
