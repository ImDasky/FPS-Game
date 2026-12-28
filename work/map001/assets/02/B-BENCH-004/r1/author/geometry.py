"""Nerlow crescent courtyard seat. Eighteen tapered, individually replaceable radial oak boards, two arc-rolled hollow steel runners and two distinct crosswise sand-cast concrete trestles. Y-up metres / origin on real floor. No gameplay interaction."""
from pathlib import Path
from math import sin,cos,tau,pi,sqrt
from collections import defaultdict
import numpy as np,json,sys,hashlib
from PIL import Image
from meshlib import Part
from ordinary_cdt import indices
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/B-BENCH-004';RAD=1860.;HALF=.438;N=18;DZ=222.;PITCH=2*HALF/N;RAILS=[-143.,143.];PILLARS=[-.278,.278];H=None
def norm(a):return a/max(np.linalg.norm(a),1e-18)
def vec(ang,x,y,z):return np.array([x*cos(ang)+(RAD+z)*sin(ang),y,-x*sin(ang)+(RAD+z)*cos(ang)-RAD])
def local(v,a):
 x,y,z=v.T;return np.stack([x*cos(a)-(z+RAD)*sin(a),y,x*sin(a)+(z+RAD)*cos(a)-RAD],axis=-1)
def rr(hu,hv,rad,steps):
 path=[]
 for k,(x,z)in enumerate([(hu-rad,hv-rad),(-hu+rad,hv-rad),(-hu+rad,-hv+rad),(hu-rad,-hv+rad)]):
  for a in np.linspace(k*pi/2.,(k+1)*pi/2.,steps+1):path.append((x+rad*cos(a),z+rad*sin(a)))
 return path
def pointmean(p,l):return p.at(np.mean([p.v[i]for i in l],axis=0))
def unit_part(n,k,a=0,f=0):
 p=Part(n,k);p.angle=a;p.finger=f;return p
def seat_bot(z):return 412.+.0085*z
def slat(i,far):
 a=-HALF+(i+.5)*PITCH;p=unit_part(f'Radial_oak_board_{i:02d}','timber',a,i);rows=[];spec=[(-DZ,2.8),(-DZ+1.1,.78),(-DZ+3.0,0),(-113,0),(-.01,0),(107,0),(DZ-3.,0),(DZ-1.1,.78),(DZ,2.8)]
 if far:spec=[(-DZ,2.6),(-DZ+3.,0),(0.,0),(DZ-3.,0),(DZ,2.6)]
 for z,edge in spec:
  # Required widths vary with radius, preserving a measured sight-through gap rather than overlapping rectangular lumber.
  hw=(RAD+z)*np.tan(PITCH/2)-3.55-edge;hh=19.7-edge;yc=seat_bot(z)+19.7
  row=[]
  for x,y in rr(hw,hh,max(1.1,4.9-edge*.6),2 if far else 4):
   crown=.74*max(0,1.-x*x/max(hw*hw,1.))*max(0.,y/hh);row.append(p.at(vec(a,x,yc+y+crown,z)))
  rows.append(row)
 for a1,b in zip(rows,rows[1:]):p.bridge(a1,b)
 p.bridge([pointmean(p,rows[0])],rows[0]);p.bridge(rows[-1],[pointmean(p,rows[-1])]);return p
def rail(j,far):
 rz=RAILS[j];top=seat_bot(rz)-1.75;hh=16.5;w=16.2;yc=top-hh;p=unit_part('Arc_rolled_hollow_runner_'+str(j),'rail');outer=[];inside=[]
 for theta in np.linspace(-HALF+.010,HALF-.01,22 if far else 43):
  outer.append([p.at(vec(theta,0,yc+y,rz+z))for z,y in rr(w,hh,3.,2 if not far else 1)])
  inside.append([p.at(vec(theta,0,yc+y,rz+z))for z,y in rr(w-2.35,hh-2.35,1.0,2 if not far else 1)])
 for o,i in [(outer,0),(inside,1)]:
  for a,b in zip(o,o[1:]):p.bridge(b,a) if i else p.bridge(a,b)
 p.bridge(inside[-1],outer[-1]);p.bridge(outer[0],inside[0]);orient(p);return p
def polygon_area(o):return sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(o,np.roll(o,-1,axis=0)))*.5
def soften(poly,far):
 q=np.array(poly,float);out=[]
 for i,c in enumerate(q):
  v=q[i-1];w=q[(i+1)%len(q)];l1=np.linalg.norm(v-c);l2=np.linalg.norm(w-c);d=min(13,l1*.28,l2*.28);start=c+norm(v-c)*d;end=c+norm(w-c)*d
  for t in np.linspace(0,1,2 if far else 4):out.append((1-t)**2*start+2*t*(1-t)*c+t*t*end)
 return np.array(out)
