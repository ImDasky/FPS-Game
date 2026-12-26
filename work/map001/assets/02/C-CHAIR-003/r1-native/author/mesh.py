"""Idra original bentwood occasional chair. Millimetre authoring; editable metric OBJ output. Not a technical/rated physical design."""
from pathlib import Path
from collections import defaultdict
import numpy as np,json,hashlib,math
R=Path(__file__).resolve().parents[1];out=R/'production/Map001/Props/C-CHAIR-003/meshes'
class Part:
 def __init__(self,n,role,grain,seed=0):
  self.n=n;self.role=role;self.grain=grain;self.v=[];self.f=[];self.seed=seed;self.uvmeta={};self.end_indices=set()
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
# Mark the direction of a real bent timber section: lengths follow the curved centreline, not a world texture projection.
def annotate(p,rows,centres,perimeter):
 ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(centres),axis=0),axis=1))]
 for j,row in enumerate(rows):
  for k,i in enumerate(row):p.uvmeta[i]=(perimeter[k]*.001,ar[j]*.001)
def cap(p,row,back):
 i=p.add(np.mean([p.v[x]*1000 for x in row],axis=0));p.end_indices.add(i)
 for j,x in enumerate(row):
  y=row[(j+1)%len(row)];p.triangle(i,y,x)if back else p.triangle(i,x,y)
def arm_y(z):
 # True flat clamping seats at the two mortise boundaries. A low, shallow sweep is visible between them.
 if z< -185:return 559-14*(min(1,(-185-z)/39)**1.8)
 if z<= -145:return 559
 if z<149:
  t=(z+145)/294;h=t*t*(3-2*t);return 559-2*h-9*math.sin(math.pi*t)**2
 if z<=190:return 557
 return 557+4*min(1,(z-190)/25)**1.5
def arm_x(s,z):return s*(263+5*np.sin(np.pi*np.clip((z+145)/294,0.,1.))**2)
def arm(n,s,far):
 p=Part(n,'wood','z',7+s)
 # A single closed machined arm component with two physically modelled blind mortises, not floating pegs.
 samples=np.linspace(-145,149,10 if far else 22).tolist()
 zs=sorted(set([-222,-220.5,-215,-201,-185,-171.5,-158.5,-145,149,162.5,175.5,190,204,211.5,214]+samples))
 # Erase unintentionally duplicated step endpoints only.
 zs=[x for i,x in enumerate(zs)if i==0 or abs(x-zs[i-1])>.001]
 rows=[];centres=[];perm=None
 for z in zs:
  v=abs(z+4)/219;w=(39+8*min(1,v)**2);h=29+1.8*min(1,v)+2.2*math.cos((z+150)*.015)
  endscale=.77 if z in[-222,214]else .94 if z in[-220.5,211.5]else 1.;w*=endscale;h*=endscale
  r=3.4 if far else 4.2;k=1 if far else 4
  # Start at the underside, adding explicit ±8mm transitions for each cut's x-facing shoulders.
  sec=[(-w/2+r,0),(-8,0),(8,0),(w/2-r,0)]
  for cx,cy,a0 in[(w/2-r,r,-90),(w/2-r,h-r,0),(-w/2+r,h-r,90),(-w/2+r,r,180)]:
   idx=list(range(1,k+1))if a0==-90 else list(range(k+1))
   for j in idx:
    t=np.deg2rad(a0+90*j/k);pt=(cx+r*np.cos(t),cy+r*np.sin(t))
    if np.linalg.norm(np.asarray(pt)-np.asarray(sec[0]))>.001:sec.append(pt)
  x=arm_x(s,z);y=arm_y(z);rows.append([p.add([x+a,y+b,z])for a,b in sec]);centres.append([x,y+h/2,z])
  if perm is None:
   xy=np.array(sec);perm=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
 for j in range(len(rows)-1):
  a,b=rows[j:j+2]
  for i in range(len(a)):
   pts=[a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]]
   if i==1 and (abs(zs[j]+171.5)<.001 or abs(zs[j]-162.5)<.001):
    inset=[p.add(p.v[ix]*1000+[0,13.1,0])for ix in pts]
    for k in range(4):p.quad(pts[k],pts[(k+1)%4],inset[(k+1)%4],inset[k])
    p.quad(*inset)
   else:p.quad(*pts)
 cap(p,rows[0],True);cap(p,rows[-1],False);annotate(p,rows,centres,perm);return p
