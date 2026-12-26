"""Silvo original outdoor cast-end courtyard bench. Original editable open game-art geometry; metres exported. Not a technical/rated physical design."""
from pathlib import Path
from collections import defaultdict
import numpy as np,json,hashlib,math
R=Path(__file__).resolve().parents[1];out=R/'production/Map001/Props/B-BENCH-003/meshes'
class Part:
 def __init__(self,n,role,grain,seed=0):
  self.n=n;self.role=role;self.grain=grain;self.v=[];self.f=[];self.seed=seed
 def add(self,p):self.v.append(np.array(p,dtype=float)*.001);return len(self.v)-1
 def triangle(self,a,b,c):
  if len({a,b,c})!=3:return
  if np.linalg.norm(np.cross(self.v[b]-self.v[a],self.v[c]-self.v[a]))<1e-13:raise ValueError(self.n+' has degenerate triangle')
  self.f.append([a,b,c])
 def quad(self,a,b,c,d):self.triangle(a,b,c);self.triangle(a,c,d)
 def loft(self,loops):
  ids=[[self.add(p) for p in q]for q in loops];N=len(ids[0])
  for a,b in zip(ids,ids[1:]):
   for i in range(N):self.quad(a[i],a[(i+1)%N],b[(i+1)%N],b[i])
  for j in [0,-1]:
   k=self.add(np.mean(loops[j],axis=0))
   for i in range(N):
    a,b=ids[j][i],ids[j][(i+1)%N];self.triangle(k,b,a)if j==0 else self.triangle(k,a,b)
 def orient(self):
  vol=sum(np.dot(self.v[a],np.cross(self.v[b],self.v[c]))for a,b,c in self.f)/6
  if vol<0:self.f=[f[::-1]for f in self.f]
  assert abs(vol)>1e-13,self.n
def rr(w,d,r,k):
 r=min(max(.05,r),w*.495,d*.495);a=[]
 for x,y,th in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  for j in range(k+1):
   t=math.radians(th+j*90/k);a.append((x+r*math.cos(t),y+r*math.sin(t)))
 return a
def section(axis,w,h,r,position,k):
 q=rr(w,h,r,k);cx,cy,cz=position
 f=(lambda u,v:(cx+u,cy,cz-v))if axis=='y'else(lambda u,v:(cx+u,cy+v,cz))if axis=='z'else(lambda u,v:(cx,cy+v,cz-u))
 return [f(u,v)for u,v in q]
def item(n,role,grain,ax,levels,k,seed=0):
 p=Part(n,role,grain,seed);p.loft([section(ax,w,h,a,xyz,k)for w,h,a,xyz in levels]);return p
def board(n,role,grain,axis,center,sz,r,b,k,seed):
 x,y,z=center;W,H,D=sz
 w,h,th=(W,D,H)if axis=='y'else(W,H,D)if axis=='z'else(D,H,W)
 b=min(b,th*.42)
 axisvec=np.eye(3)[{'x':0,'y':1,'z':2}[axis]]
 levels=[(w-2*b,h-2*b,max(.05,r-b),center+axisvec*(-th/2)),(w,h,r,center+axisvec*(-th/2+b)),(w,h,r,center+axisvec*(th/2-b)),(w-2*b,h-2*b,max(.05,r-b),center+axisvec*(th/2))]
 return item(n,role,grain,axis,levels,k,seed)
def normalize(v):return v/np.linalg.norm(v)
from ordinary_cdt import indices as real_cdt
# Side silhouette drawn in the elevation plane (native z,y), dimensions mm. One closed casting, not a stack of flat green blocks.
OUT=[(286,8.8),(286,16),(280,21),(257,28),(249,47),(233,163),(221,296),(219,338),(231,388),(251,432),(256,474),(250,518),(230,554),(200,578),(149,599),(78,612),(-15,616),(-107,610),(-154,611),(-177,633),(-206,697),(-231,764),(-247,796),(-257,810),(-270,814),(-285,808),(-293,792),(-292,768),(-283,728),(-260,627),(-240,525),(-219,413),(-215,362),(-228,255),(-242,136),(-255,61),(-261,42),(-276,30),(-299,22),(-303,16),(-303,8.8),(-232,8.8),(-224,19),(-219,39),(-196,113),(-166,198),(-141,264),(-114,302),(-63,324),(13,329),(82,316),(122,297),(148,260),(167,191),(188,107),(201,52),(213,19),(220,8.8)]
WINDOW=[(-167,441),(-176,451),(-170,482),(-152,537),(-128,559),(-90,572),(-21,580),(48,579),(109,570),(154,555),(187,531),(204,501),(208,472),(201,451),(179,439),(141,434),(56,428),(-49,426),(-133,430)]
MOUTH=[(-128,363),(-118,376),(-70,386),(2,388),(67,387),(127,393),(144,390),(141,380),(118,371),(75,363),(16,358),(-42,356),(-96,357)]
def signed(A):return .5*np.sum(A[:,0]*np.roll(A[:,1],-1)-A[:,1]*np.roll(A[:,0],-1))
def fillet(raw,strength,depth):
 raw=np.array(raw,float);res=[]
 for i,b in enumerate(raw):
  a=raw[i-1];c=raw[(i+1)%len(raw)];la=np.linalg.norm(a-b);lc=np.linalg.norm(c-b);r=min(la*.27,lc*.27,strength)
  lo=b+(a-b)/la*r;hi=b+(c-b)/lc*r
  for k in np.linspace(0,1,depth+1):res.append(lo*(1-k)**2+2*b*k*(1-k)+hi*k*k)
 return np.array(res)
