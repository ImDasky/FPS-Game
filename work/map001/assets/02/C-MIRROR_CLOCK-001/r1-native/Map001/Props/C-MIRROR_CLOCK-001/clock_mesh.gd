@tool
extends MeshInstance3D
## RILL corridor clock, wall centre at origin; +Z faces into the room; all profile inputs mm.
## Meshes are generated once per LOD, shared by instances. No external baked geometry.
@export_enum("Close","Distance") var detail:int=0
const BASE="res://Map001/Props/C-MIRROR_CLOCK-001/"
const DIAL_COLOR=preload("dial_color.svg")
const DIAL_ROUGH=preload("dial_roughness.svg")
const DIAL_NORMAL=preload("dial_ink_normal.png")
static var cache:Dictionary={}
const CASE=0
const METAL=1
const PAPER=2
const LENS=3
const COAT=Color(.064,.098,.098,1)
const NEEDLE=Color(.012,.017,.016,1)
const OXIDE=Color(.39,.039,.019,1)
const W=Color.WHITE
var groups:Array=[]
func _ready():
 if not cache.has(detail):cache[detail]=build_mesh(detail)
 mesh=cache[detail]
func _vertex(slot:int,p:Vector3,n:Vector3,uv:Vector2,c:Color):
 var b=groups[slot];var idx=b[0].size()
 var nn=n.normalized()
 var tang=Vector3(cos(atan2(p.x,p.y)),-sin(atan2(p.x,p.y)),0)
 var sign=1.
 if slot==PAPER:
  tang=Vector3.RIGHT
  # Actual engine Mikk frame replaces this seed during surface construction.
 elif uv.x<0.:
  # The solid hand coating still receives non-degenerate face and edge UVs.
  if abs(nn.z)>.6:
   uv=Vector2(.5+p.x/320.,.5-p.y/320.);tang=Vector3.RIGHT
  elif abs(nn.x)>abs(nn.y):
   uv=Vector2(.5+p.y/320.,p.z/44.);tang=Vector3.UP
  else:
   uv=Vector2(.5+p.x/320.,p.z/44.);tang=Vector3.RIGHT
 tang-=nn*tang.dot(nn)
 if tang.length_squared()<.00001:tang=nn.cross(Vector3.RIGHT if abs(nn.x)<.8 else Vector3.UP)
 tang=tang.normalized()
 b[0].append(p*.001);b[1].append(nn);b[2].append(uv);b[3].append(c)
 b[4].append_array([tang.x,tang.y,tang.z,sign])
 return idx
func _tri(slot:int,a:int,b:int,c:int):groups[slot][5].append_array([a,b,c])
func _rpoint(p:Vector2,t:float,ox:float,oy:float):
 return Vector3(ox+p.x*sin(t),oy+p.x*cos(t),p.y)
func lathe(slot:int,profile:Array,seg:int,col:Color,ox:=0.,oy:=0.):
 for j in range(profile.size()-1):
  var f:Vector2=profile[j];var t:Vector2=profile[j+1]
  var dir=t-f
  for i in range(seg):
   var a=TAU*i/seg;var b=TAU*(i+1)/seg
   var n0=Vector3(sin(a)*dir.y,cos(a)*dir.y,-dir.x).normalized()
   var n1=Vector3(sin(b)*dir.y,cos(b)*dir.y,-dir.x).normalized()
   var i0=_vertex(slot,_rpoint(f,a,ox,oy),n0,Vector2(float(i)/seg,float(j)/(profile.size()-1)),col)
   var i1=_vertex(slot,_rpoint(f,b,ox,oy),n1,Vector2(float(i+1)/seg,float(j)/(profile.size()-1)),col)
   var i2=_vertex(slot,_rpoint(t,b,ox,oy),n1,Vector2(float(i+1)/seg,float(j+1)/(profile.size()-1)),col)
   var i3=_vertex(slot,_rpoint(t,a,ox,oy),n0,Vector2(float(i)/seg,float(j+1)/(profile.size()-1)),col)
   if f.x>.0001:_tri(slot,i0,i1,i2)
   if t.x>.0001:_tri(slot,i0,i2,i3)
func disk(slot:int,r:float,z:float,seg:int,col:Color):
 var ic=_vertex(slot,Vector3(0,0,z),Vector3.BACK,Vector2(.5,.5),col)
 var ids=[]
 for i in range(seg):
  var t=TAU*i/seg;var x=r*sin(t);var y=r*cos(t)
  ids.append(_vertex(slot,Vector3(x,y,z),Vector3.BACK,Vector2(.5+.5*x/r,.5-.5*y/r),col))
 for i in range(seg):_tri(slot,ic,ids[i],ids[(i+1)%seg])