def inset(poly,dd):
 cc=1 if polygon_area(poly)>0 else -1;o=[]
 for i,c in enumerate(poly):
  a=norm(c-poly[i-1]);b=norm(poly[(i+1)%len(poly)]-c);n1=cc*np.array([-a[1],a[0]]);n2=cc*np.array([-b[1],b[0]]);nn=norm(n1+n2);o.append(c+nn*dd/max(.18,nn@n1))
 return np.array(o)
def pier_width(y):
 return np.interp(y,[0,19,90,197,293,350,372],[60,64,57,44,57,68,70])
def pier(i,far):
 a=PILLARS[i];p=unit_part('One_piece_tapered_arch_trestle_'+str(i),'stone',a,i)
 # yz profile crosses two true floor pads with uninterrupted 107 mm through relief between. No invisible ceramic blocker fills this hollow.
 shape=[(-171,0),(-110,0),(-101,8),(-88,37),(-70,72),(-48,97),(-22,111),(0,114),(22,111),(48,97),(70,72),(88,37),(101,8),(110,0),(171,0),(175,9),(167,77),(146,158),(140,202),(148,251),(171,343),(176,365),(171,373),(-171,373),(-176,365),(-171,343),(-148,251),(-140,202),(-146,158),(-167,77),(-175,9)]
 p0=soften(shape,far);rows=[];last=None;outlines=[]
 for side,di,ub in [(-1,4.3,0.),(-1,1.1,1.15),(-1,0,3.8),(1,0,3.8),(1,1.1,1.15),(1,4.3,0.)]:
  if far and di==1.1:continue
  outline=soften(inset(np.asarray(shape,float),di),far);row=[p.at(vec(a,side*(pier_width(y)-ub),y,z))for z,y in outline];outlines.append(outline);rows.append(row)
 for q,s in zip(rows,rows[1:]):p.bridge(q,s)
 for k in [0,len(rows)-1]:
  # constrained oriented triangulation in local (radial,height).
  for q in indices([outlines[k]]):
   ids=[rows[k][int(n)]for n in q];p.tri(*ids) if k==0 else p.tri(*ids[::-1])
 # Reconcile side winding with consistent closed boundary. face_cdt winding is geometry-library-specific.
 orient(p)
 if not far:p=cast_relief(p)
 return p
def orient(p):
 parent=defaultdict(list)
 for i,t in enumerate(p.f):
  for aa,bb in zip(t,t[1:]+t[:1]):parent[tuple(sorted((aa,bb)))].append((i,aa<bb))
 assert all(len(v)==2 for v in parent.values()),p.name
 adj=defaultdict(list)
 for x,y in parent.values():
  i,s=x;j,t=y;adj[i].append((j,s==t));adj[j].append((i,s==t))
 used={0:False};stack=[0]
 while stack:
  i=stack.pop()
  for j,flip in adj[i]:
   want=used[i]^flip
   if j in used:assert used[j]==want
   else:used[j]=want;stack.append(j)
 for i,k in used.items():
  if k:p.f[i]=p.f[i][::-1]
def cast_relief(p):
 # Actual Concrete040 height, registered with side UV. Shared homogeneous interpolation holds triangulated boundaries/floor/runner seats continuous. No random displacement.
 out=unit_part(p.name,p.role,p.angle,p.finger);k=3
 def place(v):
  xyz=local(v,p.angle);x,y,z=xyz;u=(z/530.+.27+p.finger*.28)%1;vv=(.19+y/530.+p.finger*.149)%1;hh,ww=H.shape;ii=min(ww-1,int(u*ww));jj=min(hh-1,int((1-vv)*hh));side=np.clip((abs(x)/max(1.,pier_width(y))-.65)/.33,0,1);cut=np.clip((y-15)/22,0,1)*np.clip((362-y)/20,0,1);osc=(H[jj,ii]-.49)*1.03;dx=np.sign(x)*osc*cut*side;return out.at(vec(p.angle,x+dx,y,z))
 for tri in p.f:
  V=np.asarray([p.v[i]for i in tri]);ij={}
  for i in range(k+1):
   for j in range(k-i+1):
    q=V[0]*(1.-(i+j)/k)+V[1]*i/k+V[2]*j/k;ij[(i,j)]=place(q)
  for i in range(k):
   for j in range(k-i):
    out.tri(ij[i,j],ij[i+1,j],ij[i,j+1])
    if i+j+1<k:out.tri(ij[i+1,j],ij[i+1,j+1],ij[i,j+1])
 return out
def boxes(n,role,ang,yc,w,h,zc,depth,bevel,far):
 p=unit_part(n,role,ang);rows=[]
 for z,sh in [(-depth/2,bevel),(-depth/2+bevel,0),(depth/2-bevel,0),(depth/2,bevel)]:
  rows.append([p.at(vec(ang,x,yc+y,zc+z))for x,y in rr(w/2-sh,h/2-sh,min((h/2-sh)*.55,bevel),1 if far else 2)])
 for a,b in zip(rows,rows[1:]):p.bridge(a,b)
 p.bridge([pointmean(p,rows[0])],rows[0]);p.bridge(rows[-1],[pointmean(p,rows[-1])]);return p