def leg(n,s,zsign,far):
 p=Part(n,'wood','y',15+s+3*zsign);k=1 if far else 3;z0=169 if zsign==1 else -165;footz=241 if zsign==1 else -254;Y=arm_y(z0);rings=[];centres=[]
 for y,w,d,r in[(2.85,23,24,4),(4.5,25.5,26,4.4),(65,26.2,27,4.5),(182,27.3,31,4.8),(322,30,34,5.6),(405,28.6,31,5.2),(Y-1.4,27.4,25.6,4),(Y+.13,26.2,24.9,3.8),(Y+.13,14.5,11.8,.72),(Y+11.75,14.5,11.8,.72),(Y+12.06,13.9,11.1,.60)]:
  t=min(1,max(0,y/(Y-3)));x=s*(263+15*(1-t)**1.7);z=z0+(footz-z0)*(1-t)**1.5;c=[x,y,z]
  rings.append([p.add([x+a,y,z+b])for a,b in rr(w,d,r,k)]);centres.append(c)
 for a,b in zip(rings,rings[1:]):
  for j in range(len(a)):p.quad(a[j],a[(j+1)%len(a)],b[(j+1)%len(a)],b[j])
 cap(p,rings[0],True);cap(p,rings[-1],False);xy=np.array(rr(27,29,4.1,k));annotate(p,rings,centres,np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]);return p
def backrail(far):
 p=Part('curved_sprung_back_rail','wood','x',22);step=13 if far else 37;k=1 if far else 4;rrs=[];centres=[];grid=np.r_[-267,-265,np.linspace(-262,262,step),265,267]
 for x in grid:
  f=abs(x/267);zc=-252+44*f**2.1;yc=652+19*(1-f**2);hh=(95-29*f**2.6)*(1 if abs(x)<=265 else .94);d=18.5+3.5*f;u=np.array([1.,0.,(np.sign(x)*44*2.1/267*f**1.1 if x else 0)]);normal=normalize(np.cross(u,[0,1,0]))
  cen=np.array([x,yc,zc]);row=[]
  for a,b in rr(d,hh,4.2,k):
   row.append(p.add(cen+normal*a+[0,b,-b*.125]))
  rrs.append(row);centres.append(cen)
 for a,b in zip(rrs,rrs[1:]):
  for j in range(len(a)):p.quad(a[j],a[(j+1)%len(a)],b[(j+1)%len(a)],b[j])
 cap(p,rrs[0],True);cap(p,rrs[-1],False);v=np.array(rr(20,92,4.2,k));annotate(p,rrs,centres,np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]);return p
def torso(far):
 p=Part('gusseted_soft_seat','cloth','upholstery',0);N=48 if far else 128;ang=np.arange(N)*2*np.pi/N
 def edge(f):return [math.copysign(abs(math.cos(f))**.57,math.cos(f)),math.copysign(abs(math.sin(f))**.57,math.sin(f))]
 rings=[]
 for factor,dy,kind in[(.22,0,'flat'),(.70,0,'flat'),(.91,0,'flat'),(.961,2.2,'turn'),(.985,7,'turn'),(.991,17,'side'),(.974,27,'side'),(.983,38,'side'),(1,49,'welt'),(.997,54,'turn'),(.984,58.8,'turn'),(.924,65.6,'crown'),(.75,70.8,'crown'),(.53,72.7,'crown'),(.27,71.6,'crown')]:
  row=[]
  for a in ang:
   e,g=edge(a);offset=0.
   for center,d,w in[(-.74,3.1,.16),(.58,2.3,.21),(2.47,2.6,.18),(-2.43,2.4,.15)]:
    delta=math.atan2(math.sin(a-center),math.cos(a-center));offset+=d*math.exp(-(delta/w)**2)*math.exp(-((dy-29)/17)**2)
   x=e*(244*factor-offset);z=g*(211*factor-offset)+2.;y=359+.035*z+dy
   if kind=='crown':y+=1.1*math.sin(a+.26)*factor**3-(3.4 if g<0 else 1.5)*(1-factor)**1.3
   row.append(p.add([x,y,z]))
  rings.append(row)
 for a,b in zip(rings,rings[1:]):
  for j in range(N):p.quad(a[j],a[(j+1)%N],b[(j+1)%N],b[j])
 cap(p,rings[0],True);cap(p,rings[-1],False);return p
def welt(far):
 p=Part('breather_piping_around_crown','cloth','corded',0);N=48 if far else 128;K=5 if far else 8;rings=[]
 for i in range(N):
  a=2*np.pi*i/N
  def xy(b):return np.array([244*math.copysign(abs(math.cos(b))**.57,math.cos(b)),2+211*math.copysign(abs(math.sin(b))**.57,math.sin(b))])
  pos=xy(a);tt=normalize(xy(a+.001)-xy(a-.001));away=np.array([tt[1],-tt[0]]);normal=np.array([away[0],0,away[1]]);up=np.array([0.,1.,0.]);q=np.array([pos[0],359+.035*pos[1]+49.7,pos[1]])+normal*.3
  rings.append([p.add(q+normal*(1.72*math.cos(2*np.pi*j/K))+up*(1.43*math.sin(2*np.pi*j/K)))for j in range(K)])
 for i,a in enumerate(rings):
  b=rings[(i+1)%N]
  for j in range(K):p.quad(a[j],a[(j+1)%K],b[(j+1)%K],b[j])
 return p
