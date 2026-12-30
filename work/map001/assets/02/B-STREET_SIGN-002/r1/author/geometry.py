"""Original Canal Walk fictional pedestrian district marker. Single-post inert environment art, not real traffic/structural equipment."""
from pathlib import Path
from collections import defaultdict
import math,os,sys,hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('CANAL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-002';O=R/'proof'
h=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',str(R.parent/'branwick/author/closed_mesh.py'))).resolve();assert hashlib.sha256(h.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(h.parent))
from closed_mesh import Part,contour,axial
CENTER_Y=1.49
def loft(name,role,c,profile,n,loop=False,axis='y',ns=3):
 p=Part(name,role);x0,y0,z0=c;rr=[]
 for d,w,h,r in profile:
  uv=contour(w,h,r,ns,n)if w else [(0.,0.)]
  if axis=='y':pts=[(x0+x,y0+d,z0+y)for x,y in uv]
  elif axis=='z':pts=[(x0+x,y0+y,z0+d)for x,y in uv]
  else:pts=[(x0+d,y0+y,z0+x)for x,y in uv]
  rr.append(p.ring(pts))
 p.profile_rings=[len(q)for q in rr];p.profile_loop=loop
 return p.seal(rr,loop)
def block(name,role,c,a,b,w,h,r,n,e=.0015,axis='y'):
 return loft(name,role,c,[(a,0,0,0),(a,w-e,h-e,r-e),(a+e,w,h,r),(b-e,w,h,r),(b,w-e,h-e,r-e),(b,0,0,0)],n,axis=axis)
def make(t):
 near=t=='Near';n=8 if near else 3;hn=24 if near else 10
 p=[]
 p.append(block('Grade_Seated_Cast_Base_Flange','cast',(0,0,0),0,.027,.117,.109,.023,n,.004))
 # Actual separate four cap details seat peninsular base, decorative only.
 for i,x in enumerate((-.082,.082)):
  for j,z in enumerate((-.073,.073)):
   p.append(axial('Base_Passive_Captive_Head_'+str(i)+str(j),'zinc',(x,.023,z),(0,1,0),[(0,0),(0,.009),(.003,.009),(.006,.007),(.006,0)],hn))
 # Closed solid post with actual rounded square section; no mechanical/electrical internals.
 p.append(loft('Rounded_Square_Single_Post','cast',(0,0,0),[
   (.019,0,0,0),(.019,.032,.031,.007),(.025,.035,.034,.009),(.070,.035,.034,.009),
   (1.857,.035,.034,.009),(1.910,.035,.034,.009),(1.916,.032,.031,.007),(1.916,0,0,0)],n))
 p.append(loft('Separate_Rounded_Base_Sleeve','cast',(0,0,0),[
   (.020,.052,.051,.017),(.025,.057,.055,.018),(.034,.057,.055,.018),(.101,.056,.054,.017),
   (.127,.049,.048,.014),(.133,.044,.043,.012),(.133,.033,.032,.008),(.129,.031,.030,.007),
   (.039,.031,.030,.007),(.024,.033,.032,.008)],n,True))
 p.append(loft('Separate_Formed_Top_Cap','zinc',(0,0,0),[
   (1.900,0,0,0),(1.900,.036,.035,.009),(1.904,.039,.038,.010),
   (1.912,.039,.038,.010),(1.922,.037,.036,.009),(1.927,.031,.030,.008),(1.927,0,0,0)],n))
 # Two true collar throats wrap the actual post. Independent forward seat tabs support the plaque backing.
 for i,y in enumerate((1.32,1.66)):
  p.append(loft('Rounded_Mount_Collar_'+str(i),'zinc',(0,y,0),[
   (-.019,.042,.041,.013),(-.016,.047,.046,.014),(.016,.047,.046,.014),(.019,.043,.042,.012),
   (.019,.034,.033,.008),(.015,.032,.031,.007),(-.015,.032,.031,.007),(-.019,.034,.033,.008)],n,True))
  p.append(block('Independent_Forward_Plaque_Seat_'+str(i),'cast',(0,y,0),.036,.056,.074,.022,.008,n,.0018,axis='z'))
  for j,x in enumerate((-.038,.038)):
   p.append(axial('Collar_Visual_Round_Head_'+str(i)+str(j),'zinc',(x,y,-.043),(0,0,-1),[(0,0),(0,.0058),(.003,.0058),(.0048,.0047),(.0048,0)],hn))
 # Thin true dimensional sign housing, backing, original graphic plate and real returned overlay.
 C=(0,CENTER_Y,0)
 p.append(block('Pressed_Rear_Sign_Backing','cast',C,.051,.060,.207,.322,.020,n,.002,axis='z'))
 profile=[(.054,.204,.319,.017),(.056,.209,.324,.020),(.059,.211,.326,.022),(.062,.212,.327,.023),
 (.066,.212,.327,.023),(.069,.210,.325,.021),(.071,.208,.323,.019),(.072,.205,.320,.017),
 (.072,.199,.314,.014),(.071,.196,.311,.012),(.069,.195,.310,.011),(.065,.195,.310,.011),
 (.063,.197,.312,.012),(.061,.202,.317,.016),(.057,.204,.319,.017),(.055,.203,.318,.016)]
 if not near:profile=[profile[i]for i in (0,2,4,6,7,9,11,13,15)]
 p.append(loft('Continuous_Thin_Returned_Plaque_Edge','zinc',C,profile,n,True,axis='z'))
 p.append(loft('Inset_Continuous_Dark_Face_Seat','seal',C,[
 (.056,.204,.319,.018),(.058,.205,.320,.018),(.065,.205,.320,.018),(.066,.202,.317,.016),
 (.066,.197,.312,.012),(.064,.195,.310,.011),(.057,.195,.310,.011),(.056,.198,.313,.013)],n,True,axis='z'))
 p.append(block('Original_Fictional_Directional_Enamel_Plate','face',C,.057,.068,.203,.318,.016,n,.0015,axis='z'))
 return p
def ring_uv(p,v):
 ls=getattr(p,'profile_rings',[]);non=[n for n in ls if n>1]
 if not non or len(set(non))!=1:return None
 cols=non[0];st=np.r_[0,np.cumsum(ls)];rings=[v[st[i]:st[i+1]]for i in range(len(ls))]
 ref=max((q for q in rings if len(q)>1),key=lambda q:np.linalg.norm(np.ptp(q,axis=0)))
 u=np.r_[0,np.cumsum(np.linalg.norm(np.roll(ref,-1,axis=0)-ref,axis=1))];u=u/u[-1]*max(1,round(u[-1]/.32))
 vs=[0.]
 for a,b in zip(rings,rings[1:]):
  if len(a)==1:a=np.repeat(a,cols,axis=0)
  if len(b)==1:b=np.repeat(b,cols,axis=0)
  vs.append(vs[-1]+np.linalg.norm(a-b,axis=1).mean())
 if p.profile_loop:vs.append(vs[-1]+np.linalg.norm(rings[-1]-rings[0],axis=1).mean())
 return cols,st,rings,u,np.array(vs)/.32
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for part in make(tier):groups[part.role].append(part)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original fictional Canal Walk civic marker, metric Y-up +Z face, static inert art.']
   for p in parts:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(x)for x in v]
    ring=ring_uv(p,v)if getattr(p,'profile_loop',False)or p.name in ('Rounded_Square_Single_Post','Separate_Formed_Top_Cap')else None
    for ff,nn in zip(f,fn):
     vv=v[ff];axis=int(np.argmax(np.abs(nn)));norm=vn[ff].copy()
     # Main flat enamel face and thin backing face must have true planar normal (not a triangulation gradient).
     if abs(nn[2])>.995 and p.name in ('Pressed_Rear_Sign_Backing','Original_Fictional_Directional_Enamel_Plate','Independent_Forward_Plaque_Seat_0','Independent_Forward_Plaque_Seat_1'):norm[:]=nn
     if abs(nn[1])>.995 and p.name=='Grade_Seated_Cast_Base_Flange':norm[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(x)for x in norm]
     if role=='face':uv=np.stack(((vv[:,0]+.203)/.406,(vv[:,1]-CENTER_Y+.318)/.636),axis=1)
     elif ring is not None:
      cols,st,rings,u,vs=ring;j=np.searchsorted(st,ff,side='right')-1;i=ff-st[j]
      i=np.where((i==0)&(i.max()==cols-1)&np.array([len(rings[k])>1 for k in j]),cols,i)
      if p.profile_loop:j=np.where((j==0)&(j.max()==len(rings)-1),len(rings),j)
      uu=u[i].copy();poles=np.array([len(rings[k%len(rings)])==1 for k in j])
      if np.any(poles):uu[poles]=uu[~poles].mean()
      uv=np.stack((uu,vs[j]),axis=1)
     else:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/.32
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv];lines+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_CanalWalk_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print('CANALWALK_GEOMETRY',[(t,len(x),sum(q['triangles']for q in x))for t,x in stats.items()])
if __name__=='__main__':write()
