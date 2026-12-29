"""Brookmere Lane: purely decorative static original wall-mounted environment art.
Metric Y-up/front +Z; no functional lamp or electrical construction design."""
from pathlib import Path
import sys,os,hashlib,math,json
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-STREETLIGHT-003';O=R/'proof'
# Use the exact existing project mesh utility by reference, not duplicate source collection.
helper=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',str(R.parent/'branwick/author/closed_mesh.py'))).resolve()
assert hashlib.sha256(helper.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(helper.parent))
from closed_mesh import Part,contour,axial
def loft(name,role,c,levels,n,loop=False,ns=3,axis='y'):
 p=Part(name,role);x0,y0,z0=c;rings=[]
 for a,w,d,r in levels:
  coords=contour(w,d,r,ns,n)if w else [(0.,0.)]
  if axis=='y':q=[(x0+x,y0+a,z0+z)for x,z in coords]
  elif axis=='z':q=[(x0+x,y0+z,z0+a)for x,z in coords]
  else:q=[(x0+a,y0+z,z0+x)for x,z in coords]
  rings.append(p.ring(q))
 p.profile_rings=[len(x)for x in rings];p.profile_loop=loop
 return p.seal(rings,loop)
def rounded(name,role,c,a0,a1,w,d,r,n,e=.002,axis='y'):
 return loft(name,role,c,[(a0,0,0,0),(a0,w-e,d-e,r-e),(a0+e,w,d,r),(a1-e,w,d,r),(a1,w-e,d-e,r-e),(a1,0,0,0)],n,axis=axis)
def arm(name,role,n):
 p=Part(name,role)
 # Closed swept cast shape; variable radius/center over only visual dimensions.
 rows=[(.008,.015,0,0,0),(.008,.015,.052,.061,.012),(.013,.018,.058,.067,.016),(.023,.022,.056,.063,.016),
 (.047,.031,.049,.052,.015),(.076,.047,.046,.044,.014),(.102,.066,.046,.036,.014),(.123,.083,.048,.032,.013),
 (.143,.094,.057,.034,.013),(.162,.102,.061,.036,.013),(.176,.105,.059,.033,.011),(.176,.105,0,0,0)]
 if n<5:rows=[rows[i]for i in (0,1,2,4,6,8,10,11)]
 rings=[p.ring([(x,y+c,z)for x,y in contour(w,h,r,2,n)])if w else [p.vtx((0,c,z))]for z,c,w,h,r in rows]
 p.profile_rings=[len(x)for x in rings];p.profile_loop=False
 return p.seal(rings)
def make(tier):
 near=tier=='Near';n=8 if near else 3;cap=24 if near else 10;out=[]
 # Full physically seated wall back plate, local z=0 boundary, captive cap heads are passive visual details.
 out.append(rounded('Seated_Rear_Wall_Seal','seal',(0,0,0),0,.004,.069,.109,.014,n,.0015,axis='z'))
 out.append(rounded('Beveled_Cast_Wall_Plate','cast',(0,0,0),.003,.017,.073,.114,.016,n,.003,axis='z'))
 for i,x in enumerate((-.047,.047)):
  for j,y in enumerate((-.077,.077)):
   out.append(axial('Rounded_Plate_Head_'+str(i)+str(j),'zinc',(x,y,.015),(0,0,1),[(0,0),(0,.0055),(.003,.0055),(.0046,.0043),(.0046,0)],cap))
 out.append(arm('Swept_Cast_Arm','cast',n))
 # Discrete raised collar at rear of hood. Closed formed band, open center around the arm.
 out.append(loft('Arm_Returned_Collar','zinc',(0,.096,0),[
 (.128,.064,.039,.016),(.131,.068,.044,.017),(.140,.068,.044,.017),(.143,.064,.039,.015),
 (.143,.054,.028,.010),(.139,.052,.027,.010),(.131,.052,.027,.010),(.128,.055,.030,.011)],n,True,axis='z'))
 # Actual closed cast roof skirt with smoothly contoured outer crown and true returned underside.
 # Rounded rectangular shape; through profile top and inner surface preserved rather than capping the open lens region.
 C=(0,0,.288)
 outer=[(.211,0,0,0),(.211,.016,.018,.011),(.209,.044,.039,.023),(.204,.076,.068,.034),
  (.196,.109,.096,.043),(.185,.139,.121,.049),(.173,.160,.137,.052),(.161,.170,.146,.050),
  (.149,.175,.151,.048),(.132,.177,.153,.047),(.102,.178,.154,.047),(.077,.178,.154,.047),
  (.059,.177,.153,.046),(.048,.175,.151,.044),(.042,.171,.147,.041),(.040,.166,.142,.038)]
 inner=[(.040,.151,.127,.034),(.045,.148,.124,.033),(.057,.148,.124,.033),(.077,.149,.125,.034),
  (.122,.150,.126,.036),(.151,.145,.122,.037),(.172,.123,.106,.036),(.190,.073,.063,.027),(.196,.025,.024,.014),(.197,0,0,0)]
 if not near:
  outer=[outer[i]for i in (0,2,4,6,8,10,12,14,15)]
  inner=[inner[i]for i in (0,1,3,4,5,7,9)]
 out.append(loft('Cast_Roof_With_Real_Recess','cast',C,outer+inner,n))
 # Inset satin return, with a real gasket channel and visible mechanically separate optical volume.
 out.append(loft('Return_Bezel','zinc',C,[
  (.044,.151,.127,.034),(.049,.154,.130,.036),(.057,.154,.130,.036),(.063,.151,.127,.034),
  (.063,.139,.115,.030),(.060,.136,.112,.029),(.049,.136,.112,.029),(.044,.139,.115,.030)],n,True))
 out.append(loft('Inset_Dark_Seat_Ring','seal',C,[
  (.052,.137,.113,.030),(.057,.141,.117,.032),(.066,.141,.117,.032),(.069,.138,.114,.030),
  (.069,.129,.105,.026),(.065,.127,.103,.025),(.056,.127,.103,.025),(.052,.130,.106,.027)],n,True))
 # Solid opaque frosted fixed insert; gentle formed bulge and a true recessed 8mm edge, no transparent or functioning optics.
 lens=[(.048,0,0,0),(.048,.035,.030,.016),(.049,.072,.057,.023),(.052,.108,.088,.027),
       (.056,.129,.108,.030),(.061,.137,.114,.031),(.067,.137,.114,.031),(.074,.134,.111,.029),
       (.078,.130,.107,.027),(.078,0,0,0)]
 if not near:lens=[lens[i]for i in (0,2,4,5,7,8,9)]
 out.append(loft('Opaque_Frosted_Fixed_Insert','opal',C,lens,n))
 # Four small captive cosmetic button shapes sit in the actual returned metal surround, not in the lens.
 for i,x in enumerate((-.103,.103)):
  for j,z in enumerate((.171,.405)):
   out.append(axial('Bezel_Captive_Round_'+str(i)+str(j),'zinc',(x,.048,z),(0,-1,0),[(0,0),(0,.0038),(.003,.0038),(.004,.003),(.004,0)],cap))
 return out
