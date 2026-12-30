"""Orchard Mews original framed neighborhood notice environment prop, passive fictional art."""
from pathlib import Path
from collections import defaultdict
import os,sys,math,hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('ORCH_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-004';O=R/'proof'
h=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',str(R.parent/'branwick/author/closed_mesh.py'))).resolve();assert hashlib.sha256(h.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(h.parent))
from closed_mesh import Part,contour,axial
def loft(name,role,c,levels,n,loop=False,ns=3):
 p=Part(name,role);x0,y0,z0=c;ll=[]
 for z,w,h,r in levels:ll.append(p.ring([(x0+x,y0+y,z0+z)for x,y in contour(w,h,r,2 if n<=2 else ns,n)]if w else [(x0,y0,z0+z)]))
 p.profile_rings=[len(q)for q in ll];p.profile_loop=loop
 return p.seal(ll,loop)
def slab(name,role,c,z0,z1,w,h,r,n,e=.0015):
 return loft(name,role,c,[(z0,0,0,0),(z0,w-e,h-e,r-e),(z0+e,w,h,r),(z1-e,w,h,r),(z1,w-e,h-e,r-e),(z1,0,0,0)],n)
def hood():
 p=Part('Sloped_Separate_Rain_Hood_Sheet','paint');yz=[(.186,.022),(.189,.024),(.176,.079),(.172,.079)]
 rings=[p.ring([(x,y,z)for y,z in yz])for x in [-.279,.279]]
 return p.seal([[p.vtx((-.279,.18075,.051))]]+rings+[[p.vtx((.279,.18075,.051))]])
def make(tier):
 near=tier=='Near';n=6 if near else 2;k=20 if near else 10
 out=[]
 for i,x in enumerate((-.178,.178)):
  out += [slab('Wall_Contact_Pad_'+str(i),'seal',(x,0,0),0,.004,.044,.119,.010,n,.001),
   slab('Independent_Back_Mount_'+str(i),'paint',(x,0,0),.003,.022,.046,.122,.012,n,.002)]
  for j,y in enumerate((-.095,.095)):out.append(axial('Passive_Back_Mount_Head_'+str(i)+str(j),'zinc',(x,y,.019),(0,0,1),[(0,0),(0,.006),(.004,.006),(.006,.0048),(.006,0)],k))
 out.append(slab('Opaque_Formed_Rear_Casing','paint',(0,0,0),.018,.029,.261,.177,.013,n,.002))
 profile=[(.022,.252,.168,.012),(.024,.264,.180,.015),(.029,.270,.186,.019),(.035,.271,.187,.020),(.043,.270,.186,.019),(.049,.266,.182,.016),(.051,.260,.176,.014),(.049,.250,.166,.011),(.045,.248,.164,.009),(.039,.249,.165,.010),(.032,.253,.169,.012),(.027,.253,.169,.012)]
 if not near:profile=[profile[i]for i in (0,1,2,4,6,7,8,10,11)]
 out.append(loft('Physical_Closed_Extruded_Weather_Frame','paint',(0,0,0),profile,n,True))
 out.append(loft('Actual_Separate_Inset_Perimeter_Seal','seal',(0,0,0),[(.025,.252,.168,.012),(.028,.258,.174,.014),(.036,.258,.174,.014),(.039,.252,.168,.012),(.039,.244,.160,.010),(.036,.243,.159,.009),(.026,.244,.160,.010)],n,True))
 out.append(slab('Opaque_Separate_Notice_Board_Insert','face',(0,0,0),.026,.038,.254,.170,.010,n,.0015))
 out.append(hood())
 out.append(axial('Rounded_Forward_Rain_Hem','paint',(0,.174,.078),(1,0,0),[(-.280,0),(-.278,.0024),(-.274,.0031),(.274,.0031),(.278,.0024),(.280,0)],16 if near else 8))
 # Separate thin rigid laminated paper notice card inserts plus real tiny passive retaining clips.
 for i,x in enumerate((-.123,.123)):
  out.append(slab('Laminated_Paper_Notice_'+str(i),'notice',(x,-.038,0),.0365,.0415,.108,.097,.003,n,.0008))
  for j,xx in enumerate((x-.073,x+.073)):out.append(slab('Separate_Notice_Clip_'+str(i)+str(j),'zinc',(xx,-.130,0),.037,.046,.013,.009,.002,n,.001))
 return out
def write():
 (A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Orchard Mews original fictional notice board native mesh. Y up, metres, +Z front.']
   for p in parts:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    ring=getattr(p,'profile_loop',False);ls=getattr(p,'profile_rings',[])
    for ff,nn in zip(f,fn):
     vv=v[ff];axis=int(np.argmax(np.abs(nn)));nr=vn[ff].copy()
     if not ring and abs(nn[2])>.995:nr[:]=nn
     if p.name=='Sloped_Separate_Rain_Hood_Sheet':nr[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in nr]
     if role=='face':uv=(vv[:,:2]+[.254,.170])/[.508,.340]
     elif role=='notice':
      i=int(p.name[-1]);xc=(-.123,.123)[i];uv=np.stack(((vv[:,0]-xc+.108)/.216*.5+i*.5,(vv[:,1]+.038+.097)/.194),axis=1)
     elif role=='paint':
      # All real frame/hood/backing surfaces share physical, nontrivial weather-location UV in local elevation.
      uv=np.stack((vv[:,0]/.560+.5,(vv[:,1]+.187)/.400),axis=1)
      if axis==0:uv[:,0]=vv[:,2]/.34+.15
      elif axis==1:uv[:,1]=vv[:,2]/.34+(.73 if nn[1]>0 else .05)
     elif ring and len(set(ls))==1:
      c=ls[0];j=ff//c;i=ff%c;v2=v.reshape(-1,c,3);rr=max(v2,key=lambda a:np.linalg.norm(np.ptp(a,axis=0)));u=np.r_[0,np.cumsum(np.linalg.norm(np.roll(rr,-1,axis=0)-rr,axis=1))]/.34;vs=np.r_[0,np.cumsum(np.linalg.norm(np.roll(v2,-1,axis=0)-v2,axis=2).mean(axis=1))]/.34;i=np.where((i==0)&(i.max()==c-1),c,i);j=np.where((j==0)&(j.max()==len(ls)-1),len(ls),j);uv=np.stack((u[i],vs[j]),axis=1)
     else:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/.34
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv];lines+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Orchard_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print('ORCHARD_GEOMETRY',[(t,len(x),sum(q['triangles']for q in x))for t,x in stats.items()])
if __name__=='__main__':write()
