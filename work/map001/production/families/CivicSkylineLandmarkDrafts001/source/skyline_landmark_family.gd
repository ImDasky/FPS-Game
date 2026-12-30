extends Node3D
## Original distant-only fictional civic architecture/scenery, not usable structures.
enum Landmark { BELFORD_CLOCK_TOWER, ALDERLINE_STEPPED_TOWER }
@export var landmark:Landmark=Landmark.BELFORD_CLOCK_TOWER
const MATS={
 "Stone":preload("res://MAT_URB_Stone_Plinth_001.tres"),
 "Cast":preload("res://MAT_URB_Concrete_Cast_001.tres"),
 "Zinc":preload("res://MAT_URB_Zinc_Weathered_001.tres"),
 "Plaster":preload("res://MAT_URB_Plaster_Painted_001.tres")
}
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
func _rect(w:float,d:float,ch:float)->Array[Vector2]:
 var a=w*0.5;var b=d*0.5
 if ch<0.000001:return [Vector2(-a,-b),Vector2(a,-b),Vector2(a,b),Vector2(-a,b)]
 return [Vector2(-a+ch,-b),Vector2(a-ch,-b),Vector2(a,-b+ch),Vector2(a,b-ch),Vector2(a-ch,b),Vector2(-a+ch,b),Vector2(-a,b-ch),Vector2(-a,-b+ch)]
func _profile(role:String,name:String,levels:Array,xf:Transform3D,beveled:bool)->void:
 # Physical closed chamfered outline roof, cornice, shaft, pilaster or return.
 var start=int(_counts[role]);var rings=[];var n=8 if beveled else 4
 for row in levels:
  var p=_rect(row[1],row[2],minf(row[1],row[2])*0.095 if beveled else 0.0)
  var ring=[]
  for v in p:ring.append(xf*Vector3(v.x,row[0],v.y))
  rings.append(ring)
 for k in range(rings.size()-1):
  for i in range(n):
   var j=(i+1)%n;var a:Vector3=rings[k][i];var b:Vector3=rings[k][j];var c:Vector3=rings[k+1][j];var d:Vector3=rings[k+1][i]
   var ctr=xf*Vector3(0,(levels[k][0]+levels[k+1][0])*0.5,0)
   var dir=(a+b+c+d)*0.25-ctr
   _face(role,a,b,c,dir);_face(role,a,c,d,dir)
 for i in range(n):
  var j=(i+1)%n
  _face(role,xf*Vector3(0,levels[0][0],0),rings[0][i],rings[0][j],-xf.basis.y)
  _face(role,xf*Vector3(0,levels[-1][0],0),rings[-1][i],rings[-1][j],xf.basis.y)
 _reg(role,name,start)
func _box(role:String,name:String,size:Vector3,xf:Transform3D)->void:
 var h=size.y*0.5;var b=minf(minf(size.x,size.z)*0.14,size.y*0.14)
 var p=[[-h,size.x*0.94,size.z*0.94],[-h+b,size.x,size.z],[h-b,size.x,size.z],[h,size.x*0.94,size.z*0.94]] if _near else [[-h,size.x,size.z],[h,size.x,size.z]]
 _profile(role,name,p,xf,_near)
func _place(role:String,name:String,center:Vector3,size:Vector3,yaw:float=0.0,roll:float=0.0)->void:
 var turn=Basis(Vector3.UP,yaw)
 var xf=Transform3D(turn*Basis(Vector3.BACK,roll),turn*center)
 _box(role,name,size,xf)