def ring_uv(p,v):
 # Actual parameterization on the manufacturing profile; normals at physical profile stations continuous.
 ls=getattr(p,'profile_rings',[]);non=[k for k in ls if k>1]
 if not non or len(set(non))!=1:return None
 cols=non[0];start=np.r_[0,np.cumsum(ls)];rings=[v[start[k]:start[k+1]] for k in range(len(ls))]
 # UV u along representative widest perimeter, v cumulative actual profile arc length.
 ref=max((q for q in rings if len(q)>1),key=lambda q:np.linalg.norm(np.ptp(q,axis=0)))
 dl=np.linalg.norm(np.roll(ref,-1,axis=0)-ref,axis=1);u=np.r_[0,np.cumsum(dl)];width=max(1,round(u[-1]/.32))
 vs=[0.]
 for a,b in zip(rings,rings[1:]):
  if len(a)==1:a=np.repeat(a,cols,axis=0)
  if len(b)==1:b=np.repeat(b,cols,axis=0)
  vs.append(vs[-1]+np.linalg.norm(a-b,axis=1).mean())
 if p.profile_loop:
  a,b=rings[-1],rings[0];vs.append(vs[-1]+np.linalg.norm(a-b,axis=1).mean())
 return cols,start,rings,u/u[-1]*width,np.array(vs)/.32
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;out=['# Original Brookmere Lane wall fixture; metres, +Y up, front +Z; static game art']
   for p in parts:
    v,f,fn,vn,meta=p.compute();stats[tier].append(meta);out.append('o '+p.name);out+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    ring=ring_uv(p,v)if p.name in ('Cast_Roof_With_Real_Recess','Return_Bezel','Inset_Dark_Seat_Ring','Arm_Returned_Collar','Swept_Cast_Arm','Opaque_Frosted_Fixed_Insert')else None
    for ff,nn in zip(f,fn):
     vv=v[ff];axis=int(np.argmax(np.abs(nn)));norm=vn[ff].copy()
     if ring is None and abs(nn[axis])>.995:norm[:]=nn
     out+=['vn %.7f %.7f %.7f'%tuple(q)for q in norm]
     if ring is not None:
      cols,start,rings,u,vs=ring;j=np.searchsorted(start,ff,side='right')-1;i=ff-start[j]
      i=np.where((i==0)&(i.max()==cols-1)&np.array([len(rings[k])>1 for k in j]),cols,i)
      if p.profile_loop:j=np.where((j==0)&(j.max()==len(rings)-1),len(rings),j)
      # At a central pole, choose the mean U of the adjacent actual ring face.
      uu=u[i].copy()
      poles=np.array([len(rings[k%len(rings)])==1 for k in j])
      if np.any(poles):uu[poles]=uu[~poles].mean()
      uv=np.stack((uu,vs[j]),axis=1)
     else:
      uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/.32
     out+=['vt %.6f %.6f'%tuple(q)for q in uv]
     out+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Brookmere_{role}_{tier}.obj').write_text('\n'.join(out)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print('BROOKMERE_GEOMETRY',[(t,len(x),sum(p['triangles']for p in x))for t,x in stats.items()])
if __name__=='__main__':write()
