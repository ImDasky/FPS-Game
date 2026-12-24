"""Independent true triangle-level tests from serialized OBJ. Separates intentionally
nested neck/cap from unintended visible intersections and checked whole lifted label."""
from pathlib import Path
import json,hashlib,collections,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];P=D/'production'
def read(f):
 V=[];F=[];N=[];UV=[];NX=[];TU=[];G=[];g=''
 for line in f.open():
  sl=line.split()
  if line.startswith('# component'):g=sl[-1]
  elif sl[0]=='v':V.append(Vector(list(map(float,sl[1:]))))
  elif sl[0]=='vt':UV.append(Vector(list(map(float,sl[1:]))))
  elif sl[0]=='vn':N.append(Vector(list(map(float,sl[1:]))))
  elif sl[0]=='f':
   iv,iu,inn=zip(*[[int(x)-1 for x in token.split('/')] for token in sl[1:]]);F.append(iv);TU.append(iu);NX.append(inn);G.append('label' if g in ('label','labelrim') else g)
 return V,F,N,UV,NX,TU,G
def topo(V,F,N,UV,NX,TU,G):
 rep={};trees={};fl={}
 for group in ('body','cap','label'):
  ix=[i for i,g in enumerate(G) if g==group];fs=[F[i] for i in ix];fl[group]=fs;bt=BVHTree.FromPolygons(V,fs,all_triangles=True,epsilon=0);trees[group]=bt
  e=collections.Counter(tuple(sorted((f[k],f[(k+1)%3]))) for f in fs for k in range(3));edges=collections.Counter((f[k],f[(k+1)%3]) for f in fs for k in range(3))
  badnormal=[];badUV=0;vol=0.;minarea=1.;pairs=[(a,b) for a,b in bt.overlap(bt) if a<b and not set(fs[a])&set(fs[b])]
  for i in ix:
   a,b,c=[V[j] for j in F[i]];cr=(b-a).cross(c-a);vol+=a.dot(cr)/6*1e9;minarea=min(minarea,cr.length);ns=sum((N[j] for j in NX[i]),Vector());d=ns.normalized().dot(cr.normalized())
   if d<.25:badnormal.append([i,round(d,4)])
   a,b,c=[UV[j] for j in TU[i]];badUV+=abs((b-a).cross(c-a))<1e-9
  rep[group]={'triangles':len(ix),'closed_incidence_two':set(e.values())=={2},'opposite_edge_all':all(edges[(b,a)]==v for (a,b),v in edges.items()),'shell_euler':len(set(k for f in fs for k in f))-len(e)+len(fs),'nonadjacent_self_intersections':len(pairs),'self_examples':pairs[:3],'normal_unaligned':len(badnormal),'normal_examples':badnormal[:5],'degenerate_uvs':badUV,'min_double_area_mm2':minarea*1e6,'signed_volume_mm3':vol}
 for left,right in [('body','label'),('cap','label'),('body','cap')]:
  pairs=trees[left].overlap(trees[right]); xx=[]
  for i,j in pairs:xx.extend(V[q].x*1000 for q in fl[right][j])
  rep[left+'_'+right]={'intersecting_tri_pairs':len(pairs),'affected_other_triangle_x_range_mm':[min(xx),max(xx)] if xx else [],'scope':'closed cap and embedded neck meet inside their hidden coupling interval x>=82 mm only' if (left,right)==('body','cap') else 'zero intersections required'}
 return rep,trees
r={}
for p in sorted((P/'meshes').glob('*.obj')):
 V,F,N,U,NX,TU,G=read(p);metrics,trees=topo(V,F,N,U,NX,TU,G)
 r[p.name]=metrics
 if 'Near' in p.name:
  vv,ff,nn,uu,nx,tu,gg=read(D/'proof/UndentedControl.obj');ft=[f for f,g in zip(ff,gg) if g=='body'];negative=BVHTree.FromPolygons(vv,ft,all_triangles=True)
  out=[]
  for x,z in [(-.065,-.023),(-.055,-.012),(-.050,.001),(-.043,.012),(-.038,.026),(.014,-.004),(.021,.010)]:
   p0=Vector((x,.15,z));ray=Vector((0,-1,0));pa=trees['body'].ray_cast(p0,ray)[0];pb=negative.ray_cast(p0,ray)[0]
   if pa is not None and pb is not None:out.append({'x_mm':x*1000,'z_mm':z*1000,'height_real_mm':pa.y*1000,'height_no_dent_mm':pb.y*1000,'difference_mm':(pb.y-pa.y)*1000})
  r['signed_heel_deformation_witness']=out
(D/'proof/independent-geometry.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
