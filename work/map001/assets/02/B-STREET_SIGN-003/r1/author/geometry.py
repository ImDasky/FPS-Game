"""Meregate round fictional civic district emblem. Original passive decorative environment art."""
from pathlib import Path
from collections import defaultdict
import os,sys,math,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('MERE_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-003';O=R/'proof'
h=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',str(R.parent/'branwick/author/closed_mesh.py'))).resolve()
assert hashlib.sha256(h.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(h.parent))
from closed_mesh import Part,contour,axial
def slab(name,role,c,z0,z1,w,h,r,n,e=.002):
 p=Part(name,role);x,y=c;ll=[]
 for z,ww,hh,rr in [(z0,0,0,0),(z0,w-e,h-e,r-e),(z0+e,w,h,r),(z1-e,w,h,r),(z1,w-e,h-e,r-e),(z1,0,0,0)]:
  ll.append(p.ring([(x+a,y+b,z)for a,b in contour(ww,hh,rr,3,n)]if ww else [(x,y,z)]))
 return p.seal(ll)
def disk(name,role,z0,z1,r,n,e=.002):
 return axial(name,role,(0,0,0),(0,0,1),[(z0,0),(z0,r-e),(z0+e,r),(z1-e,r),(z1,r-e),(z1,0)],n)
def ring(name,role,profile,n):
 p=axial(name,role,(0,0,0),(0,0,1),profile,n,True);p.profile_ring=n;p.profile=profile;return p
def wave(name,y0,near):
 # Shallow, physically raised enamel-coated civic water strokes; smooth swept oval section.
 p=Part(name,'emblem');n=24 if near else 12;s=12 if near else 8;ll=[]
 for i in range(n+1):
  u=i/n;x=.095*(2*u-1);y=y0+.009*math.sin(2*math.pi*u);d=.009*math.pi/.095*math.cos(2*math.pi*u);v=np.array([-d,1,0]);v/=np.linalg.norm(v);rad=min(1.,.39+min(i,n-i)*.36)
  ll.append(p.ring([np.array([x,y,.0485])+v*(.009*rad*math.cos(2*math.pi*j/s))+np.array([0,0,.0044*rad*math.sin(2*math.pi*j/s)])for j in range(s)]))
 return p.seal([[p.vtx((-.0955,y0,.0485))]]+ll+[[p.vtx((.0955,y0,.0485))]])
def make(tier):
 near=tier=='Near';n=80 if near else 40;q=6 if near else 3;k=20 if near else 10
 out=[slab('Wall_Contact_Pad','seal',(0,0),0,.004,.071,.136,.018,q,.0015),
      slab('Independent_Cast_Wall_Mount','paint',(0,0),.002,.014,.074,.139,.020,q,.002)]
 for i,y in enumerate((-.101,.101)):
  out.append(slab('Separate_Standoff_Block_'+str(i),'paint',(0,y),.011,.032,.044,.026,.008,q,.002))
  for j,x in enumerate((-.046,.046)):
   out.append(axial('Passive_Head_'+str(i)+str(j),'zinc',(x,y,.011),(0,0,1),[(0,0),(0,.008),(.003,.008),(.005,.006),(.005,0)],k))
 out.append(disk('Circular_Pressed_Backplate','paint',.029,.040,.221,n))
 out.append(ring('Continuous_Cast_Bevelled_Perimeter','zinc',[(.035,.215),(.034,.224),(.036,.230),(.040,.233),(.047,.234),(.055,.232),(.060,.227),(.062,.221),(.060,.215),(.057,.212),(.052,.211),(.047,.213),(.043,.216),(.040,.217)],n))
 out.append(ring('Physically_Recessed_Perimeter_Gasket','seal',[(.037,.212),(.038,.221),(.044,.221),(.047,.218),(.047,.207),(.045,.205),(.039,.207)],n))
 out.append(disk('Separate_Circular_Enamel_Disk','face',.038,.048,.217,n))
 for i,y in enumerate((-.036,0,.036)):out.append(wave('Sculpted_Enamel_Water_Stroke_'+str(i),y,near))
 return out
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original Meregate fictional civic emblem plaque; metric Y-up outward +Z.']
   for p in parts:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    for ff,nn in zip(f,fn):
     vv=v[ff];axis=np.argmax(np.abs(nn));nr=vn[ff].copy()
     if not hasattr(p,'profile_ring') and abs(nn[2])>.995:nr[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in nr]
     if role=='face':uv=(vv[:,:2]+.217)/.434
     elif hasattr(p,'profile_ring'):
      n=p.profile_ring;u=ff%n/n*4;u=np.where((u==0)&(u.max()>3),4,u)
      a=np.asarray(p.profile);vs=np.r_[0,np.cumsum(np.linalg.norm(np.roll(a,-1,axis=0)-a,axis=1))]/.28;j=ff//n;j=np.where((j==0)&(j.max()==len(a)-1),len(a),j);uv=np.stack((u,vs[j]),axis=1)
     else:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/.28
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv];lines+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Meregate_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print('MEREGATE_GEOMETRY',[(t,len(x),sum(q['triangles']for q in x))for t,x in stats.items()])
if __name__=='__main__':write()
