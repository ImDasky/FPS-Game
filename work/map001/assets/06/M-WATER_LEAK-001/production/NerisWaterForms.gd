extends RefCounted
## Original decorative game-scale liquid. Coordinates are metres, long axis Y.
static var cache:Dictionary={}
static func _tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,na:Vector3,nb:Vector3,nc:Vector3,ua:Vector2,ub:Vector2,uc:Vector2,alpha:Vector3)->void:
 var cp:Vector3=(b-a).cross(c-a)
 if cp.length_squared()<1.e-25:return
 var order:=[0,2,1] if cp.dot(na+nb+nc)>0 else [0,1,2]
 var vs:=[a,b,c];var ns:=[na,nb,nc];var us:=[ua,ub,uc]
 for k:int in order:st.set_color(Color(1,1,1,alpha[k]));st.set_normal(ns[k].normalized());st.set_uv(us[k]);st.add_vertex(vs[k])
static func drop(shape:int)->ArrayMesh:
 if cache.has(shape):return cache[shape]
 var path:Array[Vector2]=[]
 if shape==0:
  # Pendant: a cusp actually pinned beneath the edge, globular low lobe.
  path=[Vector2(0,-.00810),Vector2(.00130,-.00782),Vector2(.00244,-.00706),Vector2(.00306,-.00599),Vector2(.00324,-.00475),Vector2(.00299,-.00352),Vector2(.00238,-.00240),Vector2(.00160,-.00144),Vector2(.00114,-.00075),Vector2(.00104,-.00024),Vector2(.00078,.00012),Vector2(0,.00018)]
 else:
  # Detached drop starting at centre Y −5.70mm, lowest vertex −3.90mm.
  path=[Vector2(0,-.00390),Vector2(.00112,-.00364),Vector2(.00227,-.00294),Vector2(.00282,-.00198),Vector2(.00308,-.00065),Vector2(.00299,.00059),Vector2(.00253,.00188),Vector2(.00183,.00286),Vector2(.00091,.00348),Vector2(0,.00368)]
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);var count:=24
 for i in range(path.size()-1):
  for j in count:
   var P:=[];var N:=[];var U:=[]
   for ij in [[i,j],[i,j+1],[i+1,j+1],[i+1,j]]:
    var row:int=ij[0];var seg:int=ij[1];var t:=seg*TAU/count;var v:Vector2=path[row]
    # The slight lateral pull is confined to the attached growing lobe.
    var offset:float=.00022*sin(PI*row/(path.size()-1.)) if shape==0 else 0.
    P.append(Vector3(v.x*cos(t)+offset,v.y,v.x*sin(t)))
    var slope:Vector2=(path[mini(path.size()-1,row+1)]-path[maxi(0,row-1)]).normalized()
    var n:=Vector3(slope.y*cos(t),-slope.x,slope.y*sin(t)).normalized()
    if row==0:n=Vector3.DOWN
    elif row==path.size()-1:n=Vector3.UP
    N.append(n);U.append(Vector2(float(seg)/count,float(row)/(path.size()-1)))
   for tri in [[0,1,2],[0,2,3]]:_tri(st,P[tri[0]],P[tri[1]],P[tri[2]],N[tri[0]],N[tri[1]],N[tri[2]],U[tri[0]],U[tri[1]],U[tri[2]],Vector3.ONE)
 st.index();var m:=st.commit();m.resource_name="Neris attached tear" if shape==0 else "Neris free bead";cache[shape]=m;return m
static func crest(u:float)->float:
 # A dominant outgoing crest, a visibly lower inner wake and broad quiet edges.
 return .00013+.00136*exp(-pow((u-.74)/.12,2))+.00039*exp(-pow((u-.25)/.19,2))
static func ripple()->ArrayMesh:
 if cache.has(2):return cache[2]
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);var radii:=[.48,.55,.61,.67,.72,.76,.80,.84,.88,.91,.94,.97,1.,1.035,1.07];var count:=56
 for row in range(radii.size()-1):
  for seg in count:
   var P:=[];var N:=[];var U:=[];var A:=[]
   for ij in [[row,seg],[row,seg+1],[row+1,seg+1],[row+1,seg]]:
    var k:int=ij[0];var s:int=ij[1];var t:=s*TAU/count;var rr:float=radii[k];var f:float=(rr-radii.front())/(radii.back()-radii.front())
    var radius:=.040*rr*(1.+.019*cos(3*t+.42)+.007*sin(5*t-.86))
    var y:=crest(f)*(1.+.08*cos(2*t-.67))
    var dhdr:float=(crest(f+.001)-crest(f-.001))/.002/(.040*(radii.back()-radii.front()))
    P.append(Vector3(radius*cos(t),y,radius*sin(t)));N.append(Vector3(-dhdr*cos(t),1.,-dhdr*sin(t)).normalized());U.append(Vector2(float(s)/count,f));A.append(smoothstep(0.,.22,f)*(1.-smoothstep(.80,1.,f)))
   for tri in [[0,1,2],[0,2,3]]:_tri(st,P[tri[0]],P[tri[1]],P[tri[2]],N[tri[0]],N[tri[1]],N[tri[2]],U[tri[0]],U[tri[1]],U[tri[2]],Vector3(A[tri[0]],A[tri[1]],A[tri[2]]))
 st.index();var m:=st.commit();m.resource_name="Neris genuinely raised twin annular crests, open centre";cache[2]=m;return m