def offset(loop,d):
 # Signed into material on a planar loop, so window lip rounds outward and outside lip rounds inward on show face.
 a=normalize2(loop-np.roll(loop,1,axis=0));b=normalize2(np.roll(loop,-1,axis=0)-loop);ln=np.stack([-a[:,1],a[:,0]],1);rn=np.stack([-b[:,1],b[:,0]],1);q=ln+rn;return loop+d*q/np.maximum(np.sum(q*ln,axis=1),.35)[:,None]
def normalize2(p):return p/np.linalg.norm(p,axis=1)[:,None]
def loops_for(far):
 # Two real apertures divide arm clearance and lower cast rib, no alpha cuts.
 out=[]
 for i,xy in enumerate([OUT,WINDOW,MOUTH]):
  A=fillet(xy,7.8 if i==0 else 7.0,1 if far else 3)
  if (signed(A)>0)!=(i==0):A=A[::-1].copy()
  out.append(A)
 return out
def constrained(loops):
 xx=np.vstack(loops);tri=real_cdt(loops);e=defaultdict(int)
 for a,b,c in tri:
  for i,j in [(a,b),(b,c),(c,a)]:e[tuple(sorted([int(i),int(j)]))]+=1
 ends=[e0 for e0,n in e.items()if n==1];wanted=[];roll=0
 for li,loop in enumerate(loops):
  wanted.extend([tuple(sorted([roll+i,roll+(i+1)%len(loop)]))for i in range(len(loop))]);roll+=len(loop)
 return xx,tri,set(wanted)-set(ends),set(ends)-set(wanted)
def splitting(loops,missing):
 offset0=0;ans=[]
 for loop in loops:
  q=[]
  for i,v in enumerate(loop):
   j=(i+1)%len(loop);q.append(v)
   if tuple(sorted([offset0+i,offset0+j]))in missing:q.append((v+loop[j])*.5)
  ans.append(np.array(q));offset0+=len(loop)
 return ans
def side(n,sign,far):
 loops=loops_for(far)
 for _ in range(6):
  inlo=[offset(x,1.25)for x in loops];xx,tri,miss,extra=constrained(inlo)
  if not miss and not extra:break
  if not miss:raise ValueError(('spurious cast boundary',len(extra)))
  loops=splitting(loops,miss)
 assert not miss and not extra,('unconstrained cast polygon',len(miss),len(extra))
 m=Part(n,'steel','cast',19+sign);sections=[];x0=sign*788
 # Coherent original casting with actual draft and radiused mouth returns. Face band is not baked ink.
 for xpos,d in [(-13.5,1.25),(-12.8,.85),(-11.3,.12),(-8.8,0),(8.8,0),(11.3,.12),(12.8,.85),(13.5,1.25)]if not far else[(-13.5,1.25),(-11.3,0),(11.3,0),(13.5,1.25)]:
  flat=np.vstack([offset(x,d)for x in loops]);sections.append([m.add([x0+xpos,point[1],point[0]])for point in flat])
 # xy elevation = z,y; positive 2D winding points toward -X.
 for t in tri:
  aa,bb,cc=map(int,t);v1=xx[bb]-xx[aa];v2=xx[cc]-xx[aa];cr=v1[0]*v2[1]-v1[1]*v2[0]
  if cr<0:bb,cc=cc,bb
  m.triangle(sections[0][aa],sections[0][bb],sections[0][cc]);m.triangle(sections[-1][aa],sections[-1][cc],sections[-1][bb])
 for A,B in zip(sections,sections[1:]):
  st=0
  for lp in loops:
   for i in range(len(lp)):
    u=st+i;v=st+(i+1)%len(lp);m.quad(A[v],A[u],B[u],B[v])
   st+=len(lp)
 return m