func _base(role:String,name:String,levels:Array)->void:_profile(role,name,levels,Transform3D.IDENTITY,true if _near else false)
func _bay(role:String,label:String,yaw:float,center:float,base_y:float,cell:float,h:float,zface:float,opening_width:float,opening_lo:float,opening_hi:float)->void:
 # Four actual solid architectural returns, backing deeper in 3D; no paint-only window.
 var w=(cell-opening_width)*0.5
 var yc=base_y+h*0.5
 for signv in [-1.0,1.0]:
  _place(role,label+" vertical real pier",Vector3(center+signv*(opening_width*0.5+w*0.5),yc,zface-0.12),Vector3(w,h,0.24),yaw)
 _place(role,label+" real sill wall band",Vector3(center,base_y+opening_lo*0.5,zface-0.12),Vector3(opening_width,opening_lo,0.24),yaw)
 _place(role,label+" real lintel wall band",Vector3(center,base_y+(opening_hi+h)*0.5,zface-0.12),Vector3(opening_width,h-opening_hi,0.24),yaw)
 _place("Zinc",label+" opaque deeply inset native window backing",Vector3(center,base_y+(opening_lo+opening_hi)*0.5,zface-0.36),Vector3(opening_width+0.025,opening_hi-opening_lo+0.025,0.04),yaw)
 _place("Stone",label+" projecting actual sill ledge",Vector3(center,base_y+opening_lo-0.035,zface+0.025),Vector3(opening_width+0.14,0.10,0.20),yaw)
 if _near:
  _place("Zinc",label+" central sculpted window division",Vector3(center,base_y+(opening_lo+opening_hi)*0.5,zface-0.285),Vector3(0.055,opening_hi-opening_lo,0.09),yaw)
  for signv in [-1.0,1.0]:
   _place("Stone",label+" dimensional window side reveal",Vector3(center+signv*(opening_width*0.5+0.035),base_y+(opening_lo+opening_hi)*0.5,zface+0.014),Vector3(0.075,opening_hi-opening_lo,0.08),yaw)
func _shaft_box(role:String,label:String,w:float,d:float,y0:float,y1:float,rows:int,nx:int,nz:int)->void:
 var h=(y1-y0)/rows
 for side in range(4):
  var count=nx if side%2==0 else nz
  var width=w if side%2==0 else d
  var depth=d if side%2==0 else w
  var c=width/count
  for row in range(rows):
   for x in range(count):
    var center=-width*0.5+c*(x+0.5)
    _bay(role,label+" row%d bay%d face%d"%[row,x,side],PI*0.5*side,center,y0+h*row,c,h,depth*0.5,c*0.43,h*0.24,h*0.76)
 # Actual dimensional outer corner quoin/pilaster closure over butt interfaces.
 for sx in [-1.0,1.0]:
  for sz in [-1.0,1.0]:
   _place("Stone",label+" full height dimensional corner strip",Vector3(sx*(w*0.5-0.06),(y0+y1)*0.5,sz*(d*0.5-0.06)),Vector3(0.27,y1-y0,0.27))
func _dial(role:String,name:String,center:Vector3,yaw:float,inner:float,outer:float,z0:float,z1:float)->void:
 var start=int(_counts[role]);var n=32 if _near else 12
 var xf=Transform3D(Basis(Vector3.UP,yaw),Basis(Vector3.UP,yaw)*center)
 var r=[]
 for z in [z0,z1]:
  var outer_ring=[];var inner_ring=[]
  for i in range(n):
   var a=TAU*float(i)/n
   outer_ring.append(xf*Vector3(cos(a)*outer,sin(a)*outer,z))
   inner_ring.append(xf*Vector3(cos(a)*inner,sin(a)*inner,z))
  r.append([outer_ring,inner_ring])
 for i in range(n):
  var j=(i+1)%n
  var outer_dir=xf.basis*Vector3(cos(TAU*(i+0.5)/n),sin(TAU*(i+0.5)/n),0.0)
  _face(role,r[0][0][i],r[0][0][j],r[1][0][j],outer_dir);_face(role,r[0][0][i],r[1][0][j],r[1][0][i],outer_dir)
  if inner>0.0:
   _face(role,r[0][1][i],r[0][1][j],r[1][1][j],-outer_dir);_face(role,r[0][1][i],r[1][1][j],r[1][1][i],-outer_dir)
   for k in [0,1]:
    var dir=xf.basis.z*(1.0 if k==1 else -1.0)
    _face(role,r[k][0][i],r[k][0][j],r[k][1][j],dir);_face(role,r[k][0][i],r[k][1][j],r[k][1][i],dir)
  else:
   _face(role,xf*Vector3(0,0,z0),r[0][0][i],r[0][0][j],-xf.basis.z)
   _face(role,xf*Vector3(0,0,z1),r[1][0][i],r[1][0][j],xf.basis.z)
 _reg(role,name,start)
