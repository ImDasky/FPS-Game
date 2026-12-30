extends "res://civic-natural-rock-drafts/natural_rock_family.gd"
## Two original peripheral hardscape stone sculptures. Material and real source grid reused unchanged.
## Authored planar weathered slab and physically stepped ledge macrogeometry, not a repeated cobble outline.
const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")
const SLAB_OUTLINE=[Vector2(1.0,.08),Vector2(.72,.85),Vector2(-.17,1.0),Vector2(-.91,.57),Vector2(-1.0,-.24),Vector2(-.61,-.85),Vector2(.14,-1.0),Vector2(.87,-.62)]
const LEDGE_OUTLINE=[Vector2(1.0,.10),Vector2(.66,.82),Vector2(-.24,.98),Vector2(-.95,.55),Vector2(-1.0,-.20),Vector2(-.69,-.76),Vector2(.18,-1.0),Vector2(.93,-.54)]
# Stations deliberately retain real lower bevel, broad split cap and separately inset ledge shoulder.
const SLAB_SECTIONS=[[0.0,.86,.85,0.0,0.0],[.12,.98,.95,0.0,0.0],[.50,1.0,1.0,.002,-.002],[.82,.96,.96,.004,-.003],[1.0,.86,.88,.006,-.003]]
const LEDGE_SECTIONS=[[0.0,.85,.84,0.0,0.0],[.09,.98,.97,0.0,0.0],[.25,1.0,1.0,-.006,0.0],[.41,.98,.98,-.004,0.0],[.45,.68,.69,.014,-.004],[.53,.68,.70,.014,-.004],[.76,.74,.72,.018,-.006],[.91,.64,.64,.024,-.009],[1.0,.58,.57,.024,-.009]]
var exact_compaction:Dictionary={}
func _offset()->float:return .412 if form==Form.WATERWORN_COBBLE else .739
func _height()->float:return .133 if form==Form.WATERWORN_COBBLE else .207
func _outline(j:float)->Vector2:
 var a=SLAB_OUTLINE if form==Form.WATERWORN_COBBLE else LEDGE_OUTLINE
 var t=j*float(a.size());var i=floori(t)%a.size()
 return a[i].lerp(a[(i+1)%a.size()],t-floorf(t))
func _section(row:Array,j:float)->Vector3:
 var o=_outline(j)
 var w=.188 if form==Form.WATERWORN_COBBLE else .192
 var d=.131 if form==Form.WATERWORN_COBBLE else .129
 var t=float(row[0])
 var yy=_height()+(o.x*.025-o.y*.009 if form==Form.WATERWORN_COBBLE else o.x*.017+o.y*.009)
 return Vector3(w*o.x*row[1]+row[3],t*yy,d*o.y*row[2]+row[4])
func _actual_relief(p:Vector3)->Vector3:
 if not source_relief or absf(p.y)<1e-8:return p
 var n=Vector3(p.x/.19,(p.y-_height()*.33)/.15,p.z/.13).normalized()
 var w=n.abs();w=Vector3(w.x*w.x,w.y*w.y,w.z*w.z);w/=maxf(w.x+w.y+w.z,1e-8)
 var h=_sample(p.z,p.y)*w.x+_sample(p.x,p.z)*w.y+_sample(p.x,p.y)*w.z
 return p+n*(h-.5)*.008*smoothstep(0.0,.035,p.y)
func _tier(near:bool)->MeshInstance3D:
 var sides=64 if near else 24
 var subs=3 if near else 1
 var caps=8 if near else 3
 var sections=SLAB_SECTIONS if form==Form.WATERWORN_COBBLE else LEDGE_SECTIONS
 var rows=[]
 for i in range(sections.size()-1):
  for j in range(subs):
   var t=float(j)/subs;var v=[]
   for k in range(5):v.append(lerpf(sections[i][k],sections[i+1][k],t))
   rows.append(v)
 rows.append(sections[-1])
 var base=[];var ring=[]
 for i in range(rows.size()):
  var mr=[];var rr=[]
  for j in range(sides):
   var p=_section(rows[i],float(j)/sides)
   mr.append(p);rr.append(_actual_relief(p))
  base.append(mr);ring.append(rr)
 var center=Vector3.ZERO
 for p in base[-1]:center+=p
 center/=float(sides)
 var cap_center=_actual_relief(center);var cap=[]
 for j in range(1,caps+1):
  var r=[]
  for i in range(sides):
   r.append(ring[-1][i] if j==caps else _actual_relief(center.lerp(base[-1][i],float(j)/caps)))
  cap.append(r)
 _st=SurfaceTool.new();_st.begin(Mesh.PRIMITIVE_TRIANGLES);_st.set_smooth_group(-1);_tri=0
 # Side strip UVs remain metric circumferential/vertical, actual faces consistently outward.
 for i in range(rows.size()-1):
  for j in range(sides):
   var k=(j+1)%sides
   var a:Vector3=ring[i][j];var b:Vector3=ring[i][k];var c:Vector3=ring[i+1][k];var d:Vector3=ring[i+1][j]
   var u0=Vector2(.93*float(j)/sides,rows[i][0]*_height());var u1=Vector2(.93*float(j+1)/sides,u0.y)
   var u2=Vector2(u1.x,rows[i+1][0]*_height());var u3=Vector2(u0.x,u2.y)
   _face(a,b,c,u0,u1,u2,-(b-a).cross(c-a));_face(a,c,d,u0,u2,u3,-(c-a).cross(d-a))
 # Bottom closed planar sole. Top cap is real radially subdivided displaced broad surface, not only fan around edge.
 for j in range(sides):
  var k=(j+1)%sides;var a:Vector3=ring[0][j];var b:Vector3=ring[0][k]
  _face(Vector3.ZERO,b,a,Vector2.ZERO,Vector2(b.x,b.z),Vector2(a.x,a.z),Vector3.DOWN)
  var c:Vector3=cap[0][j];var d:Vector3=cap[0][k]
  _face(cap_center,c,d,Vector2(cap_center.x,cap_center.z),Vector2(c.x,c.z),Vector2(d.x,d.z),Vector3.UP)
 for i in range(caps-1):
  for j in range(sides):
   var k=(j+1)%sides
   var a:Vector3=cap[i][j];var b:Vector3=cap[i+1][j];var c:Vector3=cap[i+1][k];var d:Vector3=cap[i][k]
   _face(a,b,c,Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2(c.x,c.z),Vector3.UP)
   _face(a,c,d,Vector2(a.x,a.z),Vector2(c.x,c.z),Vector2(d.x,d.z),Vector3.UP)
 _st.generate_tangents();_st.index();var mesh=_st.commit()
 var opt=OPT.new();mesh=opt._exact_native_compact(mesh,"result")
 var tier="Near" if near else "Far";exact_compaction[tier]=opt.exact_native_compaction_records["result"]
 opt.free()
 var m=MeshInstance3D.new();m.name=tier;m.mesh=mesh;m.mesh.surface_set_material(0,_material);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 if near:m.visibility_range_end=10.0
 else:m.visibility_range_begin=10.0
 mesh_records[tier]={"triangles":_tri,"physical_sides":sides,"physical_side_rings":rows.size(),"actual_cap_rings":caps}
 add_child(m);return m