def seatplane(z):
 # Plane shared only by each removable slat and its individually cut bearing lug. Pitch changes along the seat.
 return 417+5.2*(z/155.)**2+.043*z
def back_position(y):return -199.-(y-472.)*.247
def back_sweep(x):return -13.5*max(0,1-(x/797.)**2)
def wood_slat(n,back,j,far):
 # All eight members are individually closed curved/tapered wood of genuine volume.
 if back:
  yc=[506.,613.,719.][j];z=back_position(yc);length=1535;w=67.0;th=17.2
 else:
  z=[-144.,-72.,0.,72.,144.][j];yc=seatplane(z);length=1535;w=62.0;th=19.2
 m=Part(n,'wood','x',21+j+9*back);K=1 if far else 3;xs=np.r_[-length/2,-length/2+.75,np.linspace(-length/2+2.8,length/2-2.8,7 if far else 15),length/2-.75,length/2]
 rows=[]
 for x in xs:
  edge=.81 if abs(abs(x)-length/2)<.001 else .96 if abs(abs(x)-(length/2-.75))<.01 else 1.
  sec=rr(w-1.8*(1-edge),th*edge,3.0,K);coords=[]
  if back:
   for u,v in sec:coords.append((x,yc+u,z+back_sweep(x)-.247*u+v))
  else:
   pitch=.043+2*5.2*z/155**2
   for u,v in sec:coords.append((x,yc+pitch*u+v-.72*max(0,1-(x/787)**2),z+u))
  rows.append(coords)
 m.loft(rows);return m
def fitted_lug(n,s,forback,j,far):
 # A genuine mounting shoe turned toward its own slat, keyed into side casting and under the bearing face.
 x=s*767.8
 if forback:
  y=[506.,613.,719.][j];zz=back_position(y);c=np.array([x,y,zz+back_sweep(x)-12.31]);m=board(n,'steel','cast','z',c,(53,33,8),2.5,1.0,1 if far else 3,8)
  m.v=[v+np.array([0,0,-.247*(v[1]-.001*y)])for v in m.v]
 else:
  z=[-144.,-72.,0.,72.,144.][j];y=seatplane(z);pitch=.043+2*5.2*z/155**2;c=np.array([x,y-14.32,z]);m=board(n,'steel','cast','y',c,(53,10,38),3.0,1.3,1 if far else 3,8)
  m.v=[v+np.array([0,(v[2]-.001*z)*pitch,0])for v in m.v]
 return m
def socket(n,s,j,back,far):
 # Separate shallow steel fastener with a genuinely recessed drive and flared head, on the hidden/underside of its seat shoe.
 p=Part(n,'steel','zinc',8);x=s*756.5
 if not back:
  z=[-144.,-72.,0.,72.,144.][j];y=seatplane(z)-19.23;pitch=.043+2*5.2*z/155.**2
  center=np.array([x,y,z]);axis=normalize(np.array([0.,-1.,pitch]));v=normalize(np.array([0.,pitch,1.]))
 else:
  y=[506.,613.,719.][j];z=back_position(y)+back_sweep(s*767.8)-16.15
  center=np.array([x,y,z]);axis=normalize(np.array([0.,-.247,-1.]));v=normalize(np.array([0.,1.,-.247]))
 u=np.array([1.,0,0]);N=12 if far else 24;rows=[]
 for d,rad,hx in[(-.48,4.9,False),(.10,5.65,False),(1.46,5.65,False),(1.98,4.86,False),(1.98,2.09,True),(.31,1.95,True)]:
  q=[]
  for i in range(N):
   a=2*np.pi*i/N;rr=rad*(math.cos(np.pi/6)/math.cos((a% (np.pi/3))-np.pi/6) if hx else 1.0)
   q.append(center+axis*d+(u*math.cos(a)+v*math.sin(a))*rr)
  rows.append(q)
 p.loft(rows);return p
def make(far):
 P=[];k=1 if far else 3
 for s in[-1,1]:
  P.append(side('cast_pier_with_two_open_apertures_'+str(s),s,far))
  for t,z in enumerate([-267.7,253.0]):P.append(board(f'integral_sole_{s}_{t}','steel','cast','y',np.array([s*788,4.6,z]),(60,9.2,87),12,1.8,k,13))
 for back,jmax in[(False,5),(True,3)]:
  context='back'if back else'seat'
  for j in range(jmax):
   P.append(wood_slat(f'{context}_laminated_individual_slat_{j}',back,j,far))
   for s in[-1,1]:
    P.append(fitted_lug(f'{context}_shoe_{j}_{s}',s,back,j,far))
    P.append(socket(f'{context}_keeper_{j}_{s}',s,j,back,far))
 # Rigid original cast splines and continuous timber back are deliberate. No moveable/interactive chair is implied.
 return P
