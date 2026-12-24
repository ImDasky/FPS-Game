@tool
extends PrimitiveMesh
## Three independent visible black rubber buffers on the interior-frame stop, not functional door hardware.
@export var distant:bool=false:
 set(v):distant=v;request_update()
func v(st:SurfaceTool,p:Vector3,n:Vector3,u:Vector2)->void:st.set_normal(n);st.set_uv(u);st.add_vertex(p)
func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,na:Vector3,nb:Vector3,nc:Vector3,ua:Vector2,ub:Vector2,uc:Vector2)->void:
 if (c-a).cross(b-a).length_squared()<1.e-24:return
 v(st,a,na,ua)
 if (c-a).cross(b-a).dot(na+nb+nc)>0:v(st,b,nb,ub);v(st,c,nc,uc)
 else:v(st,c,nc,uc);v(st,b,nb,ub)
func _create_mesh_array()->Array:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var rr=PackedVector2Array([Vector2(.0046,.000),Vector2(.0046,-.0008),Vector2(.0043,-.00135),Vector2(.0035,-.0017),Vector2(.002,-.00195),Vector2(0,-.002)])
 var sides:int=8 if distant else 20
 if distant:rr=PackedVector2Array([Vector2(.0046,0),Vector2(.0044,-.0010),Vector2(.0031,-.0018),Vector2(0,-.002)])
 for h in [.315,1.10,1.895]:
  var mid:=Vector3(1.248-.0155,float(h),.05335)
  for k in range(rr.size()-1):
   for j in range(sides):
    var ps:Array[Vector3]=[];var ns:Array[Vector3]=[];var ts:Array[Vector2]=[]
    for n in range(4):
     var ix=k if n<2 else k+1;var az:float=TAU*(j if n==0 or n==3 else j+1)/sides;var dd:Vector2=rr[mini(ix+1,rr.size()-1)]-rr[maxi(ix-1,0)];var rn:=Vector2(-dd.y,dd.x).normalized()
     if ix==rr.size()-1:rn=Vector2(0,-1)
     ps.append(mid+Vector3(cos(az)*rr[ix].x,sin(az)*rr[ix].x,rr[ix].y));ns.append(Vector3(cos(az)*rn.x,sin(az)*rn.x,rn.y));ts.append(Vector2(az/TAU,float(ix)/(rr.size()-1)))
    tri(st,ps[0],ps[1],ps[2],ns[0],ns[1],ns[2],ts[0],ts[1],ts[2]);tri(st,ps[0],ps[2],ps[3],ns[0],ns[2],ns[3],ts[0],ts[2],ts[3])
  for j in range(sides):
   var u0:float=TAU*j/sides;var u1:float=TAU*(j+1)/sides
   var aa:=Vector3(cos(u0)*.0046,sin(u0)*.0046,0);var bb:=Vector3(cos(u1)*.0046,sin(u1)*.0046,0);var nn:=Vector3.BACK
   tri(st,mid,mid+aa,mid+bb,nn,nn,nn,Vector2(.5,.5),Vector2(.5,.5)+Vector2(aa.x,aa.y)/.0092,Vector2(.5,.5)+Vector2(bb.x,bb.y)/.0092)
 # Hidden flat bases seat into the stop; no per-button collider.
 st.generate_tangents();st.index();return st.commit_to_arrays()
