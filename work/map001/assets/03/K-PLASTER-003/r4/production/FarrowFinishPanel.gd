@tool
extends MeshInstance3D
## Demo only, not a wall collision. One 384 mm patch of decorative plaster, +Z facing.
## Import-time texture decompression once per witness build, not per frame. ArrayMesh may be saved in editor.
const GRID:int=256
const SPAN:float=.384
const BASE:float=-.006
const HI=preload("Farrow_MeshHeight.png")
const P=preload("MAT_URB_FarrowCement_003_Physical.tres")
const F=preload("MAT_URB_FarrowCement_003_Flat.tres")
var samples:PackedFloat32Array=PackedFloat32Array()
var leaves:Array[Vector3i]=[]
var corners:Dictionary={}
var front:Dictionary={}
@export_enum("Physical 0.022 mm tolerance", "Flat distant") var detail:int=0:
 set(v):
  detail=v
  if is_inside_tree():mesh=make_patch(v)
func _ready()->void:
 mesh=make_patch(detail)
func z(i:int,j:int)->float:
 return samples[(j&255)*GRID+(i&255)]
func vtx(i:int,j:int)->Vector3:
 return Vector3(float(i)/GRID*SPAN, -float(j)/GRID*SPAN,z(i,j))
func upn(i:int,j:int)->Vector3:
 var g:=SPAN/GRID*2.0
 return Vector3(-(z(i+1,j)-z(i-1,j))/g,(z(i,j+1)-z(i,j-1))/g,1.).normalized()
func subdiv(i:int,j:int,size:int)->void:
 var split:bool=false
 if size>1:
  var a:=z(i,j);var b:=z(i+size,j);var c:=z(i+size,j+size);var d:=z(i,j+size)
  for y in range(size+1):
   for x in range(size+1):
    var u:=float(x)/size;var v:=float(y)/size
    if absf(z(i+x,j+y)-lerpf(lerpf(a,b,u),lerpf(d,c,u),v))>.000022:
     split=true
     break
   if split:break
 if split:
  @warning_ignore("integer_division")
  var h:int=size/2
  subdiv(i,j,h);subdiv(i+h,j,h);subdiv(i+h,j+h,h);subdiv(i,j+h,h)
 else:
  leaves.append(Vector3i(i,j,size));corners[Vector2i(i,j)]=true;corners[Vector2i(i+size,j)]=true
  corners[Vector2i(i+size,j+size)]=true;corners[Vector2i(i,j+size)]=true
func buf()->Dictionary:return {"p":PackedVector3Array(),"n":PackedVector3Array(),"u":PackedVector2Array(),"t":PackedFloat32Array(),"i":PackedInt32Array()}
func put(b:Dictionary,p:Vector3,n:Vector3,u:Vector2,t:Vector3,hand:float)->int:
 var i:int=b.p.size();b.p.append(p);b.n.append(n);b.u.append(u)
 for d in [t.x,t.y,t.z,hand]:b.t.append(d)
 return i
func fp(i:int,j:int,b:Dictionary,flat:bool)->int:
 var key:=Vector2i(i,j)
 if front.has(key):return front[key]
 var p:=vtx(i,j);var n:=upn(i,j)
 if flat:p.z=0.;n=Vector3.BACK
 var t:=Vector3(1.,0.,-n.x/n.z).normalized()
 var idx:=put(b,p,n,Vector2(float(i)/GRID,float(j)/GRID),t,-1.);front[key]=idx;return idx
func arr(b:Dictionary)->Array:
 var a:=[];a.resize(Mesh.ARRAY_MAX);a[Mesh.ARRAY_VERTEX]=b.p;a[Mesh.ARRAY_NORMAL]=b.n;a[Mesh.ARRAY_TEX_UV]=b.u;a[Mesh.ARRAY_TANGENT]=b.t;a[Mesh.ARRAY_INDEX]=b.i;return a
func side(b:Dictionary,pa:Vector3,pb:Vector3,n:Vector3)->void:
 var aa:=Vector3(pa.x,pa.y,BASE);var bb:=Vector3(pb.x,pb.y,BASE);var t:Vector3=(bb-aa).normalized()
 var o:int=b.p.size()
 put(b,pa,n,Vector2(0,0),t,1.);put(b,pb,n,Vector2(1,0),t,1.);put(b,bb,n,Vector2(1,1),t,1.);put(b,aa,n,Vector2(0,1),t,1.)
 b.i.append_array(PackedInt32Array([o,o+2,o+1,o,o+3,o+2]))