def make(far):
 ps=[slat(i,far)for i in range(N)]+[rail(i,far)for i in range(2)]+[pier(i,far)for i in range(2)]
 for i in range(N):
  a=-HALF+(i+.5)*PITCH
  for j,rz in enumerate(RAILS):
   ps.append(boxes(f'Isolation_button_{i:02d}_{j}','rubber',a,seat_bot(rz)-.7,38.,2.3,rz,27.,.42,far))
 for i,a in enumerate(PILLARS):
  for j,rz in enumerate(RAILS):
   y=seat_bot(rz)-1.75-2*16.5;ps.append(boxes(f'Cast_bearing_saddle_{i}_{j}','rail',a,(y+372.6)/2,112.,y-372.6+.3,rz,49.,1.3,far))
 return ps
def write_tier(lv,ps):
 allparts=[];data=defaultdict(lambda:{'v':[],'fs':[],'uv':{},'n':{}})
 for p in ps:
  v,f,ns,rec=p.inspect();allparts.append(rec);adj=defaultdict(list)
  for j,tri in enumerate(f):
   for k in tri:adj[int(k)].append(j)
  seen={}
  for j,tri in enumerate(f):
   xyz=v[tri];n=ns[j];li=local(xyz*1000.,p.angle)/1000.;ang=p.angle;radial=np.array([sin(ang),0,cos(ang)]);tangent=np.array([cos(ang),0,-sin(ang)]);role=p.role
   if role=='timber' and abs(n@radial)>.83:role='endcut'
   d=data[role]
   if (p.name,role)not in seen:seen[p.name,role]={};d['fs'].append('# component '+p.name)
   idx=seen[p.name,role];ref=[]
   if role=='timber':
    # physical board grain follows length, not the world axes of the curved assembled bench.
    o=np.array([(.155+p.finger*.18731)%1,(.630+p.finger*.23127)%1]);uv=np.stack([li[:,0] if abs(n[1])>.42 else li[:,1],li[:,2]],axis=1)/.558+o
   elif role=='endcut':uv=np.stack([li[:,0]*1.2,li[:,1]-.412],axis=1)/.183+np.array([.22+(p.finger*.095)% .5,.31+p.finger*.012])
   elif role=='stone' and abs(n@tangent)>.53:uv=np.stack([li[:,2]/.53+.27+p.finger*.28,li[:,1]/.53+.19+p.finger*.149],axis=1)
   else:
    ax=int(np.argmax(abs(n)));uv=xyz[:,{0:(2,1),1:(0,2),2:(0,1)}[ax]]/(.53 if role=='stone' else .22)
   tt,uu=uv[1]-uv[0],uv[2]-uv[0]
   if abs(tt[0]*uu[1]-tt[1]*uu[0])<1e-13:uv=xyz[:,{0:(2,1),1:(0,2),2:(0,1)}[int(np.argmax(abs(n)))]]/.42
   for i,k in enumerate(tri):
    if k not in idx:idx[k]=len(d['v'])+1;d['v'].append(v[k])
    normals=ns[adj[int(k)]];smooth=norm(normals[(normals@n)>.804].sum(0));ni=d['n'].setdefault(tuple(np.round(smooth,7)),len(d['n'])+1);uu=d['uv'].setdefault(tuple(np.round(uv[i],8)),len(d['uv'])+1);ref.append(f'{idx[k]}/{uu}/{ni}')
   d['fs'].append('f '+' '.join(ref))
 out={};D=A/'meshes';D.mkdir(parents=True,exist_ok=True)
 for role,d in data.items():
  b=('# Nerlow original crescent public bench, room metres +Y up; genuine individually fitted pieces.\n'+'\n'.join(['v %.7f %.7f %.7f'%tuple(v)for v in d['v']]+['vt %.8f %.8f'%o for o in d['uv']]+['vn %.7f %.7f %.7f'%o for o in d['n']]+d['fs'])+'\n').encode();fp=D/f'SM_Nerlow_{role}_{lv}.obj';fp.write_bytes(b);out[fp.name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'triangles':sum(s.startswith('f ')for s in d['fs'])}
 return {'tier':lv,'triangles':sum(v['triangles']for v in allparts),'authored_closed_components':len(allparts),'parts':allparts,'files':out}
if __name__=='__main__':
 height=Path(sys.argv[1]);b=height.read_bytes();t=np.asarray(Image.open(height),np.float32);H=t/65535. if t.max()>1024 else t/255.;print('height source',hashlib.sha256(b).hexdigest(),H.shape,float(H.min()),float(H.max()));out={k:write_tier(k,make(k=='Far'))for k in ['Near','Far']};(R/'proof/real-geometry.json').write_text(json.dumps(out,indent=2)+'\n');print([(k,o['triangles'],o['authored_closed_components'])for k,o in out.items()])
