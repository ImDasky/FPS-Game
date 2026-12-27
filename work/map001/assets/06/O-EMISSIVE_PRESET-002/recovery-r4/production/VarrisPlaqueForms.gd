extends RefCounted
# Actual metre-scale rounded, returned solids. Local +Z faces the player, front UV uses full 0-1 plate extent.
static func _ring(w:float,h:float,r:float,z:float,cy:float)->Array:
 var v=[]
 for j in 4:
  var pos=Vector2(w*.5-r,h*.5-r)
  for k in 9:
   var ang=(j+k/8.0)*PI*.5
   var ctr=Vector2(pos.x if j==0 or j==3 else -pos.x,pos.y if j==0 or j==1 else -pos.y)
   v.append(Vector3(ctr.x+r*cos(ang),cy+ctr.y+r*sin(ang),z))
 return v
static func _tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,w:float,h:float,cy:float):
 var norm=(b-a).cross(c-a).normalized()
 # Native Godot front winding is clockwise. Reference normal is calculated on ascending section order.
 for v:Vector3 in [a,c,b]:
  st.set_normal(norm);st.set_uv(Vector2(.5+v.x/w,.5-(v.y-cy)/h));st.add_vertex(v)
static func closed_form(w:float,h:float,r:float,zb:float,zf:float,bevel:float,cy:float)->ArrayMesh:
 var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var rings=[_ring(w-2*bevel,h-2*bevel,r-bevel,zb,cy),_ring(w,h,r,zb+bevel,cy),_ring(w,h,r,zf-bevel,cy),_ring(w-2*bevel,h-2*bevel,r-bevel,zf,cy)]
 var count=rings[0].size()
 for i in count:
  var j=(i+1)%count
  _tri(st,Vector3(0,cy,zb),rings[0][j],rings[0][i],w,h,cy)
  _tri(st,Vector3(0,cy,zf),rings[3][i],rings[3][j],w,h,cy)
  for a in 3:
   var p:Vector3=rings[a][i];var q:Vector3=rings[a][j];var p2:Vector3=rings[a+1][i];var q2:Vector3=rings[a+1][j]
   _tri(st,p,q,q2,w,h,cy);_tri(st,p,q2,p2,w,h,cy)
 st.generate_tangents();st.index();return st.commit()
