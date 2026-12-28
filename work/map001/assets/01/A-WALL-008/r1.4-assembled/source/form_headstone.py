"""Wicklow Court: three separately cut, wedge-jointed, projected entrance head stones. Rolled drip lip,
multiple real soffit returns, a slightly projecting central key and mineral surface relief. All decorative
game geometry. Uses the project-owned curve fillet/ear clipping routines, never a copied doorway model."""
from pathlib import Path
import sys,hashlib,math,json
import numpy as np
from PIL import Image
lib,prior,stock,root=map(Path,sys.argv[1:]);assert hashlib.sha256(stock.read_bytes()).hexdigest()=='18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200';assert hashlib.sha256(prior.read_bytes()).hexdigest()=='7dee349293c5d0070c08c79e773479b0751aade7c27f6c2a986e9c316929b6e5';assert hashlib.sha256((lib/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(lib));import part_io as io
io.OUT=root/'native';s=prior.read_text();ctx={'math':math};exec(s[s.index('def q(z)'):s.index('def sill(')],ctx);fillet,ears,Q,T=(ctx[n] for n in ['fillet','ears','quad','tri'])
a=np.asarray(Image.open(stock));assert a.dtype==np.uint16 and a.shape==(2048,2048)
def stockh(u,v):
 x=(u%1.)*2048-.5;y=(v%1.)*2048-.5;i=math.floor(x);j=math.floor(y);fx=x-i;fy=y-j
 return (((1-fx)*float(a[j%2048,i%2048])+fx*float(a[j%2048,(i+1)%2048]))*(1-fy)+((1-fx)*float(a[(j+1)%2048,i%2048])+fx*float(a[(j+1)%2048,(i+1)%2048]))*fy)/65535
def bounds(j,t):
 h1=1.552-.063*t;h2=2.457+.063*t;return [( .797,h1-.002),(h1+.002,h2-.002),(h2+.002,3.199)][j]
def emit(far):
 mesh=io.Mesh();records=[]
 # (Godot street depth, absolute floor elevation, physical 2D arris setback)
 for j in range(3):
  mid=j==1;push=.014 if mid else 0.;key=.014 if mid else 0.
  spec=[(.018,2.239,.0008),(.238,2.239-key,.0018),(.248,2.245-key,.0015),(.254,2.247-key,.0011),(.261,2.247-key,.0011),
   (.269,2.252-key,.0018),(.271,2.259-key,.00065),(.276,2.259-key,.0006),(.278,2.251-key,.0006),(.290+push,2.251-key,.0015),
   (.295+push,2.255-key,.0024),(.295+push,2.271-key,.0018),(.289+push,2.275-key,.0011),(.286+push,2.279-key,.0014),
   (.286+push,2.409+key,.0014),(.290+push,2.414+key,.0008),(.302+push,2.414+key,.0012),(.307+push,2.419+key,.0026),(.306+push,2.430+key,.002),
   (.288,2.442+key,.0014),(.215,2.453+key,.0012),(.018,2.452,.0011)]
  # Front long tooled face gets real samples at meaningful distances; do not globally micro-tessellate hidden backs.
  orig=fillet(spec,1 if far else 3);P=[]
  for k,b in enumerate(orig):
   c=orig[(k+1)%len(orig)];P.append(b)
   if abs(c[1]-b[1])>.075 and b[0]>.25 and c[0]>.25:
    sd=2 if far else 9
    P.extend([(b[0]+(c[0]-b[0])*i/sd,b[1]+(c[1]-b[1])*i/sd) for i in range(1,sd)])
  cum=[0.]
  for k,b in enumerate(P):cum.append(cum[-1]+math.dist(b,P[(k+1)%len(P)]))
  sg=1 if sum(p[0]*P[(k+1)%len(P)][1]-p[1]*P[(k+1)%len(P)][0] for k,p in enumerate(P))>0 else -1
  res=6 if far else 34;ss=[0,.0024,.0048]+[i/res for i in range(1,res)]+[.9952,.9976,1.]
  def pt(u,k):
   z,y=P[k];t=max(0,min(1,(y-2.239)/.215));l,r=bounds(j,t);x=l+(r-l)*u
   # 2.6mm rounded cross-section reveal on exposed hard ends. Soft bevel of the true material,
   # not a bevel modifier left unapplied or an extra box. Head fitting geometry may bed into arch.
   foot=max(0.,1-min(u,1-u)/.0048);depth=z-(z-.16)*.024*foot;height=y-(y-2.342)*.024*foot
   if .277+push<z<.294+push and 2.274-key<y<2.414+key:
    mask=min(1.,max(0.,min(y-2.274+key,2.414+key-y)/.011))*(1-min(1.,foot));u0=.122+x/2.+.11*j;v0=.694-y/2.+.038*j
    depth+=(stockh(u0,v0)-.638)*.0021*mask
   return (x,height,depth)
  for i in range(len(ss)-1):
   for k,b in enumerate(P):
    l=(k+1)%len(P);c=P[l];pts=[pt(ss[i],k),pt(ss[i+1],k),pt(ss[i+1],l),pt(ss[i],l)]
    hy=-sg*(c[0]-b[0]);hz=sg*(c[1]-b[1]);A=[]
    for pp,kk,dev in zip(pts,[k,k,l,l],[cum[k],cum[k],cum[k+1],cum[k+1]]):
     if abs(hz)>.90*math.hypot(hy,hz):A.append((.122+pp[0]/2+.11*j,1.-(.694-pp[1]/2+.038*j)))
     else:A.append((.122+pp[0]/2.+.11*j,.382+dev/2.))
    Q(mesh,pts,A,(0,hy,hz))
  # Filleted profile can have collinear intermediate samples; triangulate cap as simple polygon
  # with its true perimeter using the same Ear cut and check manifold externally.
  for u,side in [(0.,-1),(1.,1)]:
   for tri in ears(P):
    pts=[pt(u,k) for k in tri];T(mesh,pts,[(pp[2]/2+.25,pp[1]/2.+.08*j) for pp in pts],(side,0,0))
  records.append({'piece':['west','central pegged key','east'][j],'lower_x_at_2_239':bounds(j,0.),'upper_x_at_2_454':bounds(j,1.),'physical_joints_m':.004,'front_key_projection_m':push,'profile_stations':len(P),'span_stations':len(ss)})
 f='SM_URB_WicklowRakedHeadstoneCourse'+('_LOD1' if far else '')+'_008.obj';r=mesh.save(f);q=root/'native'/f;q.write_text(q.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Wicklow Court 3-piece wedged stone architrave course, physical stone drips and cut support geometry.'))
 return r|{'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size,'original_wedge_blocks':records}
d={k:emit(f) for k,f in [('Near',False),('Far',True)]};(root/'checks/original-raked-headstones.json').write_text(json.dumps(d,indent=2)+'\n');print([(k,v['triangles']) for k,v in d.items()])
