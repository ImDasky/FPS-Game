"""Bracken glazed storefront facing-brick heel. Original small decorative debris in metric Godot +Y-up."""
from pathlib import Path
from math import sqrt,sin,cos,pi,exp
from functools import lru_cache
from collections import Counter
import numpy as np,json
from scipy.spatial import Delaunay,cKDTree
P=Path(__file__).resolve().parents[1];D=P/'production/meshes';D.mkdir(parents=True,exist_ok=True)
H=.050;Z0=-.021;ZF=.022;R=.0054;XL=-.0735
def unit(q):return q/max(1e-14,np.linalg.norm(q))
def ga(x,m,w):return exp(-((x-m)/w)**2)
def ramp(x):return min(1.,max(0.,x))
def y_z(s,r):
 # Two shallow rolled bedding keys on the untreated back, with true lobed returns.
 keys=.0029*(ga(s,.292,.060)+1.20*ga(s,.736,.053));zb=Z0+keys
 z=zb+(ZF-zb)*r
 d=max(0.,z-(ZF-R)); top=H-(R-sqrt(max(0,R**2-d**2))) if d>0 else H
 return s*top,z
# Explicit hand-sited fracture voids in the fired body, with measured shape, bearing and depth.
# s,r coordinates, s radius, r radius, bearing(rad), depth(m), outline phase
PORES=[(.22,.32,.036,.048,.28,.00164,.6),(.62,.60,.024,.041,-.57,.00138,1.4),
 (.75,.18,.039,.029,.9,.0019,2.35),(.47,.80,.026,.034,.2,.00105,.9),
 (.84,.71,.013,.026,0.,.00066,.31),(.32,.57,.017,.024,1.,.00089,.44)]
def pore_point(v,angle,scale=1):
 s,r,ds,dr,rot,dep,ph=v
 mag=1+.105*sin(3*angle+ph)+.077*sin(5*angle-.7*ph)
 x=cos(angle)*ds*scale*mag;y=sin(angle)*dr*scale*mag
 return (s+x*cos(rot)-y*sin(rot),r+x*sin(rot)+y*cos(rot))
def pore_rad(v,s,r):
 xc,yc,a,b,beta,_,ph=v;x=s-xc;y=r-yc
 xx=(x*cos(beta)+y*sin(beta))/a;yy=(-x*sin(beta)+y*cos(beta))/b
 th=np.arctan2(yy,xx);return sqrt(xx*xx+yy*yy)/(1+.105*sin(3*th+ph)+.077*sin(5*th-.7*ph))
# Local coordinates across a fired-clay split; three bounded shear steps govern
# relief. The limited model changes materials ONLY in places where a real chip broke.
def transitions(s,r):
    return [(s-.327-.35*r-.035*sin(9*r), .0024, .046, .5+.5*r),
            (r-.39+.35*s-.058*sin(6*s), -.0022, .035, .9-.34*s),
            (s-.747+.22*r-.021*sin(11*r), -.00155, .043, .33+.55*r)]
def xfract(s,r):
    plane=.0625+.0091*s-.0058*r+.0018*abs(s-.19-.50*r)-.0025*abs(r-.77+.23*s)
    for d,h,width,mask in transitions(s,r):
        t=ramp(d/width+.5); plane+=h*t*t*(3-2*t)*mask
    # local spoon-like spall beside, not across, the entire split; broad matte plate
    # to the upper rear remains intact. No regular field of crystalline triangular pits.
    plane-=.00165*exp(-((s-.54)/.17)**2-((r-.77)/.105)**2)
    plane+=.00058*exp(-((s-.79)/.135)**2-((r-.26)/.17)**2)
    return plane
def edgefold(i):return .00042*sin(i*9+.41)+.00019*sin(i*27-.30)
def fxyz(u,s,r,extra=0.):
 y,z=y_z(s,r);right=xfract(s,r)+edgefold(.35*s+.65*r);x=XL+(right-XL)*u
 # small factory cutoff easement on the opposite end, not repeated across the body
 fac=min(1.,max(0.,u/.008));fac=1-(1-fac)**1.7
 y=.024+(y-.024)*(.976+.024*fac)
 z=.0005+(z-.0005)*(.972+.028*fac)
 return np.array([x+extra,y,z])