func make_patch(mode:int)->ArrayMesh:
 if mode<0 or mode>1:return null
 var im:=HI.get_image()
 if im==null or im.get_width()!=GRID or im.get_height()!=GRID:return null
 if im.is_compressed():im.decompress()
 im.clear_mipmaps();im.convert(Image.FORMAT_L8);var bs:=im.get_data();samples.resize(GRID*GRID)
 for i in range(bs.size()):samples[i]=(-.44+float(bs[i])*(1.06/255.))*.001
 var flat:bool=mode==1
 leaves.clear();corners.clear();front.clear()
 if flat:
  leaves.append(Vector3i(0,0,GRID))
  for v in [Vector2i(0,0),Vector2i(GRID,0),Vector2i(GRID,GRID),Vector2i(0,GRID)]:corners[v]=true
 else:
  for y in range(0,GRID,16):
   for x in range(0,GRID,16):subdiv(x,y,16)
 # Every boundary vertex is shared with its neighbor. Also copy the sets to opposite borders for tiled adjacency.
 var boundary=corners.keys()
 for c in boundary:
  if c.x==0 or c.x==GRID:corners[Vector2i(GRID-c.x,c.y)]=true
  if c.y==0 or c.y==GRID:corners[Vector2i(c.x,GRID-c.y)]=true
 var bf:=buf();var bb:=buf()
 for s in leaves:
  var x:=s.x;var y:=s.y;var w:=s.z;var ring:Array[int]=[]
  for i in range(w):
   if corners.has(Vector2i(x+i,y)):ring.append(fp(x+i,y,bf,flat))
  for i in range(w):
   if corners.has(Vector2i(x+w,y+i)):ring.append(fp(x+w,y+i,bf,flat))
  for i in range(w):
   if corners.has(Vector2i(x+w-i,y+w)):ring.append(fp(x+w-i,y+w,bf,flat))
  for i in range(w):
   if corners.has(Vector2i(x,y+w-i)):ring.append(fp(x,y+w-i,bf,flat))
  if w==1 or flat:
   bf.i.append_array(PackedInt32Array([ring[0],ring[1],ring[2],ring[0],ring[2],ring[3]]))
  else:
   @warning_ignore("integer_division")
   var c:=fp(x+w/2,y+w/2,bf,false)
   for k in range(ring.size()):bf.i.append_array(PackedInt32Array([c,ring[k],ring[(k+1)%ring.size()]]))
 # Closed cut edges with actual varying top silhouette; no physics or contact role.
 var perimeter:Array[Vector2i]=[]
 for i in range(GRID):
  if corners.has(Vector2i(i,0)):perimeter.append(Vector2i(i,0))
 for i in range(GRID):
  if corners.has(Vector2i(GRID,i)):perimeter.append(Vector2i(GRID,i))
 for i in range(GRID):
  if corners.has(Vector2i(GRID-i,GRID)):perimeter.append(Vector2i(GRID-i,GRID))
 for i in range(GRID):
  if corners.has(Vector2i(0,GRID-i)):perimeter.append(Vector2i(0,GRID-i))
 var center:=put(bb,Vector3(SPAN*.5,-SPAN*.5,BASE),Vector3.FORWARD,Vector2(.5,.5),Vector3.RIGHT,1.)
 var trace:Array[int]=[]
 for s in perimeter:
  trace.append(put(bb,Vector3(float(s.x)/GRID*SPAN,-float(s.y)/GRID*SPAN,BASE),Vector3.FORWARD,Vector2(float(s.x)/GRID,float(s.y)/GRID),Vector3.RIGHT,1.))
 for k in range(trace.size()):
  var nx:=(k+1)%trace.size();var a:=perimeter[k];var c:=perimeter[nx]
  bb.i.append_array(PackedInt32Array([center,trace[nx],trace[k]]))
  var p0:=vtx(a.x,a.y);var p1:=vtx(c.x,c.y)
  if flat:p0.z=0.;p1.z=0.
  var d:Vector3=p1-p0;var edge_normal:=Vector3(-d.y,d.x,0.).normalized();side(bb,p0,p1,edge_normal)
 var m:=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr(bf));m.surface_set_material(0,F if flat else P)
 var cut:=StandardMaterial3D.new();cut.resource_name="Farrow R3 grey mineral cut substrate";cut.albedo_color=Color("#897e6c");cut.roughness=.87;cut.metallic=0.
 m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr(bb));m.surface_set_material(1,cut);return m
