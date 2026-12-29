"""Independent emitted GLB triangles only: compare 6 real hewn stone seam recess profiles through the whole taper to original actual adjacent hewn stone top, not a planned grade or screenshot."""
import numpy as np,json,struct,sys
from pathlib import Path
def read(f):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:]
 def get(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];d={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4'}[a['componentType']],a['count']*d,v['byteOffset']).reshape(-1,d)
 m=next(m for m in j['meshes']if m['name']=='HewnCurb')
 return [get(p['attributes']['POSITION'])[get(p['indices']).reshape(-1,3)]for p in m['primitives']]
def make_rays(t):
 a,b=(t[:,1]-t[:,0])[:,[0,2]],(t[:,2]-t[:,0])[:,[0,2]];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];good=abs(det)>1.e-10;t,a,b,det=t[good].astype(float),a[good].astype(float),b[good].astype(float),det[good].astype(float)
 def hit(p):
  v=p-t[:,0,[0,2]];u=(v[:,0]*b[:,1]-v[:,1]*b[:,0])/det;w=(a[:,0]*v[:,1]-a[:,1]*v[:,0])/det;g=(u>=-1.e-6)&(w>=-1.e-6)&(u+w<=1.000001)
  r=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+w*(t[:,2,1]-t[:,0,1]);return max(r[g]) if g.any()else np.nan
 return hit
P=np.array([[4.,8.],[4.,6.],[6.,4.],[8.,4.]]);D=np.diff(P,axis=0);L=np.linalg.norm(D,axis=1);S=np.r_[0,np.cumsum(L)];M=np.array([[1,0],[1,np.sqrt(2)-1],[np.sqrt(2)-1,1],[0,1]])
def xz(q,s):
 k=np.searchsorted(S[1:-1],s,side='right');f=(s-S[k])/L[k];return P[k]+f*D[k]+q*((1-f)*M[k]+f*M[k+1])
r=Path(sys.argv[1]);out=Path(sys.argv[2]);result={}
seams=np.r_[1.,2.,2+np.sqrt(8)/3,2+2*np.sqrt(8)/3,S[2],S[2]+1.]
for T in ['Near','Far']:
 st,mr=map(make_rays,read(r/'production'/f'HenshawCorner-{T}.glb'));rows=[]
 for s in seams:
  for q in [.001,.004,.008,.012,.018,.026,.045,.075,.12,.17,.19]:
   actual=mr(xz(q,s+.00025));l=st(xz(q,s-.013));h=st(xz(q,s+.013));assert np.isfinite([actual,l,h]).all(),(s,q)
   rel=float(actual-min(l,h));rows.append({'q':q,'s':float(s),'highest_mortar_rel_lower_neighbour_m':rel,'measured_mortar_top':float(actual),'measured_lower_edge_top':float(min(l,h))})
 vals=np.asarray([v['highest_mortar_rel_lower_neighbour_m']for v in rows]);result[T]={'actual_seam_ray_pairs':len(rows),'minimum_mortar_offset_m':float(vals.min()),'maximum_raised_mortar_m':float(vals.max()),'mortar_above_lower_stone_by_2mm_or_more':int(np.sum(vals>.002)),'rows':rows}
out.write_text(json.dumps(result,indent=2)+'\n');print({t:{k:v for k,v in d.items()if k!='rows'}for t,d in result.items()})
