extends Node3D
## Original distant-only bare mineral terrain scenery. Not a playable layout.
enum Landform { LONGSHORE_ESCARPMENT, CRESSBROOK_SADDLE }
@export var landform:Landform=Landform.LONGSHORE_ESCARPMENT
const SIZE=32.0
const STONE=preload("res://MAT_URB_Stone_Plinth_001.tres")
var tier_records:Dictionary={}
var _v:PackedVector3Array
var _n:PackedVector3Array
var _uv:PackedVector2Array
var _t:PackedFloat32Array
var _idx:PackedInt32Array
var _mat:StandardMaterial3D
func _g(x:float,c:float,w:float)->float:return exp(-pow((x-c)/w,2.0))
func height(u0:float,v0:float)->float:
 var u=clampf(u0,0.0,1.0);var v=clampf(v0,0.0,1.0)
 # Actual flat 2m shared edge apron keeps even the coarsest first interior row tangent.
 if u==0.0 or u==1.0 or v==0.0 or v==1.0:return 0.0
 if landform==Landform.LONGSHORE_ESCARPMENT:
  # Authored asymmetric eroded scarp, upper bench, lower declining shoulder.
  var edge=smoothstep(0.0625,0.20,u)*smoothstep(0.0625,0.20,1-u)*smoothstep(0.0625,0.20,v)*smoothstep(0.0625,0.20,1-v)
  var ramp=0.95*smoothstep(0.10,0.24,v)+5.35*smoothstep(0.235,0.36,v)-smoothstep(0.60,0.72,v)-3.8*smoothstep(0.72,0.92,v)
  var shoulder=0.77+0.26*_g(u,0.43,0.32)+0.12*_g(u,0.69,0.21)-0.16*_g(u,0.84,0.15)
  var gullies=1.0-(0.26*_g(u,0.27+0.08*(v-0.4),0.048)+0.23*_g(u,0.76-0.1*(v-0.4),0.055))*_g(v,0.39,0.23)
  return maxf(0.0,ramp*shoulder*gullies*edge)
 # Distinct authored twin ridge with lower eroded saddle and staggered flanks.
 var edge=smoothstep(0.0625,0.20,u)*smoothstep(0.0625,0.20,1-u)*smoothstep(0.0625,0.20,v)*smoothstep(0.0625,0.20,1-v)
 var west=5.2*_g(u,0.29,0.21)*_g(v,0.52,0.295)
 var east=4.65*_g(u,0.72,0.19)*_g(v,0.60,0.28)
 var body=0.82*_g(v,0.48,0.34)
 var channel=0.85*_g(u,0.51+0.10*(v-0.52),0.075)*_g(v,0.53,0.30)
 return maxf(0.0,(west+east+body-channel)*edge)
func _add(p:Vector3,n:Vector3,uv:Vector2,tan:Vector3)->int:
 var i=_v.size();_v.append(p);_n.append(n.normalized());_uv.append(uv)
 _t.append(tan.x);_t.append(tan.y);_t.append(tan.z);_t.append(-1.0)
 return i
func _tri(a:int,b:int,c:int,dir:Vector3)->void:
 var n=(_v[b]-_v[a]).cross(_v[c]-_v[a])
 assert(n.length_squared()>1e-12)
 _idx.append(a)
 if n.dot(dir)>0.0:_idx.append(c);_idx.append(b)
 else:_idx.append(b);_idx.append(c)
