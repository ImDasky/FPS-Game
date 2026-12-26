from pathlib import Path
import json,collections,numpy as np
from scipy.spatial import cKDTree
E=Path(__file__).resolve().parents[1]/'evidence'
def go(points,ind,tol):
 pts,inv=np.unique(points,axis=0,return_inverse=True);tree=cKDTree(pts);pairs=tree.query_pairs(tol,output_type='ndarray');op=np.arange(len(pts))
 def root(i):
  while i!=op[i]:op[i]=op[op[i]];i=op[i]
  return i
 for a,b in pairs:
  i,j=root(a),root(b)
  if i!=j:op[max(i,j)]=min(i,j)
 groups=np.array([root(i) for i in range(len(pts))]);ix=groups[inv[ind]];deg=(ix[:,0]==ix[:,1])|(ix[:,1]==ix[:,2])|(ix[:,0]==ix[:,2]);i0=ix[~deg]
 ed=np.vstack([np.sort(i0[:,[0,1]],1),np.sort(i0[:,[1,2]],1),np.sort(i0[:,[2,0]],1)]);keys,ct=np.unique(ed,axis=0,return_counts=True);odd=keys[ct==1];over=keys[ct>2];tri_area=np.linalg.norm(np.cross(points[ind[:,1]]-points[ind[:,0]],points[ind[:,2]]-points[ind[:,0]]),axis=1)
 obs=[]
 for a,b in odd[:20]:
  v,w=pts[a],pts[b];mid=(v+w)/2;v2=w-v;l=np.linalg.norm(v2);sub=tree.query_ball_point(mid,l*.50001+tol);p=pts[sub];t=((p-v)@v2)/max(1e-28,l*l);dd=np.linalg.norm(p-(v+t[:,None]*v2),axis=1);inside=(t>tol/l)&(t<1-tol/l)&(dd<tol*1.4);obs.append({'pos':[v.tolist(),w.tolist()],'length_mm':l*1000,'inside_vertex':p[inside][:5].tolist()})
 return {'tol_um':tol*1e6,'unique_sources':len(pts),'weld_pairs':len(pairs),'collapsed_triangles':int(deg.sum()),'physical_min_triangle_m2':float(tri_area.min()/2),'single':len(odd),'over':len(over),'examples':obs}
if __name__=='__main__':
 out={}
 for tier in ['Near','Far']:
  st=json.loads((E/(tier+'-native.json')).read_text())[2];v=np.asarray(st['p']);ix=np.asarray(st['i']).reshape(-1,3);out[tier]=[]
  for eps in [1e-8,1e-7,3e-7,7e-7,1.2e-6,2e-6,4e-6,1e-5]:
   z=go(v,ix,eps);out[tier].append(z);print(tier,z['tol_um'],z['collapsed_triangles'],z['single'],z['over'])
 (E/'actual-weld-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n')
