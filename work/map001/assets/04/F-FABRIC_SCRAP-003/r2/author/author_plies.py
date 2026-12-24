"""Original two independently closed twisted bast bundle plies for each warp/fill. The far receiving shell retains its established R1 role. Blunt fake woven strip ends are replaced by varying-length real separated plies. Units mm."""
from pathlib import Path
from collections import Counter
import math,hashlib,json,numpy as np,os
from weave import *
D=Path(os.environ.get('WREN_STAGE',Path(__file__).resolve().parents[1]));P=D/'production'
def num(f,nd):
 s=f'{f:.{nd}f}'.rstrip('0').rstrip('.')
 return '0' if s in ('','-0') else s[1:] if s.startswith('0.') else '-'+s[2:] if s.startswith('-0.') else s
def bounds(g,j,q):
 lo,hi=(left[j],right[j]) if g=='warp' else weft_bounds(j)
 if g=='warp':
  k1=1.8+1.4*(1+math.sin(j*2.17+.3));k2=1.35+1.8*(1+math.sin(j*3.07+.27));lo+=k1 if q==(j%2) else 0.;hi-=k2 if q!=j%2 else 0.
 else:
  lo+= (.35+.48*(1+math.cos(j*.94))) if q==(j%2) else 0.;hi-= (.45+.37*(1+math.sin(j*.75))) if q!=j%2 else 0.
 return lo,hi
def basis(t,g,j,flat):
 c,n,a,b,lo,hi=yarn(t,g,j,flat)
 tan=un(yarn(t+.012,g,j,flat)[0]-yarn(t-.012,g,j,flat)[0]);W=un(np.cross(tan,n));H=un(np.cross(W,tan))
 return c,n,W,H,a,b,tan
def geom(g,j,q,t,flat=False):
 c,n,W,H,a,b,tn=basis(t,g,j,flat);lo,hi=bounds(g,j,q);span=max(0,min(t-lo,hi-t));end=1.-sm(span/(3.1 if g=='warp' else 1.45))
 # Jute bast cords compress against cross yarns: their rotated double lobes are individually real, not a quadrilateral ribbon with a twist painted on.
 A=a*.98;B=b*1.33
 twist=(.66+.047*math.sin(j*.69))*t+.121*math.sin(.35*t+.63*j)+1.21*j+q*pi;co=math.cos(twist);si=math.sin(twist)
 taper=.93-.74*end*(.91+.09*math.cos(j*.78+q))
 # The free head is independently parted from its mate in the last exposed bast length. Within the body the pair has a closely packed natural seam.
 ap=.548+.26*end if g=='warp' else .548+.16*end
 c=c+W*(A*ap*co)+H*(B*ap*si)
 return c,W,H,A,B,float(taper),float(end),co,si
def build(g,flat,path):
 V=[];N=[];F=[];T=[];roles=[];ns=5
 for j in range(NW if g=='warp' else NF):
  for q in range(2):
   lo,hi=bounds(g,j,q);tt=[t for t in samples(g,j,'Near') if lo+.90<t<hi-.90]+[lo,lo+.41,hi-.40,hi];tt=sorted(set(round(t,6) for t in tt));t2=[]
   for t in tt:
    if not t2 or t-t2[-1]>=.34:t2.append(t)
   # The few unpicked free lengths can be several mm: leaving one long chord across a half-turn makes the two real helices cut through each other at exactly the torn fringe. Add local rings only on such lengths.
   tt=[t2[0]]
   for a0,b0 in zip(t2[:-1],t2[1:]):
    div=max(1,math.ceil((b0-a0)/1.74));tt.extend(float(a0+(b0-a0)*k/div) for k in range(1,div+1))
   start=len(F);rings=[];us=[]
   lane=j+(0 if g=='warp' else NW);role=f'{g}_{j:02d}_{q+1}';normals_start=len(N)
   profiles=[geom(g,j,q,t,flat) for t in tt]
   for k,t in enumerate(tt):
    cen,W,H,A,B,ta,en,cs,sn=profiles[k];v0=un(cen-profiles[k-1][0]) if k else un(profiles[1][0]-cen);v1=un(profiles[k+1][0]-cen) if k+1<len(tt) else v0;axis=un(v0+v1)
    W=un(W-np.dot(axis,W)*axis);H=un(np.cross(W,axis));radA=A*.418*ta;radB=B*.418*ta
    pts=[];u=.008+.984*((t-lo)/(hi-lo));us.append(u)
    for i in range(ns):
     h=2*pi*i/ns+.08*math.sin(t*.39+j+q);cw,sy=math.cos(h),math.sin(h);shape=1.+.055*math.cos(3*h+.32*t+q)
     # Two softly compressed elliptic bundles: narrow toward the shared twist seam, fuller tangentially to retain material mass. Detached fibres round naturally toward the torn ends.
     rr=.412*ta;tr=(.58-.16*en)*ta
     w=A*(rr*cw*cs-tr*sy*sn);v=B*(rr*cw*sn+tr*sy*cs);dw=A*(-rr*sy*cs-tr*cw*sn);dh=B*(-rr*sy*sn+tr*cw*cs)
     pts.append(len(V));V.append((cen+W*w*shape+H*v*shape)/1000.);N.append(un(W*dh-H*dw))
    rings.append(pts)
   def tc(u,k):return (float(u),(lane+.08+.84*k)/(NW+NF))
   for k in range(len(rings)-1):
    for i in range(ns):
     z=(i+1)%ns;vv=[rings[k][i],rings[k][z],rings[k+1][z],rings[k+1][i]];uv=[tc(us[k],i/ns),tc(us[k],(i+1)/ns),tc(us[k+1],(i+1)/ns),tc(us[k+1],i/ns)]
     for ids in ((0,1,2),(0,2,3)):F.append(tuple(vv[h] for h in ids));T.append(tuple(uv[h] for h in ids))
   for k,sg in [(0,-1),(-1,1)]:
    vs=rings[k];center=len(V);V.append(np.mean([V[i] for i in vs],0));axis=un(np.mean([V[i] for i in rings[1 if k==0 else -1]],0)-np.mean([V[i] for i in rings[0 if k==0 else -2]],0));N.append(axis*sg)
    for h in range(ns):
     z=(h+1)%ns;F.append((center,vs[z],vs[h]) if sg==-1 else (center,vs[h],vs[z]));T.append([tc(.004 if k==0 else .996,.5),tc(us[k],.1+.8*h/ns),tc(us[k],.1+.8*(h+1)/ns)])
   vol=sum(np.dot(V[a],np.cross(V[b],V[c])) for a,b,c in F[start:])/6
   if vol<0:
    for ix in range(start,len(F)):F[ix]=F[ix][::-1];T[ix]=T[ix][::-1]
   roles.append((start,role,len(F)-start)); 
 V=np.array(V);N=np.array(N);F=np.array(F);T=np.array(T)
 return V,N,F,T,roles
