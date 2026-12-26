extends RefCounted
const Original=preload("../../production/FellRibbon.gd")
static var cache:Dictionary={}
static var authored_targets:Dictionary={}
static var hulls:Dictionary={}
static func make(k:int)->ArrayMesh:
 if cache.has(k):return cache[k]
 var src:=Original.mesh_for(k);var arr:Array=src.surface_get_arrays(0)
 var p:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
 var dst:=ArrayMesh.new();dst.blend_shape_mode=Mesh.BLEND_SHAPE_MODE_NORMALIZED
 dst.add_blend_shape("UnfurlOuterLayer");dst.add_blend_shape("LoseUpperThread")
 var morph:Array[Array]=[]
 var hull:=src.get_aabb();var original_normals:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
 for style in 2:
  var pos:=PackedVector3Array();var nn:=PackedVector3Array();var tan:=PackedFloat32Array()
  pos.resize(p.size());nn.resize(p.size())
  for i in p.size():
   var v:=1.-uv[i].y;var u:=3.*uv[i].x-k;var q:=2.*u-1.
   var active:=smoothstep(.28,.68,v);var shoulder:=sin(PI*smoothstep(.26,1.,v));var side:float=1. if k!=1 else -1.
   var ax:=Vector3(cos(k*.72+.32),0,sin(k*.72+.32));var az:=Vector3(-ax.z,0,ax.x)
   var delta:Vector3
   if style==0:
    delta=ax*side*(.026*active+.014*shoulder*q)+az*(.010*active+.014*q*shoulder)+Vector3.UP*(-.005*shoulder*(1.+.5*q))
   else:
    delta=ax*side*(-.019*active+.022*shoulder*q)+az*(.024*active-.017*shoulder*q)+Vector3.UP*(-.012*active+.005*shoulder*q)
   # Unbounded folds made the AABB spill 29 mm past the frozen local
   # station near the grate. Fold smoothly WITHIN the real source envelope,
   # especially around already-expanded end turns. Do not fake smaller bounds.
   var retained:=src.get_aabb()
   for axis in [0,2]:
    var dx:float=delta[axis]
    var avail:float=maxf(0.,retained.end[axis]-p[i][axis] if dx>=0. else p[i][axis]-retained.position[axis])
    delta[axis]=0. if avail<.000001 else signf(dx)*avail*tanh(absf(dx)/avail)
   # Preserve positive area at upper returns: the first unscaled trial squeezed
   # one nonflat facet to 13.6% of its original area.
   pos[i]=p[i]+delta*.62
  for i in range(0,ids.size(),3):
   var a:=ids[i];var b:=ids[i+1];var c:=ids[i+2];var n:=-(pos[b]-pos[a]).cross(pos[c]-pos[a]);nn[a]+=n;nn[b]+=n;nn[c]+=n
  for i in nn.size():
   var t:=smoothstep(.28,.44,1.-uv[i].y)
   nn[i]=original_normals[i] if t==0. else original_normals[i].lerp(nn[i].normalized(),t).normalized()
   hull=hull.expand(pos[i])
  var sub:=[];sub.resize(Mesh.ARRAY_MAX);sub[Mesh.ARRAY_VERTEX]=pos;sub[Mesh.ARRAY_NORMAL]=nn
  if arr[Mesh.ARRAY_TANGENT]!=null:
   # Since the native non-normal-mapped material uses no tangent-space lobe, keep
   # the standard untwisted tangent data for API format compatibility only.
   sub[Mesh.ARRAY_TANGENT]=arr[Mesh.ARRAY_TANGENT]
  morph.append(sub)
 authored_targets[k]=morph;hulls[k]=hull
 dst.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,morph)
 dst.custom_aabb=hull
 dst.resource_name="Fell inherited lower attachment, two actual folding targets %d"%k;cache[k]=dst;return dst