def layerparam(w):
 # Wrapped front, actual rolled nose and short upper glazed return.
 if w<=.74:return .045+.955*w/.74,1.
 q=(w-.74)/.26;return 1.,1-(.315*(q**1.45))
def glo(w):
 # True localized sections of lost vitreous coat; profile is a boundary of delivered geometry.
 keys=[(0,.0025),(.16,.0018),(.28,.0054),(.31,.0033),(.37,.0024),(.43,.0068),(.47,.0101),(.51,.0090),(.548,.0129),(.574,.0119),(.626,.0073),(.654,.0085),(.682,.0046),(.714,.0043),(.75,.0028),(.82,.0019),(.9,.0033),(1,.0029)]
 return float(np.interp(w,[a for a,b in keys],[b for a,b in keys]))
def stock_glaze(i,w,via=False):
 s,r=layerparam(w);a=fxyz(0,s,r);b=fxyz(1,s,r);u=.0015/(b[0]-a[0])+i*(1-(.0015+glo(w))/(b[0]-a[0]));p=fxyz(u,s,r)
 if via:return p
 e=.00005;q=stock_glaze(i,min(1,w+e),True)-stock_glaze(i,max(0,w-e),True)
 n=unit(np.cross(np.array([1.,0.,0.]),q))
 return p,n
def quant(v):return tuple(np.round(v,9))
class Mesh:
 def __init__(self):self.v=[];self.vm={};self.uv=[];self.uvm={};self.f=[];self.parts=[];self.ng=[]
 def index(self,p):
  key=quant(p)
  if key not in self.vm:self.vm[key]=len(self.v);self.v.append(np.asarray(p))
  return self.vm[key]
 def tex(self,q):
  key=tuple(np.round(q,7))
  if key not in self.uvm:self.uvm[key]=len(self.uv);self.uv.append(q)
  return self.uvm[key]
 def tri(self,poses,uvs,expected,group):
  p=np.array(poses);ix=[self.index(q) for q in p];tx=[self.tex(q) for q in uvs];cr=np.cross(p[1]-p[0],p[2]-p[0])
  if float(cr@expected)<0:ix[1],ix[2]=ix[2],ix[1];tx[1],tx[2]=tx[2],tx[1]
  self.f.append((ix,tx));self.ng.append(group)
 def save(self,path):
  rows=['# Original Bracken fired facing-brick heel; Godot metres, +Y up, CCW OBJ']
  rows+=['v %.7f %.7f %.7f'%tuple(q) for q in self.v];rows+=['vt %.7f %.7f'%tuple(q) for q in self.uv]
  acc={};idx={}
  for (fc,_),g in zip(self.f,self.ng):
   a,b,c=np.array(self.v)[fc];n=np.cross(b-a,c-a)
   for j in fc:
    k=(j,g)
    if k not in acc:acc[k]=n.copy();idx[k]=len(idx)+1
    else:acc[k]+=n
  rows+=['vn %.7f %.7f %.7f'%tuple(unit(x)) for x in acc.values()];rows.append('s 1')
  for (fc,uv),g in zip(self.f,self.ng):rows.append('f '+' '.join(f'{v+1}/{t+1}/{idx[v,g]}' for v,t in zip(fc,uv)))
  path.write_text('\n'.join(rows)+'\n')
  F=np.asarray([f[0] for f in self.f]);pv=np.array(self.v)[F];ed=Counter(tuple(sorted((int(a),int(b)))) for f in F for a,b in zip(f,np.roll(f,-1)))
  sd=np.sum(pv[:,0]*np.cross(pv[:,1],pv[:,2]))/6
  return dict(triangles=len(F),vertices=len(self.v),paired_error=sum(1 for v in ed.values() if v!=2),signed_cm3=float(sd*1e6),bounds_m=[np.array(self.v).min(0).tolist(),np.array(self.v).max(0).tolist()])