def serialize(res,path,datum):
 V,N,F,T,roles=res;V=V.copy();V[:,1]-=datum
 # Angle-weighted smoothed normals follow the actual final curved triangle geometry. True cut faces remain independently flat.
 vs=V[F];fnall=np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0]);fnall/=np.maximum(1e-20,np.linalg.norm(fnall,axis=-1))[:,None];cap=np.zeros(len(F),dtype=bool)
 for start,_,count in roles:cap[start+count-10:start+count]=True
 smooth=np.zeros_like(V)
 for c in range(3):
  a=vs[:,(c+1)%3]-vs[:,c];b=vs[:,(c+2)%3]-vs[:,c];weight=np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),(a*b).sum(axis=1));weight[cap]=0;np.add.at(smooth,F[:,c],weight[:,None]*fnall)
 z=np.linalg.norm(smooth,axis=-1);N=np.where((z>1e-10)[:,None],smooth/np.maximum(1e-12,z[:,None]),N)
 uvs={};ns={};vt=[];vn=[];rows=[];blocks={a:(g,c) for a,g,c in roles}
 def index(arr,table,ls,prec):
  value=tuple(round(float(x),prec) for x in arr)
  if value not in table:table[value]=len(ls)+1;ls.append(value)
  return table[value]
 for k,(face,uv) in enumerate(zip(F,T)):
  if k in blocks:rows.append('# yarn '+blocks[k][0])
  vv=V[face];fn=un(np.cross(vv[1]-vv[0],vv[2]-vv[0]));n=N[face];useface=min(n@fn)<.18
  rows.append('f '+' '.join(f'{iv+1}/{index(tex,uvs,vt,6)}/{index(fn if cap[k] or np.dot(fn,norm)<.14 else norm,ns,vn,4)}' for iv,tex,norm in zip(face,uv,n)))
 out=['# Original editable closed jute warp or fill ply surfaces in metre units.','o '+path.stem]+['v '+' '.join(num(float(q),7) for q in p) for p in V]+['vt '+' '.join(num(q,6) for q in p) for p in vt]+['vn '+' '.join(num(q,4) for q in p) for p in vn]+['s 1']+rows;path.write_text('\n'.join(out)+'\n');return {'path':str(path.relative_to(D)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'triangles':len(F),'components':len(roles),'size_mm':list(np.ptp(V,axis=0)*1000),'low_y_mm':float(min(V[:,1])*1000),'high_y_mm':float(max(V[:,1])*1000)}
data=[]
for flat in [False,True]:
 parts=[]
 for g in ['warp','weft']:
  p=(D/'proof'/('Unturned_'+g+'.obj') if flat else P/'meshes'/('SM_URB_WrenJuteWebbing_003_Near_'+g+'.obj'));parts.append((build(g,flat,p),p))
 datum=min(np.min(res[0][:,1]) for res,p in parts)
 for res,p in parts:data.append(serialize(res,p,datum))
(D/'proof/source-plies.json').write_text(json.dumps(data,indent=2)+'\n');print([(i['path'],i['triangles'],i['bytes']) for i in data])
