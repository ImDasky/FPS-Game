extends "res://civic-skyline-landmark-drafts/skyline_landmark_family.gd"
## Reuse exact existing shared physical native profile/window helper source. New distinct scenery only.
enum BuildingForm { RESIDENTIAL_GABLED_TERRACE, INDUSTRIAL_SAWTOOTH_HALL }
@export var building_form:BuildingForm=BuildingForm.RESIDENTIAL_GABLED_TERRACE
func _roof_prism(role:String,label:String,span:float,profile:PackedVector2Array,xf:Transform3D)->void:
 # True closed pitched roof extrusion through actual y/z profile, not a flat graphic.
 var start=int(_counts[role]);var rings=[];var xs=[-span*0.5,span*0.5]
 if _near:xs=[-span*0.5,-span*0.5+0.08,span*0.5-0.08,span*0.5]
 var center=Vector2.ZERO
 for p in profile:center+=p
 center/=float(profile.size())
 for k in range(xs.size()):
  var ring=[]
  var inset=0.987 if _near and (k==0 or k==xs.size()-1) else 1.0
  for q in profile:
   var uv=center+(q-center)*inset
   ring.append(xf*Vector3(xs[k],uv.x,uv.y))
  rings.append(ring)
 for k in range(xs.size()-1):
  for i in range(profile.size()):
   var j=(i+1)%profile.size()
   var a:Vector3=rings[k][i];var b:Vector3=rings[k][j];var c:Vector3=rings[k+1][j];var d:Vector3=rings[k+1][i]
   var mid=xf*Vector3((xs[k]+xs[k+1])*0.5,center.x,center.y)
   var direction=(a+b+c+d)*0.25-mid
   _face(role,a,b,c,direction);_face(role,a,c,d,direction)
 var indices=Geometry2D.triangulate_polygon(profile)
 assert(indices.size()==(profile.size()-2)*3)
 for i in range(0,indices.size(),3):
  var a=indices[i];var b=indices[i+1];var c=indices[i+2]
  _face(role,rings[0][a],rings[0][b],rings[0][c],-xf.basis.x)
  _face(role,rings[-1][a],rings[-1][b],rings[-1][c],xf.basis.x)
 _reg(role,label,start)
func _terrace()->void:
 _base("Stone","Layered detached residential podium",[[0.0,12.45,8.45],[0.14,12.45,8.45],[0.31,12.30,8.30],[0.48,12.02,8.02]])
 _shaft_box("Cast","Residential terrace real recessed vertical sash pattern",12.0,8.0,0.48,9.20,3,6,4)
 _base("Stone","Residential eave cornice and physical shadow course",[[9.20,12.10,8.10],[9.29,12.45,8.47],[9.43,12.45,8.47],[9.48,12.19,8.21]])
 var gable=PackedVector2Array([Vector2(9.42,-4.22),Vector2(11.94,0),Vector2(9.42,4.22),Vector2(9.25,4.22),Vector2(9.25,-4.22)])
 _roof_prism("Zinc","Actual residential full pitched gable hull",12.6,gable,Transform3D.IDENTITY)
 _place("Stone","Raised actual decorative roof ridge molding",Vector3(0,11.94,0),Vector3(12.65,0.12,0.17))
 # Dormers remain real distinctive silhouettes in each tier, with deeper physical backing.
 for side in [0,2]:
  var yaw=PI*0.5*side
  for x in [-3.1,3.1]:
   _bay("Cast","Actual residential roof dormer with physical inset sash",yaw,x,10.27,1.56,1.38,2.36,0.78,0.27,1.10)
   var turn=Basis(Vector3.UP,yaw)
   var pos=turn*Vector3(x,0,2.20)
   var dprofile=PackedVector2Array([Vector2(11.66,-0.84),Vector2(12.26,0),Vector2(11.66,0.84),Vector2(11.56,0.84),Vector2(11.56,-0.84)])
   _roof_prism("Zinc","Physical individual dormer gabled crown",1.34,dprofile,Transform3D(turn*Basis(Vector3.UP,PI*0.5),pos))
 # Inert ornamental roof piers, closed tops. No operating chimney or real system.
 for x in [-4.45,4.45]:
  _place("Stone","Closed decorative roof pier silhouette",Vector3(x,12.23,0),Vector3(0.62,1.37,0.65))
  _place("Stone","Pier molded crown",Vector3(x,12.93,0),Vector3(0.79,0.15,0.81))
func _warehouse()->void:
 _base("Stone","Industrial detached molded broad plinth",[[0.0,16.30,12.3],[0.14,16.30,12.3],[0.33,16.16,12.16],[0.46,16.01,12.01]])
 for side in range(4):
  var yaw=PI*.5*side;var width=16.0 if side%2==0 else 12.0
  var depth=12.0 if side%2==0 else 16.0;var count=4 if side%2==0 else 3;var step=width/count
  for i in range(count):
   var x=-width*.5+step*(i+.5)
   _bay("Cast","Inert broad industrial service-side blind aperture",yaw,x,0.46,step,3.45,depth*.5,step*.68,0.18,3.08)
   _bay("Cast","Actual raised industrial clerestory blind band",yaw,x,3.91,step,2.32,depth*.5,step*.65,0.50,1.68)
  for i in range(1,count):
   var x=-width*.5+step*i
   _place("Stone","Industrial dimensional vertical facade pilaster",Vector3(x,3.25,depth*.5+0.045),Vector3(0.19,5.75,0.34),yaw)
 for sx in [-1.0,1.0]:
  for sz in [-1.0,1.0]:
   _place("Stone","Full sculpted cast hall corner return",Vector3(sx*7.93,3.34,sz*5.93),Vector3(0.30,5.76,0.30))
 _base("Stone","Industrial molded continuous eave line",[[6.23,16.05,12.05],[6.32,16.42,12.42],[6.50,16.42,12.42],[6.57,16.28,12.28]])
 # Three actual asymmetric sawtooth roof solids: distinct physical industrial roof profile.
 var width=12.36/3.0
 for i in range(3):
  var z0=-6.18+width*i;var z1=z0+width
  var upper=PackedVector2Array([Vector2(6.50,z0),Vector2(8.68,z0+width*0.77),Vector2(8.55,z0+width*0.82),Vector2(6.50,z1),Vector2(6.25,z1),Vector2(6.25,z0)])
  _roof_prism("Zinc","Actual asymmetric sawtooth roof volume %d"%i,16.5,upper,Transform3D.IDENTITY)
  _place("Stone","Sawtooth ridge relief %d"%i,Vector3(0,8.67,z0+width*.77),Vector3(16.48,0.13,0.15))
  if _near:
   # Thin physical raised transverse decorative roof ribbons; not operational services.
   for x in [-5.5,0,5.5]:
    _place("Zinc","Shallow industrial raised decorative roof strip",Vector3(x,6.53,z0+0.18),Vector3(0.14,0.14,0.44))
func _building_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 if building_form==BuildingForm.RESIDENTIAL_GABLED_TERRACE:_terrace()
 else:_warehouse()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role]
  st.generate_tangents();st.index()
  var m=MeshInstance3D.new();m.name=role;m.mesh=st.commit();m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=45.0 if near else 110.0;m.visibility_range_end=110.0 if near else 450.0
  root.add_child(m)
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var near=_building_tier(true);var far=_building_tier(false)
 var box=AABB();var first=true
 for root in [near,far]:
  for m:MeshInstance3D in root.get_children():
   if first:box=m.mesh.get_aabb();first=false
   else:box=box.merge(m.mesh.get_aabb())
 for root in [near,far]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=box
 # No collision, actual game map placement, playable interiors or functioning equipment.
