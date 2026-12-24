"""Independent serialized-geometry topology, G0, registration and optional hull containment.
The reviewer reads ordinary OBJ and .tres; there is no import of the author's form functions."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json,re,collections,hashlib,math,numpy as np
D=Path(__file__).resolve().parents[1];near=next((D/'production/meshes').glob('*_Near.obj'));far=next((D/'production/meshes').glob('*_Far.obj'));zero=D/'proof/NoCoarseRelief.obj'
def rd(p):
 V=[];F=[];U=[];N=[];T=[];NR=[];G=[];g=''
 for l in p.open():
  it=l.split()
  if l.startswith('# chart'):g=it[-1]
  elif it[0]=='v':V.append(Vector(tuple(map(float,it[1:]))))
  elif it[0]=='vt':U.append(Vector(tuple(map(float,it[1:]))))
  elif it[0]=='vn':N.append(Vector(tuple(map(float,it[1:]))))
  elif it[0]=='f':
   vs,uv,nr=zip(*[[int(k)-1 for k in term.split('/')] for term in it[1:]]);F.append(tuple(vs));T.append(tuple(uv));NR.append(tuple(nr));G.append(g)
 return V,F,U,T,N,NR,G
def audit(d):
 V,F,U,T,N,NR,G=d;tree=BVHTree.FromPolygons(V,F,all_triangles=True,epsilon=0)
 e=collections.Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in F for i in range(3));orient=collections.Counter((f[i],f[(i+1)%3]) for f in F for i in range(3));p=[(a,b) for a,b in tree.overlap(tree) if a<b and not(set(F[a])&set(F[b]))];dots=[];bad=0;vol=0
 for f,u,nr in zip(F,T,NR):
  a,b,c=[V[k] for k in f];cr=(b-a).cross(c-a);n=sum((N[k] for k in nr),Vector());dots.append(cr.normalized().dot(n.normalized()));vol+=a.dot(cr)/6
  q,h,i=[U[k] for k in u];bad+=abs((q-h).cross(i-h))<1e-9
 return {'verts':len(V),'triangles':len(F),'topological_Euler_characteristic':len(V)-len(e)+len(F),'all_edges_have_one_opposite':set(e.values())=={2} and all(orient[(b,a)]==cnt for (a,b),cnt in orient.items()),'signed_cc':vol*1e6,'nonadjacent_self_intersections':len(p),'intersect_examples':p[:5],'min_face_vs_custom_normal':min(dots),'face_normal_dot_le_p25':sum(t<.25 for t in dots),'zero_uv_area_faces':bad},tree
D0=rd(near);F0=rd(far);Z0=rd(zero);rep={};N,Fa,Zero={},{},{}
for name,d,fn in [('Near',D0,near),('Far',F0,far),('control',Z0,zero)]:rep[name],tree=audit(d);rep[name]['sha256']=hashlib.sha256(fn.read_bytes()).hexdigest()
V,F,_,_,_,_,G=D0;Z,FF,*_=Z0;assert F==FF
for g,axis,sign in [('back',2,1),('right',0,1),('left',0,-1),('front',2,-1),('top',1,1)]:
 ids=sorted(set(k for f,b in zip(F,G) if b==g for k in f));delta=np.array([(V[k][axis]-Z[k][axis])*1000*sign for k in ids]);rep['actual_registered_'+g]={'vertices':len(ids),'min_max_outward_mm':[float(delta.min()),float(delta.max())],'above_0p5mm':int((delta>.5).sum()),'below_minus_0p5mm':int((delta<-.5).sum())}
nativeproof=BVHTree.FromPolygons(V,F,all_triangles=True);proxy=(D/'production/collision/COL_URB_CivicPrecastNosing_002.tres').read_text().split('PackedVector3Array(')[1].split(')')[0];points=np.array(list(map(float,proxy.split(',')))).reshape((-1,3));ps=[]
for pt in points:
 p=Vector(pt);nearest,normal,_,dist=nativeproof.find_nearest(p);inside=(p-nearest).dot(normal)<-1e-5;ps.append({'inside_surface_nearest_oriented_tri':inside,'distance_mm':dist*1000})
rep['optional_convex_proxy']=ps
rays=[]
for z in [-.037,-.035,-.0334,-.0317,-.029,-.027,-.0248,-.023,-.020]:
 q=nativeproof.ray_cast(Vector((0,.13,z)),Vector((0,-1,0)))[0];rays.append([z*1000,None if not q else q.y*1000])
rep['actual_tread_cross_section_at_mid_X_mm']=rays
out=D/'proof/independent-geometry.json';out.write_text(json.dumps(rep,indent=2)+'\n');print(json.dumps(rep))
assert all(rep[k]['topological_Euler_characteristic']==2 and rep[k]['all_edges_have_one_opposite'] and rep[k]['nonadjacent_self_intersections']==0 and rep[k]['zero_uv_area_faces']==0 and rep[k]['face_normal_dot_le_p25']==0 for k in ['Near','Far','control'])
assert all(v['inside_surface_nearest_oriented_tri'] for v in ps)
for g in ['back','left','right']:
 q=rep['actual_registered_'+g];assert q['above_0p5mm']>2 and q['below_minus_0p5mm']>1,q