func hand(outline:Array,ang:float,z:float,h:float,bev:float,col:Color):
 # Independent physical prisms; clock angles increase clockwise from Y-up.
 var cs=cos(ang);var sn=sin(ang);var a=PackedVector2Array();var avg=Vector2.ZERO
 for v in outline:
  var v2=Vector2(v.x*cs+v.y*sn,-v.x*sn+v.y*cs);a.append(v2);avg+=v2
 avg/=a.size()
 if not Geometry2D.is_polygon_clockwise(a):a.reverse()
 var inner=PackedVector2Array()
 for i in range(a.size()):
  # Exact constant normal offset for both adjacent straight edges, bounded at acute tips.
  var prev=a[(i-1+a.size())%a.size()];var next=a[(i+1)%a.size()]
  var e0=(a[i]-prev).normalized();var e1=(next-a[i]).normalized()
  var n0=Vector2(e0.y,-e0.x);var n1=Vector2(e1.y,-e1.x)
  var inward=(n0+n1).normalized()
  inner.append(a[i]+inward*minf(bev/maxf(.15,n0.dot(inward)),bev*3.))
 var ids=[]
 for v in inner:ids.append(_vertex(CASE,Vector3(v.x,v.y,z+h),Vector3.BACK,Vector2(-1,-1),col))
 var cap=Geometry2D.triangulate_polygon(inner)
 for i in range(0,cap.size(),3):_tri(CASE,ids[cap[i]],ids[cap[i+2]],ids[cap[i+1]])
 var base_ids=[]
 for v in a:base_ids.append(_vertex(CASE,Vector3(v.x,v.y,z),Vector3.FORWARD,Vector2(-1,-1),col))
 var bottom=Geometry2D.triangulate_polygon(a)
 for i in range(0,bottom.size(),3):_tri(CASE,base_ids[bottom[i]],base_ids[bottom[i+1]],base_ids[bottom[i+2]])
 for i in range(a.size()):
  var j=(i+1)%a.size()
  var v0=a[i];var v1=a[j];var i0=inner[i];var i1=inner[j]
  var e=(v1-v0).normalized();var n=Vector3(-e.y,e.x,0)
  var q0=_vertex(CASE,Vector3(v0.x,v0.y,z),n,Vector2(-1,-1),col);var q1=_vertex(CASE,Vector3(v1.x,v1.y,z),n,Vector2(-1,-1),col)
  var q2=_vertex(CASE,Vector3(v1.x,v1.y,z+h-bev),n,Vector2(-1,-1),col);var q3=_vertex(CASE,Vector3(v0.x,v0.y,z+h-bev),n,Vector2(-1,-1),col)
  _tri(CASE,q0,q1,q2);_tri(CASE,q0,q2,q3)
  var bn=(n+Vector3.BACK).normalized()
  q0=_vertex(CASE,Vector3(v0.x,v0.y,z+h-bev),bn,Vector2(-1,-1),col);q1=_vertex(CASE,Vector3(v1.x,v1.y,z+h-bev),bn,Vector2(-1,-1),col)
  q2=_vertex(CASE,Vector3(i1.x,i1.y,z+h),bn,Vector2(-1,-1),col);q3=_vertex(CASE,Vector3(i0.x,i0.y,z+h),bn,Vector2(-1,-1),col)
  _tri(CASE,q0,q1,q2);_tri(CASE,q0,q2,q3)
func make_materials()->Array:
 var coat=StandardMaterial3D.new();coat.resource_name="Matte enamel and coated hands";coat.vertex_color_use_as_albedo=true;coat.roughness=.48;coat.metallic=.04
 var satin=StandardMaterial3D.new();satin.resource_name="Rolled stainless trim and shaft";satin.albedo_color=Color(.57,.60,.57);satin.metallic=.94;satin.roughness=.33
 var dial=StandardMaterial3D.new();dial.resource_name="Printed dial, pigment and ink relief";dial.albedo_texture=DIAL_COLOR;dial.roughness_texture=DIAL_ROUGH;dial.roughness=1.;dial.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
 dial.normal_enabled=true;dial.normal_texture=DIAL_NORMAL;dial.normal_scale=1.;dial.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 var lens=StandardMaterial3D.new();lens.resource_name="Clear convex acrylic lens";lens.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;lens.albedo_color=Color(.88,.92,.92,.065);lens.roughness=.09;lens.metallic=.0
 return [coat,satin,dial,lens]
