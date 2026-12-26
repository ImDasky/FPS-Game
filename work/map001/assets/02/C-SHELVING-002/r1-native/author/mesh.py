"""Marin compact stepped retail display. Original editable open game-art geometry; metres exported. Not a technical/rated physical design."""
from pathlib import Path
from collections import defaultdict
import numpy as np,json,hashlib,math
R=Path(__file__).resolve().parents[1];out=R/'production/Map001/Props/C-SHELVING-002/meshes'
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
def rounded_path(coords,r,depth):
 pts=[np.array(x,dtype=float)for x in coords];out=[pts[0]]
 for a,b,c in zip(pts,pts[1:],pts[2:]):
  l=np.linalg.norm(b-a);m=np.linalg.norm(c-b);cut=min(r,l*.37,m*.37)
  lo=b+(a-b)*cut/l;hi=b+(c-b)*cut/m
  out.extend([(1-t)**2*lo+2*t*(1-t)*b+t*t*hi for t in np.linspace(0,1,depth+1)])
 out.append(pts[-1]);return out
def hollow_side(n,s,far):
 # Closed tube with true outer skin, internal bore and two annular feet.
 data=[(s*558,9.5,236),(s*558,96,236),(s*558,315,213),(s*558,600,106),
       (s*558,849,-8),(s*558,1047,-91),(s*558,1080,-118),(s*558,1084,-173),(s*558,1050,-193),(s*558,65,-193),(s*558,9.5,-193)]
 path=rounded_path(data,29,2 if far else 6);N=8 if far else 18;m=Part(n,'steel','enamel',1)
 rings=[]
 for j,v in enumerate(path):
  tt=normalize(path[min(j+1,len(path)-1)]-path[max(0,j-1)]);u=np.array([1.,0.,0.]);b=normalize(np.cross(tt,u))
  rings.append([[m.add(v+rx*np.cos(2*np.pi*i/N)*u+rz*np.sin(2*np.pi*i/N)*b)for i in range(N)]for rx,rz in[(12,14),(9.8,11.8)]])
 for j in range(len(rings)-1):
  for h in [0,1]:
   for k in range(N):
    a,b=rings[j][h],rings[j+1][h];f=[a[k],a[(k+1)%N],b[(k+1)%N],b[k]];m.quad(*(f if h==0 else f[::-1]))
 for j in [0,-1]:
  ou,inn=rings[j]; 
  for k in range(N):
   f=[ou[k],inn[k],inn[(k+1)%N],ou[(k+1)%N]];m.quad(*(f if j==0 else f[::-1]))
 return m
def folded_strip(n,x0,x1,path,t,role,far):
 # Actual folded removable facet at front of timber board; continuous strip follows original profile.
 q=rounded_path(path,1.55,1 if far else 3);p=Part(n,'steel',role,2)
 normals=[]
 for i,pt in enumerate(q):
  tangent=normalize(q[min(i+1,len(q)-1)]-q[max(0,i-1)]);normals.append(np.array([-tangent[1],tangent[0]])*t/2)
 ids=np.array([[[p.add((x,*(v+n*s)))for s in [-1,1]]for v,n in zip(q,normals)]for x in[x0,x1]])
 for i in range(len(q)-1):
  for x in[0,1]:
   f=[ids[x,i,0],ids[x,i+1,0],ids[x,i+1,1],ids[x,i,1]];p.quad(*(f[::-1]if x==0 else f))
  for k in[0,1]:
   f=[ids[0,i,k],ids[1,i,k],ids[1,i+1,k],ids[0,i+1,k]];p.quad(*(f[::-1]if k==0 else f))
 for j in[0,len(q)-1]:
  f=[ids[0,j,0],ids[0,j,1],ids[1,j,1],ids[1,j,0]];p.quad(*(f[::-1]if j==0 else f))
 return p
def annulus_hw(n,s,center,far):
 # Real hole through a separate pressed stamped clip, not a painted dot.
 m=Part(n,'steel','zinc',4);N=10 if far else 24;x,y,z=center
 rings=[]
 for u,r in [(0,5.75),(.62,6.25),(1.35,5.95),(1.35,2.62),(1.04,2.35),(.10,2.35)]:
  rings.append([m.add([x+u*s,y+r*np.sin(2*np.pi*k/N),z+r*np.cos(2*np.pi*k/N)])for k in range(N)])
 for j,a in enumerate(rings):
  b=rings[(j+1)%len(rings)]
  for k in range(N):m.quad(a[k],a[(k+1)%N],b[(k+1)%N],b[k])
 return m
