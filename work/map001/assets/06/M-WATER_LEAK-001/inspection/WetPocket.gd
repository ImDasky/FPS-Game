@tool
extends Node3D
## The fixture is deliberately a test coupon, not a new terrain library asset.
## r≤1 is the actual horizontal wet line; a shallow watertight bowl continues
## below it and climbs above it. No decal hovering over a flat uncut board.
@export var substrate:Material
var surface:MeshInstance3D
var water:MeshInstance3D
func boundary(t:float)->Vector2:
 var f:float=1.+.105*sin(3.*t+.61)+.052*cos(5.*t-.29)+.030*sin(7.*t+.33)
 return Vector2(.125*cos(t),.091*sin(t))*f
func push(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,n:Vector3)->void:
 var cp:Vector3=(b-a).cross(c-a)
 if cp.length_squared()<1.e-20:return
 for p:Vector3 in ([a,c,b] if cp.dot(n)>0 else [a,b,c]):st.set_normal(n);st.set_uv(Vector2(p.x*.4,p.z*.4));st.add_vertex(p)
func ring_mesh(liquid:bool)->ArrayMesh:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var sections:Array= [[0.,0.],[.26,0.],[.72,0.],[1.,0.]]if liquid else [[0.,-.0064],[.28,-.0063],[.56,-.0057],[.76,-.0042],[.92,-.0016],[1.,0.],[1.10,.0018],[1.27,.0027],[1.55,.0023],[2.1,.00285],[3.4,.00333],[5.5,.00351],[15.,.0037]]
 var count:=112
 for j in range(sections.size()-1):
  for k in count:
   var pp:Array[Vector3]=[]
   for ij in [[j,k],[j,k+1],[j+1,k+1],[j+1,k]]:
    var a:Array=sections[ij[0]];var theta:float=ij[1]*TAU/count;var edge:Vector2=boundary(theta)*float(a[0]);pp.append(Vector3(edge.x,a[1],edge.y))
   for ii in [[0,1,2],[0,2,3]]:
    var a:Vector3=pp[ii[0]];var b:Vector3=pp[ii[1]];var c:Vector3=pp[ii[2]]
    var nn:Vector3=(b-a).cross(c-a).normalized();if nn.y<0:nn=-nn
    push(st,a,b,c,nn)
 st.index();return st.commit()
func _ready()->void:
 surface=MeshInstance3D.new();surface.name="ActualDepressedSubstrate";surface.mesh=ring_mesh(false);surface.material_override=substrate;add_child(surface)
 water=MeshInstance3D.new();water.name="ActualTopOfWater";water.mesh=ring_mesh(true);var ma:=StandardMaterial3D.new();ma.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;ma.albedo_color=Color(.57,.65,.62,.36);ma.roughness=.095;ma.metallic_specular=.56;water.material_override=ma;water.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;add_child(water)
