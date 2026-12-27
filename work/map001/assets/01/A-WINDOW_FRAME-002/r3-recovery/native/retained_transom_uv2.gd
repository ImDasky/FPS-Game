@tool
extends PrimitiveMesh
## Original Souter three-chart transfer: keep every incoming source triangle, UV0, tangent and normal.
## Geometry is the actual editable OBJ in this revision, not a substitute. Developed chart measures genuine
## distance along the rolled cross-section; separate planar end charts preserve the 11mm coped shapes.
@export var input_mesh: Mesh:
 set(value):input_mesh=value;request_update()
@export var profile_m: PackedVector2Array:
 set(value):profile_m=value;request_update()
func _create_mesh_array()->Array:
 var out:Array=[];out.resize(Mesh.ARRAY_MAX)
 if input_mesh==null or profile_m.size()<3:return out
 var a:Array=input_mesh.surface_get_arrays(0)
 if a.is_empty():return out
 var V:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var N:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var U:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var Tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var OV:=PackedVector3Array();var ON:=PackedVector3Array();var OT:=PackedFloat32Array();var OU:=PackedVector2Array();var O2:=PackedVector2Array();var OI:=PackedInt32Array()
 var arc:=PackedFloat32Array();arc.append(0.0);var K=profile_m.size()
 for j in range(K):arc.append(arc[j]+profile_m[j].distance_to(profile_m[(j+1)%K]))
 var reused:Dictionary={}
 for i in range(0,idx.size(),3):
  var va=V[idx[i]];var vb=V[idx[i+1]];var vc=V[idx[i+2]];var norm=(vb-va).cross(vc-va).normalized();var middle=(va+vb+vc)/3.0
  var chart=0 if abs(norm.x)<.04 else (1 if middle.x<.8 else 2)
  var seg=0;var dmin=1e19;var pyz=Vector2(middle.y,middle.z)
  if chart==0:
   for k in range(K):
    var start=profile_m[k];var en=profile_m[(k+1)%K];var edge=en-start;var st=clamp((pyz-start).dot(edge)/edge.length_squared(),0.0,1.0)
    var dst=pyz.distance_squared_to(start+st*edge)
    if dst<dmin:dmin=dst;seg=k
  for t in range(3):
   var old=idx[i+t];var pos=V[old];var chart_uv:Vector2
   if chart==0:
    var pa=profile_m[seg];var pb=profile_m[(seg+1)%K];var span=(pb-pa).length();var yzp=Vector2(pos.y,pos.z)
    var at=arc[seg]+clampf((yzp-pa).dot(pb-pa)/span,0.0,span)
    # Vertices on adjacent swept faces must use the same exact accumulated distance at the shared bend;
    # independent projection adds ~1e-6 pixels of signed sliver overlap despite the continuous physical surface.
    if yzp.distance_squared_to(pa)<1e-12:at=arc[seg]
    elif yzp.distance_squared_to(pb)<1e-12:at=arc[seg+1]
    chart_uv=Vector2((4.+(pos.x-.160)*360.)/512.,(4.+at*360.)/128.)
   else:chart_uv=Vector2((476.+(pos.y-.389)*360.)/512.,((8. if chart==1 else 52.)+(pos.z-.072)*360.)/128.)
   # Keep the two genuine chart boundaries separate. Invariant UV0/tangent/normal values are copied exactly.
   var key=str(old)+":"+str(chart)+":"+str(roundi(chart_uv.x*1000000.))+":"+str(roundi(chart_uv.y*1000000.))
   var dest:int
   if reused.has(key):dest=int(reused[key])
   else:
    dest=OV.size();reused[key]=dest;OV.append(pos);ON.append(N[old]);OU.append(U[old]);O2.append(chart_uv)
    for s in range(4):OT.append(Tang[4*old+s])
   OI.append(dest)
 out[Mesh.ARRAY_VERTEX]=OV;out[Mesh.ARRAY_NORMAL]=ON;out[Mesh.ARRAY_TANGENT]=OT;out[Mesh.ARRAY_TEX_UV]=OU;out[Mesh.ARRAY_TEX_UV2]=O2;out[Mesh.ARRAY_INDEX]=OI;return out
