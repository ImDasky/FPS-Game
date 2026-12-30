extends "res://civic-distant-building-drafts/distant_building_family.gd"
## New original distant-only scenic dome and vaulted hall; inert fictional architecture.
enum CurvedForm { GRESHAM_DOMED_ROTUNDA, MERECROSS_VAULTED_HALL }
@export var curved_form:CurvedForm=CurvedForm.GRESHAM_DOMED_ROTUNDA
func _round_stack(role:String,name:String,levels:Array)->void:
 var count=48 if _near else 24;var start=int(_counts[role]);var rings=[]
 for row in levels:
  var ring=[]
  for i in range(count):
   var a=TAU*float(i)/count
   ring.append(Vector3(cos(a)*row[1],row[0],sin(a)*row[1]))
  rings.append(ring)
 for k in range(levels.size()-1):
  for i in range(count):
   var j=(i+1)%count;var a:Vector3=rings[k][i];var b:Vector3=rings[k][j];var c:Vector3=rings[k+1][j];var d:Vector3=rings[k+1][i]
   var dir=Vector3(a.x+b.x+c.x+d.x,0.0,a.z+b.z+c.z+d.z)
   # Choose upper-aligned orientation on smoothly sloping physical dome surfaces.
   dir.y=(levels[k][1]-levels[k+1][1])*2.0
   _face(role,a,b,c,dir);_face(role,a,c,d,dir)
 for i in range(count):
  var j=(i+1)%count
  _face(role,Vector3(0,levels[0][0],0),rings[0][i],rings[0][j],Vector3.DOWN)
  _face(role,Vector3(0,levels[-1][0],0),rings[-1][i],rings[-1][j],Vector3.UP)
 _reg(role,name,start)
func _rib(role:String,name:String,centers:Array[Vector3],normals:Array[Vector3],across:Vector3)->void:
 var start=int(_counts[role]);var rings=[]
 for i in range(centers.size()):
  var c=centers[i];var n=normals[i].normalized();var u=across.normalized()
  rings.append([c-u*.035-n*.028,c+u*.035-n*.028,c+u*.035+n*.028,c-u*.035+n*.028])
 for k in range(rings.size()-1):
  for i in range(4):
   var j=(i+1)%4;var a:Vector3=rings[k][i];var b:Vector3=rings[k][j];var c:Vector3=rings[k+1][j];var d:Vector3=rings[k+1][i]
   var dir=(a+b+c+d)*.25-(centers[k]+centers[k+1])*.5
   _face(role,a,b,c,dir);_face(role,a,c,d,dir)
 var dir0=centers[0]-centers[1];var dir1=centers[-1]-centers[-2]
 _face(role,rings[0][0],rings[0][1],rings[0][2],dir0);_face(role,rings[0][0],rings[0][2],rings[0][3],dir0)
 _face(role,rings[-1][0],rings[-1][1],rings[-1][2],dir1);_face(role,rings[-1][0],rings[-1][2],rings[-1][3],dir1)
 _reg(role,name,start)
func _rotunda()->void:
 _round_stack("Stone","Actual layered radial civic plinth",[[0.0,4.80],[.16,4.80],[.32,4.62],[.5,4.35]])
 var radius=4.20;var width=2*radius*tan(PI/12.0)
 for side in range(12):
  var yaw=TAU*side/12.0
  for row in range(2):_bay("Cast","Actual circumferential drum wall bay",yaw,0.0,0.5+2.53*row,width,2.53,radius,width*.48,.50,2.0)
  # Real projecting radial pilaster closure of every panel edge.
  var x=width*.5-.025
  _place("Stone","Actual radial drum projecting edge pier",Vector3(x,3.03,radius+.02),Vector3(.23,5.02,.38),yaw)
 _round_stack("Stone","Actual radial cornice with layered eave",[[5.56,4.36],[5.68,4.58],[5.88,4.58],[6.0,4.52]])
 var count=16 if _near else 8
 var levels=[]
 for i in range(count+1):
  var t=1.535*float(i)/count
  levels.append([6.0+3.33*sin(t),4.52*cos(t)])
 _round_stack("Zinc","Actual smoothly curved broad dome silhouette",levels)
 var ribcount=12 if _near else 6
 var steps=count
 for j in range(ribcount):
  var a=TAU*j/ribcount
  var centers:Array[Vector3]=[];var ns:Array[Vector3]=[]
  for i in range(steps+1):
   var t=1.535*float(i)/steps
   var normal=Vector3(cos(a)*cos(t),sin(t),sin(a)*cos(t)).normalized()
   centers.append(Vector3(4.52*cos(t)*cos(a),6.0+3.33*sin(t),4.52*cos(t)*sin(a))+normal*.019)
   ns.append(normal)
  _rib("Zinc","Actual raised radial dome rib",centers,ns,Vector3(-sin(a),0,cos(a)))
 _round_stack("Stone","Distinct layered ornamental top cupola",[[9.28,.58],[9.40,.69],[9.52,.69],[9.64,.50],[10.24,.50],[10.33,.62],[10.48,.62],[10.70,.30],[10.80,.12]])