def save(lab,parts):
 rec={};counts={};outs=[];tri={}
 for role in ['wood','steel']:
  vs=[];uvs=[];norms=[];fs=[];groups={}
  for m in [x for x in parts if x.role==role]:
   m.orient();v=np.array(m.v);low=v.min(axis=0);f=np.array(m.f);cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);q=cross/np.linalg.norm(cross,axis=1)[:,None]
   adj=defaultdict(list);edges=defaultdict(list)
   for fi,face in enumerate(f):
    for i in face:adj[i].append(fi)
    for x,y in zip(face,list(face[1:])+[face[0]]):edges[tuple(sorted([int(x),int(y)]))].append(x<y)
   assert all(len(g)==2 and g[0]!=g[1]for g in edges.values()),m.n
   start=len(fs);offset=len(vs);vs.extend(v);seed=m.seed;ext=np.maximum(v.max(axis=0)-v.min(axis=0),1e-5)
   for fi,face in enumerate(f):
    idx=[];dominant=int(np.argmax(abs(q[fi])));g='xyz'.index(m.grain)if role=='wood'else None
    for i in face:
     a=v[i]; n=q[adj[i]];sm=n[(n@q[fi])>.82].sum(axis=0);sm/=np.linalg.norm(sm);norms.append(tuple(round(float(z),6)for z in sm))
     if role=='wood':
      # Registered face source is approx 0.8m square and grain runs along image v.
      # Across the width use either face-plane perpendicular, always keep long grain parallel to the part.
      if dominant!=g:
       cross_axis=3-dominant-g;u=.097*seed+a[cross_axis]/.80;vv=.143*seed+a[g]/.80
      else:
       # Cut ends have explicit GDScript/native conditional original end-finish branch
       # via UV.y high-offset. Do not paint ambling face grain onto cut end surfaces.
       rem=[j for j in range(3)if j!=g];u=64+(a[rem[0]]-low[rem[0]])/.095+(seed%5)*.22;vv=100+(a[rem[1]]-low[rem[1]])/.095
     else:
      # Explicit 146 mm two-role surface tile; positive high-offset V marks the zinc drive, not another source asset.
      px,pz=([2,1]if dominant==0 else[0,2]if dominant==1 else[0,1]);u=.093+a[px]/.146;vv=.127+a[pz]/.146+(48 if m.grain=='zinc'else 0)
     uvs.append((round(float(u),6),round(float(vv),6)));idx.append((offset+int(i)+1,len(uvs)-1,len(norms)-1))
    fs.append(idx)
   groups[m.n]=(start,len(fs));rec[m.n]={'role':role,'grain_axis_or_role':m.grain,'triangles':len(f),'closed_edge_pairs':len(edges),'aabb':[v.min(axis=0).tolist(),v.max(axis=0).tolist()]}
  uv={p:i+1 for i,p in enumerate(dict.fromkeys(uvs))};no={p:i+1 for i,p in enumerate(dict.fromkeys(norms))}
  text=['# Silvo '+role+' original measured role mesh']+['v %.7f %.7f %.7f'%tuple(v)for v in vs]+['vt %.6f %.6f'%u for u in uv]+['vn %.6f %.6f %.6f'%n for n in no]
  for g,(aa,bb)in groups.items():
   text.append('# component '+g)
   for f in fs[aa:bb]:text.append('f '+' '.join(f'{i}/{uv[uvs[j]]}/{no[norms[k]]}'for i,j,k in f))
  p=out/f'SM_Silvo_{role}_{lab}.obj';p.write_text('\n'.join(text)+'\n');tri[role]=len(fs);outs.append([str(p.relative_to(R)),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()])
 return {'tier':lab,'parts':rec,'triangles':tri,'exports':outs}
if __name__=='__main__':
 out.mkdir(parents=True,exist_ok=True);res=[save('Near',make(False)),save('Far',make(True))];(R/'proof').mkdir(exist_ok=True);(R/'proof/mesh.json').write_text(json.dumps(res,indent=2)+'\n');print([(q['tier'],len(q['parts']),q['triangles'],sum(x[1]for x in q['exports']))for q in res])
