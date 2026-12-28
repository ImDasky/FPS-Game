"""Offline local contact witnesses from actual exported source triangles. Native runtime QA is separate. A line hits a closed solid in one or more intervals; query both sides, never only overlapping bounding boxes."""
import numpy as np,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/C-CHAIR-004/meshes'
def unpack(f):
 v=[];d={};name=None
 for l in f.open():
  if l.startswith('v '):v.append(list(map(float,l.split()[1:])))
  elif l.startswith('# component '):name=l.rstrip()[12:];d[name]=[]
  elif l.startswith('f '):d[name].append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 v=np.array(v);return {k:v[np.array(vv)] for k,vv in d.items()}
def axis_hits(t,ax,p0,p1):
 side={0:[1,2],1:[0,2],2:[0,1]}[ax];a=t[:,0,:][:,side];u=t[:,1,:][:,side]-a;v=t[:,2,:][:,side]-a;d=u[:,0]*v[:,1]-u[:,1]*v[:,0];keep=np.where(np.abs(d)>1e-12)[0];a,u,v,d=a[keep],u[keep],v[keep],d[keep];q=np.array([p0,p1])-a;s=(q[:,0]*v[:,1]-q[:,1]*v[:,0])/d;z=(u[:,0]*q[:,1]-u[:,1]*q[:,0])/d;ok=(s>=-1e-8)&(z>=-1e-8)&(s+z<=1+1e-8);k=keep[ok];r=t[k,0,ax]+s[ok]*(t[k,1,ax]-t[k,0,ax])+z[ok]*(t[k,2,ax]-t[k,0,ax]);vals=np.sort(r);ret=[]
 for x in vals:
  if not ret or abs(x-ret[-1])>1e-6:ret.append(x)
 return ret
def common(a,b):return max([max(0.,min(a[j+1],b[k+1])-max(a[j],b[k])) for j in range(0,len(a)-1,2)for k in range(0,len(b)-1,2)]+[0.])
def run():
 result={}
 for lv in ['Near','Far']:
  d={}
  for p in A.glob('*_'+lv+'.obj'):d.update(unpack(p))
  rs=[]
  for side in [-1,1]:
   front=d['Tailored_wrapping_lumbar_and_shoulder_back'];shell=d['Shaped_back_external_shell'];yoke=d['Rear_shell_yoke_'+str(side)]
   for x in [.103,.11,.116]:
    for y in [.542,.548,.554,.557]:
     Sh=axis_hits(shell,2,side*x,y);Yo=axis_hits(yoke,2,side*x,y);Cl=axis_hits(front,2,side*x,y)
     rs.append({'side':side,'x_m':x,'y_m':y,'shell_yoke_overlap_mm':round(1000*common(Sh,Yo),3),'foam_yoke_overlap_mm':round(1000*common(Cl,Yo),3),'z_shell_m':Sh,'z_yoke_m':Yo})
  result[lv]=rs
 return result
if __name__=='__main__':
 r=run();out=R/'proof'/'rear-yoke-contact.json';out.write_text(json.dumps(r,indent=2)+'\n')
 for lv,records in r.items():print(lv, 'shell positively contacted',sum(v['shell_yoke_overlap_mm']>.15 for v in records),'of',len(records),'foam overlap',sum(v['foam_yoke_overlap_mm']>.15 for v in records),[(v['x_m'],v['y_m'],v['z_shell_m'],v['z_yoke_m'])for v in records[:2]])