def make(far):
 P=[];k=1 if far else 3
 def B(n,r,g,ax,c,sz,rd,bev,idx=0):return board(n,r,g,ax,np.array(c,float),sz,rd,bev,k,idx)
 for s in[-1,1]:
  P.append(arm('mortised_palm_rail_'+str(s),s,far))
  for flag in[-1,1]:
   P.append(leg(f'tenoned_splayed_stile_{s}_{flag}',s,flag,far))
   x=s*(263+15*(1-3./554)**1.7);z0=169 if flag>0 else -165;zf=241 if flag>0 else -254;z=z0+(zf-z0)*(1-3./554)**1.5
   P.append(B(f'felt_sole_{s}_{flag}','cloth','felt','y',[x,1.555,z],[22.4,3.11,24.2],3.8,.42,1))
  # Rear stays terminate physically inside the curved back instead of stopping at a common axis-aligned fascia.
  pp=item('curved_tilt_back_stile_'+str(s),'wood','y','y',[(19,22,3,[s*239,340,-186]),(26,28,4,[s*241,359,-187]),(27.5,24,4,[s*244,441,-194]),(26.5,23,4,[s*246,545,-202]),(22.5,18.8,3.2,[s*247,627,-207.5]),(20.2,15.7,2.8,[s*247,654,-211.5])],k,21+s);P.append(pp)
  support=B('seat_side_apron_'+str(s),'wood','z','z',[s*250,343,3],[33.5,42.5,389],3,1.4,29+s);P.append(support)
 for z in[-177.,175.]:
  b=B('mortised_cross_apron_'+str(int(z)),'wood','x','x',[0,340,z],[524,37,26],2.9,1.4,32+int(z>0));P.append(b)
 for j,z in enumerate([-121.,0.,121.]):
  a=B('pitched_underseat_lamella_'+str(j),'wood','x','y',[0,353.7,z],[491,11,60.5],5,1.2,36+j)
  a.v=[v+np.array([0,v[2]*.035,0])for v in a.v];P.append(a)
 P.extend([backrail(far),torso(far),welt(far)]);return P
def save(lab,parts):
 rec={};counts={};outs=[];tri={}
 for role in ['wood','cloth']:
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
      if all(i0 in m.uvmeta for i0 in face) and not any(j in m.end_indices for j in face):
       # Bending laminates preserve grain running along the sweep instead of changing axes as a function of camera.
       q0,q1=m.uvmeta[i];u=.087*seed+q0/.80;vv=.103*seed+q1/.80
      elif dominant!=g and not any(j in m.end_indices for j in face):
       cross_axis=3-dominant-g;u=.097*seed+a[cross_axis]/.80;vv=.143*seed+a[g]/.80
      else:
       # Cut ends have explicit GDScript/native conditional original end-finish branch
       # via UV.y high-offset. Do not paint ambling face grain onto cut end surfaces.
       rem=[j for j in range(3)if j!=g];u=64+(a[rem[0]]-low[rem[0]])/.095+(seed%5)*.22;vv=100+(a[rem[1]]-low[rem[1]])/.095
     else:
      # Macro color/normal Weave is at 66mm repeat, no fake baked highlights. Component flags separated well beyond geometry UV extents.
      px,pz=([2,1]if dominant==0 else[0,2]if dominant==1 else[0,1]);u=.12+a[px]/.066;vv=.25+a[pz]/.066+{'upholstery':0,'corded':40,'felt':85}[m.grain]
     uvs.append((round(float(u),6),round(float(vv),6)));idx.append((offset+int(i)+1,len(uvs)-1,len(norms)-1))
    fs.append(idx)
   groups[m.n]=(start,len(fs));rec[m.n]={'role':role,'grain_axis_or_role':m.grain,'triangles':len(f),'closed_edge_pairs':len(edges),'aabb':[v.min(axis=0).tolist(),v.max(axis=0).tolist()]}
  uv={p:i+1 for i,p in enumerate(dict.fromkeys(uvs))};no={p:i+1 for i,p in enumerate(dict.fromkeys(norms))}
  text=['# Idra '+role+' original measured role mesh']+['v %.7f %.7f %.7f'%tuple(v)for v in vs]+['vt %.6f %.6f'%u for u in uv]+['vn %.6f %.6f %.6f'%n for n in no]
  for g,(aa,bb)in groups.items():
   text.append('# component '+g)
   for f in fs[aa:bb]:text.append('f '+' '.join(f'{i}/{uv[uvs[j]]}/{no[norms[k]]}'for i,j,k in f))
  p=out/f'SM_Idra_{role}_{lab}.obj';p.write_text('\n'.join(text)+'\n');tri[role]=len(fs);outs.append([str(p.relative_to(R)),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()])
 return {'tier':lab,'parts':rec,'triangles':tri,'exports':outs}
if __name__=='__main__':
 out.mkdir(parents=True,exist_ok=True);res=[save('Near',make(False)),save('Far',make(True))];(R/'proof').mkdir(exist_ok=True);(R/'proof/mesh.json').write_text(json.dumps(res,indent=2)+'\n');print([(q['tier'],len(q['parts']),q['triangles'],sum(x[1]for x in q['exports']))for q in res])