def uv_skin(x,y,z,role,s,r):
 # atlas: captured stock top ~54%; created fresh fracture lower section. No mortar on exposed split.
 if role=='cutoff':return (.026+.272*r,.51+.455*s)
 if role=='fresh':return (.025+.95*r,.025+.42*s)
 if role in ('back','front'):return (.016+.966*(x-XL)/.154,.51+.455*s)
 return (.016+.966*(x-XL)/.154,.51+.455*r)
def build(near):
 tier='Near' if near else 'Far';body=Mesh();glaze=Mesh()
 # stable shared boundary sites: every edge of cap has identical vertices in adjoining body faces.
 ss=sorted(set(round(float(x),7) for x in [*np.linspace(0,1,23 if near else 9),.205,.25,.292,.334,.376,.67,.706,.736,.766,.80]))
 rr=sorted(set(round(float(x),7) for x in [*np.linspace(0,1,17 if near else 8),.70,.75,.79,.82,.86,.885,.917,.941,.966,.986,.998]))
 if not near:
  ss=[0.,.16,.23,.292,.34,.43,.60,.69,.736,.785,.87,1.];rr=[0.,.18,.40,.61,.74,.84,.906,.958,.986,1.]
 coords=[]
 for s in ss:coords.extend([(s,0.),(s,1.)])
 for r in rr:coords.extend([(0.,r),(1.,r)])
 coords=list(dict.fromkeys(coords));boundary=len(coords)
 rng=np.random.default_rng(73881);n=28 if near else 5
 for a in range(1,n):
  for b in range(1,n):
   s=(a+rng.uniform(-.29,.29))/n;r=(b+rng.uniform(-.29,.29))/n
   if all(pore_rad(v,s,r)>1.20 for v in (PORES if near else PORES[:3])):coords.append((s,r))
 dep={}
 for pi0,v in enumerate(PORES if near else PORES[:3]):
  num=13 if near else 7
  for scale,depth in ([(1.03,0.),(.72,.68),(.34,.93)] if near else [(1.03,0.)]):
   for j in range(num):
    th=(j+.04*(1-scale))*2*pi/num;s,r=pore_point(v,th,scale);dep[len(coords)]=-v[5]*depth*(.90+.10*sin(2*th+v[6]));coords.append((s,r))
  dep[len(coords)]=-v[5];coords.append((v[0],v[1]))
 C=np.asarray(coords);triang=Delaunay(C*np.array([.05,.043])).simplices
 # Correlated fine roughness underneath three larger cleaves. Avoid R1's uncorrelated
 # 0.9mm per-vertex needles and per-triangle shading that looked like decorative terrazzo.
 breakP=[]
 for j,(s,r) in enumerate(coords):
  extra=dep.get(j,0.)
  if j>=boundary and j not in dep:
   grain=(.000105*sin(38*s+19*r+.78*sin(19*r))+.000072*sin(17*s-47*r+.80*sin(14*s)))
   extra+=(grain+float(rng.triangular(-.00012,-.00002,.00010)))*ramp(min(s,r,1-s,1-r)*30)
  breakP.append(fxyz(1,s,r,extra))
 def emit_face(m,p,q,n,g):m.tri(p,q,n,g)
 for ids in triang:
  pq=[breakP[i] for i in ids];uv=[uv_skin(*q,'fresh',*C[i]) for q,i in zip(pq,ids)];body.tri(pq,uv,[1,0,0],'connected-fired-split')
  pq=[fxyz(0,*C[i]) for i in ids];uv=[uv_skin(*q,'cutoff',*C[i]) for q,i in zip(pq,ids)];body.tri(pq,uv,[-1,0,0],'cutoff')
 uu=[0.,.0035,.008,.29,.64,.91,.968,1.] if near else [0.,.008,.64,1.]
 # Traverse 4 boundary walls using same grids as both terminal caps.
 for role,par,xn in [('front',[(s,1) for s in ss],[0,0,1]),('back',[(s,0) for s in ss],[0,0,-1]),('top',[(1,r) for r in rr],[0,1,0]),('bed',[(0,r) for r in rr],[0,-1,0])]:
  for a,b in zip(uu,uu[1:]):
   for l,r in zip(par,par[1:]):
    keys=[(a,*l),(b,*l),(b,*r),(a,*r)]
    for ids in ((0,1,2),(0,2,3)):
     pq=[fxyz(*keys[j]) for j in ids];uv=[uv_skin(*q,role,*keys[j][1:]) for q,j in zip(pq,ids)]
     # link normal islands over the rolled nose with the front. Other fired edges stay crisply eased.
     ng=('rolled-nose' if role in ('top','front') else role)
     body.tri(pq,uv,xn,ng)
 # Glaze is a separate closed shell; bottom barely embedded, actual variable raised vitreous edge.
 ww=sorted(set(round(float(x),7) for x in [*np.linspace(0,1,33 if near else 15),.16,.28,.31,.37,.43,.47,.51,.548,.574,.626,.654,.682,.714,.74,.75,.82,.9,.95,.98]))
 if not near:ww=[0.,.12,.23,.31,.37,.43,.47,.548,.626,.682,.74,.79,.85,.91,.96,1.]
 us=[0.,.004,.014,.20,.49,.74,.91,.966,.991,1.] if near else [0.,.012,.65,.972,1.]
 def gs(i,w,lvl):
  p,norm=stock_glaze(i,w);edge=min(i,1-i,w*.32,(1-w)*.32)
  th=.00053+.00010*ga(w,.78,.11)+.000047*sin(w*16+1.01*i)*ga(w,.56,.45)
  # Small rounded glass meniscus at the missing edge, not a black seam drawn on clay.
  th*=.50+.50*ramp(edge/.0074)
  return p+norm*(th if lvl else -.000055)
 for inside in (0,1):
  for a,b in zip(us,us[1:]):
   for t,v in zip(ww,ww[1:]):
    keys=[(a,t),(b,t),(b,v),(a,v)]
    for ids in [(0,1,2),(0,2,3)]:
     uv=[keys[i] for i in ids];p=[gs(*q,inside) for q in uv];_,no=stock_glaze((a+b)/2,(t+v)/2)
     glaze.tri(p,uv,no*(1 if inside else -1),'glazeface' if inside else 'glazeback')
 for side,xx in [('left',[(0,w) for w in ww]),('right',[(1,w) for w in ww]),('lower',[(u,0) for u in us]),('upper',[(u,1) for u in us])]:
  for a,b in zip(xx,xx[1:]):
   pq=[gs(*a,0),gs(*b,0),gs(*b,1),gs(*a,1)]
   # Give the return its physically scaled UV thickness instead of a zero-area line.
   def rimuv(pt):
    u,w=pt
    if side=='left':return (.0041,w)
    if side=='right':return (.9959,w)
    if side=='lower':return (u,.0096)
    return (u,.9904)
   uq=[rimuv(a),rimuv(b),b,a]
   if side in ('left','right'):no=np.array([1 if side=='right' else -1,0,0])
   else:
    w=(a[1]+b[1])*.5;no=stock_glaze(a[0],min(1,w+.002),True)-stock_glaze(a[0],max(0,w-.002),True)
    if side=='lower':no=-no
   for ids in [(0,1,2),(0,2,3)]:glaze.tri([pq[j] for j in ids],[uq[j] for j in ids],no,side+'rim')
 out={name:m.save(D/f'{tier}_{name}.obj') for name,m in [('Body',body),('Glaze',glaze)]}
 return out
if __name__=='__main__':
 res={k:build(k=='Near') for k in ['Near','Far']};print(res);(P/'proof/mesh-receipt.json').write_text(json.dumps(res,indent=2)+'\n')