func _clock_tower()->void:
 _base("Stone","Layered actual civic plinth",[[-0.0,4.50,4.50],[0.16,4.50,4.50],[0.27,4.35,4.35],[0.45,4.10,4.10]])
 _shaft_box("Cast","Narrow civic tower lower dark recessed sash bands",4.0,4.0,0.45,10.2,3,1,1)
 _base("Stone","Projecting actual upper string course",[[10.20,4.10,4.10],[10.32,4.30,4.30],[10.47,4.30,4.30],[10.60,3.76,3.76]])
 _base("Cast","Civic dial stage sculpted enclosed crown core",[[10.6,3.70,3.70],[12.90,3.70,3.70],[13.0,3.86,3.86]])
 for s in range(4):
  var yaw=s*PI*0.5
  _dial("Zinc","Actual static dial rim with central physical recess",Vector3(0,11.78,0),yaw,0.69,0.82,1.85,1.985)
  _dial("Plaster","Solid recessed decorative pale dial",Vector3(0,11.78,0),yaw,0.0,0.685,1.86,1.942)
  var tick_count=12 if _near else 4
  for k in range(tick_count):
   var t=TAU*float(k)/tick_count
   _place("Zinc","Raised static fictional dial mark",Vector3(-sin(t)*0.59,11.78+cos(t)*0.59,1.96),Vector3(0.065,0.13,0.035),yaw,t)
  for t in [-0.83,1.33]:
   _place("Zinc","Fixed purely decorative dial pointer",Vector3(-sin(t)*0.20,11.78+cos(t)*0.20,1.969),Vector3(0.055,0.42,0.035),yaw,t)
  for x in [-1.56,1.56]:
   _place("Stone","Upper crown side relief",Vector3(x,11.80,1.86),Vector3(0.17,2.20,0.16),yaw)
 _base("Stone","Deep projecting roof cornice",[[13.0,3.86,3.86],[13.08,4.20,4.20],[13.24,4.20,4.20],[13.34,4.04,4.04]])
 _base("Zinc","Actual hipped sloping skyline roof",[[13.32,4.08,4.08],[13.50,3.83,3.83],[14.95,0.86,0.58],[15.10,0.70,0.48]])
 _base("Stone","Raised top lantern silhouette",[[15.08,0.69,0.52],[15.22,0.69,0.52],[15.57,0.46,0.40],[15.70,0.20,0.18]])
func _stepped_tower()->void:
 _base("Stone","Modern civic broad stepped foundation-look scenic plinth",[[0.0,8.0,6.0],[0.18,8.0,6.0],[0.34,7.50,5.60],[0.55,6.30,4.30]])
 _shaft_box("Cast","Lower broad civic vertical recessed bay body",6.0,4.0,0.55,8.4,3,3,2)
 _base("Stone","Lower setback cornice articulated belt",[[8.4,6.1,4.1],[8.48,6.35,4.35],[8.65,6.35,4.35],[8.82,4.44,3.24]])
 _shaft_box("Cast","Narrower raised civic lantern recessed bay body",4.2,3.0,8.82,13.82,2,2,2)
 for side in range(4):
  var depth=3.0 if side%2==0 else 4.2
  var width=4.2 if side%2==0 else 3.0
  for x in [-width*0.40,0.0,width*0.40]:
   _place("Stone","Upper distinct vertical skyline fin",Vector3(x,11.32,depth*0.5+0.11),Vector3(0.10,4.7,0.43),PI*.5*side)
 _base("Stone","Stepped civic crown cornice layer one",[[13.82,4.40,3.20],[13.97,4.63,3.45],[14.14,4.63,3.45],[14.26,3.70,2.80]])
 _base("Cast","Setback upper lantern sculpted body",[[14.24,3.70,2.80],[14.34,3.50,2.60],[15.28,3.50,2.60],[15.48,2.55,1.95]])
 _base("Zinc","Dark inset skyline top crown band",[[15.46,2.55,1.95],[15.57,2.74,2.09],[15.82,2.74,2.09],[15.96,1.90,1.45]])
 _base("Stone","Final raised skyline stepped cap",[[15.95,1.90,1.45],[16.12,1.90,1.45],[16.43,1.40,1.02],[16.58,0.88,0.65]])
func _tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 if landmark==Landmark.BELFORD_CLOCK_TOWER:_clock_tower()
 else:_stepped_tower()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents()
  var m=MeshInstance3D.new();m.name=role;m.mesh=st.commit();m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=45.0 if near else 120.0;m.visibility_range_end=120.0 if near else 500.0
  root.add_child(m)
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var a=_tier(true);var b=_tier(false)
 var box=AABB();var first=true
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():
   if first:box=m.mesh.get_aabb();first=false
   else:box=box.merge(m.mesh.get_aabb())
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=box
 # Distant scenery only, no working mechanism, playable rooms, real structural design or collider.
