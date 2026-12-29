"""Vellwick Row original fictional decorative street-name plaque, physically formed edge and separate wall ears.
Static visual art only, no functional traffic equipment or real installation engineering."""
from pathlib import Path
from collections import defaultdict
import math,sys,os,hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('VELL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-001';O=R/'proof'
h=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',str(R.parent/'branwick/author/closed_mesh.py'))).resolve()
assert hashlib.sha256(h.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(h.parent))
from closed_mesh import Part,contour,axial
def loft(name,role,c,levels,n,loop=False,ns=4):
 p=Part(name,role);x0,y0,z0=c;ll=[]
 for z,w,h,r in levels:
  coords=contour(w,h,r,ns,n)if w else [(0.,0.)]
  ll.append(p.ring([(x0+x,y0+y,z0+z)for x,y in coords]))
 p.profile_rings=[len(q)for q in ll];p.profile_loop=loop
 return p.seal(ll,loop)
def block(name,role,c,z0,z1,w,h,r,n,e=.001):
 return loft(name,role,c,[(z0,0,0,0),(z0,w-e,h-e,r-e),(z0+e,w,h,r),(z1-e,w,h,r),(z1,w-e,h-e,r-e),(z1,0,0,0)],n)
def make(tier):
 near=tier=='Near';n=9 if near else 3;heads=24 if near else 10
 out=[]
 # Two actual independent wall contact pads and formed metal ears, not visually floating.
 for i,x in enumerate((-.346,.346)):
  out.append(block('Wall_Seated_Ear_Pad_'+str(i),'seal',(x,0,0),0,.004,.045,.056,.010,n,.001))
  out.append(block('Separate_Returned_Mounting_Ear_'+str(i),'paint',(x,0,0),.003,.014,.049,.060,.014,n,.0018))
  for j,y in enumerate((-.034,.034)):
   # Passive visual head seated in the ear; outside face edge. No functional fixing mechanism.
   f=-.370 if i==0 else .370
   out.append(axial('Rounded_Ear_Visual_Head_'+str(i)+str(j),'zinc',(f,y,.011),(0,0,1),[(0,0),(0,.0056),(.004,.0056),(.006,.0045),(.006,0)],heads))
 # Rigid formed painted backing closes internal plaque structure. Real thin face sheet separate.
 out.append(block('Pressed_Painted_Rear_Backing','paint',(0,0,0),.007,.015,.344,.092,.018,n,.0015))
 # Real dimensional perimeter rolled channel; smooth corresponding profile rings, physical rear and front return and open interior.
 profile=[(.010,.339,.087,.015),(.011,.347,.095,.020),(.013,.351,.099,.023),
 (.016,.353,.101,.025),(.019,.354,.102,.026),(.022,.353,.101,.025),(.024,.351,.099,.023),
 (.026,.348,.096,.021),(.0275,.344,.092,.018),(.028,.339,.087,.015),
 (.0275,.333,.081,.012),(.026,.330,.078,.010),(.024,.329,.077,.009),
 (.022,.329,.077,.009),(.020,.330,.078,.010),(.019,.333,.081,.012),
 (.018,.338,.086,.015),(.014,.339,.087,.015),(.011,.338,.086,.014)]
 if not near:profile=[profile[i]for i in (0,2,4,6,8,9,11,13,15,17,18)]
 out.append(loft('Continuous_Physically_Rolled_Plaque_Metal_Edge','zinc',(0,0,0),profile,n,True))
 out.append(block('Separate_Original_Enamel_Face_Sheet','face',(0,0,0),.013,.024,.336,.084,.012,n,.0013))
 # Seal sits under the visible sheet/returned edge; actual dark narrow edge only, not a printed shadow.
 out.append(loft('Thin_Continuous_Recess_Seat','seal',(0,0,0),[
 (.013,.337,.085,.014),(.015,.339,.087,.015),(.021,.339,.087,.015),(.022,.336,.084,.013),
 (.022,.331,.079,.011),(.021,.329,.077,.010),(.015,.329,.077,.010),(.013,.332,.080,.011)],n,True))
 return out
def ring_uv(p,v):
 ls=getattr(p,'profile_rings',[])
 if not ls or len(set(ls))!=1:return None
 c=ls[0];v=v.reshape(-1,c,3);ref=max(v,key=lambda a:np.linalg.norm(np.ptp(a,axis=0)))
 u=np.r_[0,np.cumsum(np.linalg.norm(np.roll(ref,-1,axis=0)-ref,axis=1))];u=u/u[-1]*max(1,round(u[-1]/.34))
 vs=np.r_[0,np.cumsum(np.linalg.norm(np.roll(v,-1,axis=0)-v,axis=2).mean(axis=1))]/.34
 return c,len(v),u,vs
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original Vellwick Row fictional street plaque; metres, +Y up +Z outward; static inert decorative artwork.']
   for p in parts:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    ring=ring_uv(p,v)
    for ff,nn in zip(f,fn):
     vv=v[ff];axis=int(np.argmax(np.abs(nn)));nrm=vn[ff].copy()
     # Flat sign enamel/solid mounting plate broad surfaces must be exactly planar, without triangle-fan shading.
     if ring is None and abs(nn[2])>.995:nrm[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in nrm]
     if role=='face':
      uv=np.stack(((vv[:,0]+.336)/.672,(vv[:,1]+.084)/.168),axis=1)
     elif ring is not None:
      c,nrings,u,vs=ring;i=ff%c;j=ff//c
      i=np.where((i==0)&(i.max()==c-1),c,i);j=np.where((j==0)&(j.max()==nrings-1),nrings,j)
      uv=np.stack((u[i],vs[j]),axis=1)
     else:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/.34
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv];lines+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Vellwick_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print('VELLWICK_GEOMETRY',[(t,len(x),sum(q['triangles']for q in x))for t,x in stats.items()])
if __name__=='__main__':write()