func _spandrel(role:String,name:String,poly:PackedVector2Array,xf:Transform3D,z0:float,z1:float)->void:
 # Actual concave upper spandrel cut around the curved aperture. Closed two-face extrusion.
 var start=int(_counts[role])
 var signv=1.0
 var area=0.0
 for i in range(poly.size()):area+=poly[i].cross(poly[(i+1)%poly.size()])
 if area<0.0:signv=-1.0
 var front=[];var back=[]
 for p in poly:
  front.append(xf*Vector3(p.x,p.y,z1));back.append(xf*Vector3(p.x,p.y,z0))
 for i in range(poly.size()):
  var j=(i+1)%poly.size();var tangent=poly[j]-poly[i]
  var dir=xf.basis*Vector3(tangent.y,-tangent.x,0)*signv
  _face(role,back[i],back[j],front[j],dir);_face(role,back[i],front[j],front[i],dir)
 var a=Geometry2D.triangulate_polygon(poly);assert(a.size()==(poly.size()-2)*3)
 for i in range(0,a.size(),3):
  _face(role,front[a[i]],front[a[i+1]],front[a[i+2]],xf.basis.z)
  _face(role,back[a[i]],back[a[i+1]],back[a[i+2]],-xf.basis.z)
 _reg(role,name,start)
func _arch_trim(role:String,name:String,xf:Transform3D,c:Vector2,r:float,z0:float,z1:float)->void:
 var start=int(_counts[role]);var n=16 if _near else 8;var rings=[]
 for z in [z0,z1]:
  var outer=[];var inner=[]
  for i in range(n+1):
   var a=PI*float(i)/n;var d=Vector2(cos(a),sin(a))
   outer.append(xf*Vector3(c.x+d.x*(r+.10),c.y+d.y*(r+.10),z))
   inner.append(xf*Vector3(c.x+d.x*(r+.012),c.y+d.y*(r+.012),z))
  rings.append([outer,inner])
 for i in range(n):
  var a=PI*(i+.5)/n;var dir=xf.basis*Vector3(cos(a),sin(a),0)
  var j=i+1
  _face(role,rings[0][0][i],rings[0][0][j],rings[1][0][j],dir);_face(role,rings[0][0][i],rings[1][0][j],rings[1][0][i],dir)
  _face(role,rings[0][1][i],rings[0][1][j],rings[1][1][j],-dir);_face(role,rings[0][1][i],rings[1][1][j],rings[1][1][i],-dir)
  for k in [0,1]:
   var f=xf.basis.z*(1.0 if k==1 else -1.0)
   _face(role,rings[k][0][i],rings[k][0][j],rings[k][1][j],f);_face(role,rings[k][0][i],rings[k][1][j],rings[k][1][i],f)
 for i in [0,n]:
  var dir=-xf.basis.y
  _face(role,rings[0][0][i],rings[0][1][i],rings[1][1][i],dir);_face(role,rings[0][0][i],rings[1][1][i],rings[1][0][i],dir)
 _reg(role,name,start)