func build_mesh(lod:int)->ArrayMesh:
 var seg=96 if lod==0 else 28;var small=32 if lod==0 else 12
 groups=[];for i in range(4):groups.append([[],[],[],[],[],[]])
 # Rear standoff has a planar wall seat at z=0; the inner back pan is raised 1.8 mm.
 var casing=[Vector2(0,1.8),Vector2(119,1.8),Vector2(120.6,0),Vector2(130.2,0),Vector2(132.0,1.2),Vector2(132.2,3.1),Vector2(153.2,3.1),Vector2(155.2,4.1),Vector2(156.1,6.0),Vector2(156.15,8.6),Vector2(155.35,9.0),Vector2(155.4,9.8),Vector2(156.2,10.2),Vector2(158.9,31.2),Vector2(159.8,33.4),Vector2(160.0,35.4),Vector2(159.85,37.3),Vector2(159.1,38.5),Vector2(157.9,39.15),Vector2(155.75,39.55),Vector2(154.7,38.5),Vector2(151.1,37.6),Vector2(147.1,32.2),Vector2(145.2,26.1),Vector2(144.4,24.5)]
 if lod==1:casing=[Vector2(0,1.8),Vector2(120,1.8),Vector2(121,0),Vector2(130.2,0),Vector2(155.2,4.1),Vector2(160,36),Vector2(155.75,39.55),Vector2(144.4,24.5)]
 lathe(CASE,casing,seg,COAT)
 var rim=[Vector2(156.7,38.75),Vector2(157.2,39.45),Vector2(156.3,40.25),Vector2(154.5,40.5),Vector2(152.65,39.95),Vector2(151.6,38.85),Vector2(151.5,37.55)] if lod==0 else [Vector2(156.7,38.75),Vector2(157.2,39.45),Vector2(154.5,40.5),Vector2(151.5,37.55)]
 lathe(METAL,rim,seg,W)
 # Face deliberately recessed behind the return. Glass is an independent shallow lens.
 disk(PAPER,145.4,24.6,seg,W)
 var lens=[Vector2(0,44.0),Vector2(48,43.85),Vector2(96,43.00),Vector2(127,41.95),Vector2(151.8,39.4),Vector2(151.8,38.5)] if lod==0 else [Vector2(0,44.0),Vector2(110,42.6),Vector2(151.8,39.4),Vector2(151.8,38.5)]
 lathe(LENS,lens,seg,W)
 # The glass source above runs outward; reverse just that group to face +Z.
 var lens_group=groups[LENS]
 for k in range(0,lens_group[5].size(),3):
  var tmp=lens_group[5][k+1];lens_group[5][k+1]=lens_group[5][k+2];lens_group[5][k+2]=tmp
 for k in range(lens_group[1].size()):lens_group[1][k]=-lens_group[1][k]
 # Original fixed display time 10:08:38; hands are stacked with actual axial gaps.
 lathe(METAL,[Vector2(0,24.59),Vector2(6.1,24.59),Vector2(6.1,26.5),Vector2(5.2,27.05),Vector2(0,27.05)],small,W)
 # A single enclosed spindle intersects both collars, physically supporting all three hands.
 lathe(METAL,[Vector2(0,26.92),Vector2(1.48,26.92),Vector2(1.48,30.96),Vector2(1.30,31.14),Vector2(0,31.14)],16 if lod==0 else 8,W)
 hand([Vector2(-3.0,-12),Vector2(-4.2,8),Vector2(-3.3,50),Vector2(-1.4,73),Vector2(0,76),Vector2(1.4,73),Vector2(3.3,50),Vector2(4.2,8),Vector2(3,-12)],TAU*(10.+8./60.+38./3600.)/12.,27.2,.85,.18,NEEDLE)
 hand([Vector2(-2.1,-14),Vector2(-2.8,10),Vector2(-1.6,101),Vector2(0,111),Vector2(1.6,101),Vector2(2.8,10),Vector2(2.1,-14)],TAU*(8.+38./60.)/60.,29.0,.70,.15,NEEDLE)
 hand([Vector2(-.9,-29),Vector2(-1.55,-27),Vector2(-1.55,-17),Vector2(-.85,-15),Vector2(-.64,111),Vector2(0,123),Vector2(.64,111),Vector2(.85,-15),Vector2(1.55,-17),Vector2(1.55,-27),Vector2(.9,-29)],TAU*38./60.,30.8,.52,.11,OXIDE)
 lathe(METAL,[Vector2(0,30.9),Vector2(3.5,30.9),Vector2(3.8,31.25),Vector2(3.75,32.35),Vector2(3.2,32.8),Vector2(0,32.8)],small,W)
 var mats=make_materials();var m=ArrayMesh.new();m.resource_name="RILL service clock "+("near" if lod==0 else "far")
 for slot in range(groups.size()):
  var b=groups[slot];var a=[];a.resize(Mesh.ARRAY_MAX)
  a[Mesh.ARRAY_VERTEX]=PackedVector3Array(b[0]);a[Mesh.ARRAY_NORMAL]=PackedVector3Array(b[1]);a[Mesh.ARRAY_TEX_UV]=PackedVector2Array(b[2]);a[Mesh.ARRAY_COLOR]=PackedColorArray(b[3]);a[Mesh.ARRAY_TANGENT]=PackedFloat32Array(b[4]);a[Mesh.ARRAY_INDEX]=PackedInt32Array(b[5])
  if slot==PAPER:
   # Build the signed tangent frame from this actual indexed geometry and UVs using native Mikk.
   var face=SurfaceTool.new();face.begin(Mesh.PRIMITIVE_TRIANGLES)
   for idx in a[Mesh.ARRAY_INDEX]:
    face.set_normal(a[Mesh.ARRAY_NORMAL][idx]);face.set_uv(a[Mesh.ARRAY_TEX_UV][idx]);face.set_color(a[Mesh.ARRAY_COLOR][idx]);face.add_vertex(a[Mesh.ARRAY_VERTEX][idx])
   face.index();face.generate_tangents();a=face.commit_to_arrays()
  m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);m.surface_set_material(slot,mats[slot]);m.surface_set_name(slot,["Housing and hands","Rolled rim and post","Printed face","Acrylic lens"][slot])
 groups.clear();return m