func _tier(label:String,cells:int,begin:float,end:float)->MeshInstance3D:
 _v=PackedVector3Array();_n=PackedVector3Array();_uv=PackedVector2Array();_t=PackedFloat32Array();_idx=PackedInt32Array()
 for j in range(cells+1):
  for i in range(cells+1):
   var u=float(i)/float(cells);var v=float(j)/float(cells)
   var y=height(u,v)
   var e=0.00025
   var dx=(height(u+e,v)-height(u-e,v))/(2.0*e*SIZE)
   var dz=(height(u,v+e)-height(u,v-e))/(2.0*e*SIZE)
   if i==0 or i==cells or j==0 or j==cells:dx=0.0;dz=0.0
   _add(Vector3(u*SIZE,y,v*SIZE),Vector3(-dx,1.0,-dz),Vector2(u*SIZE,v*SIZE),Vector3(1,dx,0).normalized())
 for j in range(cells):
  for i in range(cells):
   var a=j*(cells+1)+i;var b=a+1;var d=a+cells+1;var c=d+1
   _tri(a,b,c,Vector3.UP);_tri(a,c,d,Vector3.UP)
 var top_triangles=_idx.size()/3
 # Sculpted native terrain has a closed, inset underground skirt/bottom, no open visible edge.
 # Separate buried side surfaces avoid adjoining z-fight; only actual ground top seam is shared.
 var ring:Array[Vector3]=[]
 for i in range(cells):ring.append(Vector3(float(i)/cells*SIZE,0,0))
 for i in range(cells):ring.append(Vector3(SIZE,0,float(i)/cells*SIZE))
 for i in range(cells):ring.append(Vector3(SIZE-float(i)/cells*SIZE,0,SIZE))
 for i in range(cells):ring.append(Vector3(0,0,SIZE-float(i)/cells*SIZE))
 var nring=ring.size();var ta=[];var ba=[]
 for i in range(nring):
  var p:Vector3=ring[i];var u=Vector3(p.x-SIZE*0.5,0,p.z-SIZE*0.5).normalized()
  var dir=Vector3(0,0,-1) if i<cells else (Vector3(1,0,0) if i<cells*2 else (Vector3(0,0,1) if i<cells*3 else Vector3(-1,0,0)))
  var tangent=Vector3.UP.cross(dir).normalized()
  ta.append(_add(p,dir,Vector2(float(i)/cells*SIZE,0.0),tangent))
  ba.append(_add(p-u*0.02-Vector3.UP*0.75,dir,Vector2(float(i)/cells*SIZE,-0.75),tangent))
 for i in range(nring):
  var j=(i+1)%nring;var dir=Vector3((ring[i].x+ring[j].x)*0.5-SIZE*0.5,0,(ring[i].z+ring[j].z)*0.5-SIZE*0.5).normalized()
  _tri(ta[i],ta[j],ba[j],dir);_tri(ta[i],ba[j],ba[i],dir)
 var bottom=[]
 for i in range(nring):
  var p:Vector3=_v[ba[i]]
  bottom.append(_add(p,Vector3.DOWN,Vector2(p.x,p.z),Vector3.RIGHT))
 var center=_add(Vector3(SIZE*0.5,-0.75,SIZE*0.5),Vector3.DOWN,Vector2(SIZE*0.5,SIZE*0.5),Vector3.RIGHT)
 for i in range(nring):_tri(center,bottom[i],bottom[(i+1)%nring],Vector3.DOWN)
 var arrays=[];arrays.resize(Mesh.ARRAY_MAX)
 arrays[Mesh.ARRAY_VERTEX]=_v;arrays[Mesh.ARRAY_NORMAL]=_n;arrays[Mesh.ARRAY_TEX_UV]=_uv;arrays[Mesh.ARRAY_TANGENT]=_t;arrays[Mesh.ARRAY_INDEX]=_idx
 var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays);mesh.surface_set_material(0,_mat)
 var m=MeshInstance3D.new();m.name=label;m.mesh=mesh
 m.visibility_range_begin=begin;m.visibility_range_end=end
 m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 tier_records[label]={"cells":cells,"top_triangles":top_triangles,"full_triangles":_idx.size()/3,"top_vertices":(cells+1)*(cells+1),"native_vertices":_v.size()}
 add_child(m);return m
func _ready()->void:
 # Existing exact natural photo material; world triplanar intended continuity, native graphical parity not certified.
 _mat=STONE.duplicate();_mat.uv1_triplanar=true;_mat.uv1_world_triplanar=true
 var a=_tier("Near",64,45.0,100.0);var b=_tier("Far",32,100.0,180.0);var c=_tier("Distant",16,180.0,500.0)
 var bounds=a.mesh.get_aabb().merge(b.mesh.get_aabb()).merge(c.mesh.get_aabb())
 a.custom_aabb=bounds;b.custom_aabb=bounds;c.custom_aabb=bounds
 for x in [Vector3(SIZE,0,0),Vector3(0,0,SIZE)]:
  var m=Marker3D.new();m.name="NextTileX" if x.x>0 else "NextTileZ";m.position=x;add_child(m)
 # Distant-only scenery. No collision, gameplay routes, destructible or operating functionality.