func _arched_bay(yaw:float,center:float,cell:float,zface:float)->void:
 var low=.48;var spring=3.68;var high=5.08;var lower=1.20;var r=.62
 var pier=(cell-2*r)*.5;var tr=Transform3D(Basis(Vector3.UP,yaw),Vector3.ZERO)
 for s in [-1.0,1.0]:
  _place("Cast","Real arched hall side masonry pier",Vector3(center+s*(r+pier*.5),(high+low)*.5,zface-.12),Vector3(pier,high-low,.24),yaw)
 _place("Cast","Real arched native lower wall panel",Vector3(center,(lower+low)*.5,zface-.12),Vector3(2*r,lower-low,.24),yaw)
 _place("Zinc","Opaque inset nonfunctional blind arch backing",Vector3(center,(lower+spring+r)*.5,zface-.36),Vector3(2*r+.02,spring+r-lower+.02,.04),yaw)
 var poly=PackedVector2Array();var n=16 if _near else 8
 for i in range(n+1):
  var a=PI-PI*float(i)/n
  poly.append(Vector2(center+cos(a)*r,spring+sin(a)*r))
 poly.append(Vector2(center+r,high));poly.append(Vector2(center-r,high))
 _spandrel("Cast","Real concave solids above arched aperture",poly,tr,zface-.24,zface)
 _arch_trim("Stone","Actual sculpted raised curved arch trim",tr,Vector2(center,spring),r,zface-.012,zface+.07)
 _place("Stone","Projected native arch sill",Vector3(center,lower-.035,zface+.025),Vector3(1.38,.11,.19),yaw)
func _market()->void:
 _base("Stone","Long market detached stone plinth",[[0.0,14.30,8.28],[.17,14.30,8.28],[.34,14.16,8.16],[.48,14.03,8.03]])
 for side in range(4):
  var yaw=PI*.5*side;var width=14.0 if side%2==0 else 8.0;var depth=8.0 if side%2==0 else 14.0;var count=7 if side%2==0 else 4
  for i in range(count):_arched_bay(yaw,-width*.5+width/count*(i+.5),width/count,depth*.5)
 for sx in [-1.0,1.0]:
  for sz in [-1.0,1.0]:
   _place("Stone","Dimensional full height market corner pier",Vector3(sx*6.95,3.0,sz*3.95),Vector3(.28,5.04,.28))
 _base("Stone","Actual molded market spring eave",[[5.08,14.08,8.08],[5.17,14.36,8.37],[5.30,14.36,8.37],[5.38,14.15,8.16]])
 # Main actual closed broad barrel roof. Convex y/z profile with genuine near/far curved silhouette.
 var n=32 if _near else 16;var profile=PackedVector2Array()
 for i in range(n+1):
  var a=-PI*.5+PI*i/n
  profile.append(Vector2(5.35+2.64*cos(a),4.25*sin(a)))
 profile.append(Vector2(5.14,4.25));profile.append(Vector2(5.14,-4.25))
 _roof_prism("Zinc","Actual curved barrel-vaulted long market roof",14.55,profile,Transform3D.IDENTITY)
 var ribs=[-5.45,-2.72,0.0,2.72,5.45] if _near else [-5.45,0.0,5.45]
 var steps=n
 for x in ribs:
  var c:Array[Vector3]=[];var ns:Array[Vector3]=[]
  for i in range(steps+1):
   var t=lerpf(-PI*.5,PI*.5,float(i)/steps)
   var norm=Vector3(0,cos(t),sin(t)).normalized()
   c.append(Vector3(x,5.35+2.64*cos(t),4.25*sin(t))+norm*.019);ns.append(norm)
  _rib("Zinc","Actual raised physical transverse curved roof rib",c,ns,Vector3.RIGHT)
 for sx in [-1.0,1.0]:
  for sz in [-1.0,1.0]:
   _place("Stone","Closed end ornamental pilaster silhouette",Vector3(sx*6.92,5.12,sz*3.80),Vector3(.65,3.0,.68))
   _place("Stone","Sculpted end pylon cap",Vector3(sx*6.92,6.66,sz*3.80),Vector3(.84,.22,.87))
func _landmark_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 if curved_form==CurvedForm.GRESHAM_DOMED_ROTUNDA:_rotunda()
 else:_market()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index()
  var m=MeshInstance3D.new();m.name=role;m.mesh=st.commit();m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=45.0 if near else 115.0;m.visibility_range_end=115.0 if near else 480.0;root.add_child(m)
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var a=_landmark_tier(true);var b=_landmark_tier(false)
 var bounds=AABB();var first=true
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
 # Original static non-playable backdrop sculptures only, no real use or mechanisms.