TIERS=[(205,-165,211),(515,-164,130),(826,-164,-5)]
def make(far):
 P=[];k=1 if far else 4
 def B(n,role,g,ax,c,sz,r,b,idx=0):P.append(board(n,role,g,ax,np.array(c,float),sz,r,b,k,idx))
 def frontpost(y):
  return np.interp(y,[96,315,600,849,1047],[236,213,106,-8,-91])
 for sx in[-1,1]:
  P.append(hollow_side('bow_end_hollow_tube_'+str(sx),sx,far))
  for j,z in enumerate([-193,236]):
   B(f'floor_shoe_{sx}_{j}','steel','phenolic','y',[558*sx,5,z],[30.8,10,34],9.7,1.7,4)
 for ti,(base,back,front)in enumerate(TIERS):
  d=front-back;g=(front+back)/2;ledger_base=base-11.25;ledger_z=frontpost(ledger_base)
  # Two end ledgers are welded to the side hoop, below the two load rails. No unsupported floating deck.
  for sx in[-1,1]:
   B(f'bow_ledger_{ti}_{sx}','steel','enamel','z',[sx*558,ledger_base,(-193+ledger_z)/2],[16.5,16.5,ledger_z+193],2.8,.65,2)
   for k0,z in enumerate([back+12,front-12]):
    # Individual round keeper on the outside of each load rail junction; recessed socket is a true through-hole.
    P.append(annulus_hw(f'removable_keeper_eye_{ti}_{sx}_{k0}',sx,[sx*566.12,ledger_base,z],far))
  for j,z in enumerate([back+12,front-12]):
   B(f'bearing_crossrail_{ti}_{j}','steel','enamel','x',[0,base-8.15,z],[1118.5,15.0,16.4],2.4,.72,9)
   for sx in[-1,1]:
    # Three-dimensional rubber setting slip nested in the rail top. Outermost 0.25mm into board.
    B(f'black_seat_pad_{ti}_{sx}_{j}','steel','phenolic','y',[sx*492,base-.30,z],[53,0.8,13],1.45,.27,10)
  # Three distinct *removable* timber decks in a stepped presentation profile. One curved front blackened ticket strip per deck.
  B(f'oiled_timber_display_deck_{ti}','wood','x','y',[0,base+8.9,g],[1089.0,18,d],4.1,1.85,21+ti*7)
  B(f'continuous_rear_slide_stop_{ti}','wood','x','z',[0,base+22,back+4.20],[1085.4,20.0,8.4],1.25,.65,33+ti)
  P.append(folded_strip(f'rolled_ticket_channel_{ti}',-408,408,[(base+12,front-.2),(base+12,front+1.7),(base+10.7,front+3.05),(base-5.5,front+2.85),(base-6.6,front+1.6),(base-5,front+.68)],1.05,'zinc',far))
 for j,z in enumerate([-157,179]):
  B('lower_foot_tie_'+str(j),'steel','enamel','x',[0,63,z],[1117.5,12.8,14.2],2.1,.55,9)
 for sx in[-1,1]:
  B('base_side_rail_'+str(sx),'steel','enamel','z',[558*sx,63,21.5],[15.3,13.8,429.0],2.2,.52,13)
 # Intentionally no diagonal screen: the reusable end frames and lower ties leave the display open.
 return P
def save(lab,parts):
 rec={};counts={};outs=[];tri={}
 for role in ['wood','steel']:
  vs=[];uvs=[];norms=[];fs=[];groups={}
  for m in [x for x in parts if x.role==role]:
   m.orient();v=np.array(m.v);f=np.array(m.f);cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);q=cross/np.linalg.norm(cross,axis=1)[:,None]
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
       rem=[j for j in range(3)if j!=g];u=64+(a[rem[0]]-v[:,rem[0]].min())/.095+(seed%5)*.22;vv=100+(a[rem[1]]-v[:,rem[1]].min())/.095
     else:
      t={'enamel':0,'zinc':1,'phenolic':2}[m.grain];dt=(a-v.min(axis=0))/ext;px,pz=([2,1]if dominant==0 else[0,2]if dominant==1 else[0,1]);u=.04+.92*dt[px];vv=(t+.04+.92*dt[pz])/3
     uvs.append((round(float(u),6),round(float(vv),6)));idx.append((offset+int(i)+1,len(uvs)-1,len(norms)-1))
    fs.append(idx)
   groups[m.n]=(start,len(fs));rec[m.n]={'role':role,'grain_axis_or_role':m.grain,'triangles':len(f),'closed_edge_pairs':len(edges),'aabb':[v.min(axis=0).tolist(),v.max(axis=0).tolist()]}
  uv={p:i+1 for i,p in enumerate(dict.fromkeys(uvs))};no={p:i+1 for i,p in enumerate(dict.fromkeys(norms))}
  text=['# Marin '+role+' original measured role mesh']+['v %.7f %.7f %.7f'%tuple(v)for v in vs]+['vt %.6f %.6f'%u for u in uv]+['vn %.6f %.6f %.6f'%n for n in no]
  for g,(aa,bb)in groups.items():
   text.append('# component '+g)
   for f in fs[aa:bb]:text.append('f '+' '.join(f'{i}/{uv[uvs[j]]}/{no[norms[k]]}'for i,j,k in f))
  p=out/f'SM_Marin_{role}_{lab}.obj';p.write_text('\n'.join(text)+'\n');tri[role]=len(fs);outs.append([str(p.relative_to(R)),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()])
 return {'tier':lab,'parts':rec,'triangles':tri,'exports':outs}
if __name__=='__main__':
 out.mkdir(parents=True,exist_ok=True);res=[save('Near',make(False)),save('Far',make(True))];(R/'proof').mkdir(exist_ok=True);(R/'proof/mesh.json').write_text(json.dumps(res,indent=2)+'\n');print([(q['tier'],len(q['parts']),q['triangles'],sum(x[1]for x in q['exports']))for q in res])
