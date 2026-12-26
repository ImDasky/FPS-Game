"""Verify actual packed OBJ triangles: directions, signed volumes of each welded component, real UV area and file identity."""
import numpy as np
from pathlib import Path
from hashlib import sha256
import json,sys
from collections import Counter
root,output=map(Path,sys.argv[1:3]);res=[];badn=0
for f in sorted(root.glob('*.obj')):
 vv=[];uu=[];nn=[];tt=[]
 for l in f.open():
  a=l.split()
  if a[0]=='v':vv.append(list(map(float,a[1:])))
  if a[0]=='vt':uu.append(list(map(float,a[1:])))
  if a[0]=='vn':nn.append(list(map(float,a[1:])))
  if a[0]=='f':tt.append([[int(x)-1 for x in q.split('/')] for q in a[1:]])
 T=np.array(tt);V=np.array(vv);I=T[:,:,0];p=V[I];q=np.array(uu)[T[:,:,1]];n=np.array(nn)[T[:,:,2]];a,b,c=p.transpose(1,0,2);cr=np.cross(b-a,c-a);norm=np.linalg.norm(cr,axis=1);u=q[:,1]-q[:,0];v=q[:,2]-q[:,0];ua=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]);unit=cr/np.maximum(norm,1e-29)[:,None]
 e=Counter((i,j) for row in I for i,j in zip(row,np.roll(row,-1)));edgefail=sum(cnt!=1 or e[(j,i)]!=1 for (i,j),cnt in e.items())
 parent=np.arange(len(V))
 def get(a):
  while parent[a]!=a:a=parent[a]
  return a
 for i,j in e:
  aa,bb=get(i),get(j);parent[bb]=aa
 comp=np.array([get(t[0]) for t in I]);signed=(a*np.cross(b,c)).sum(axis=1)/6
 sv=[signed[comp==i].sum() for i in np.unique(comp)];mn=float(np.einsum('ij,ikj->ik',unit,n).min())
 rec={'mesh':f.name,'bytes':f.stat().st_size,'sha256':sha256(f.read_bytes()).hexdigest(),'tris':len(tt),'shells':len(sv),'slo_min_signed_m3':min(sv),'min_geometric_corner_normal_dot':mn,'min_2area_m2':float(norm.min()),'edge_fail':int(edgefail),'UV0_collapsed_tris':int((ua<1e-12).sum()),'negative_volume_components':int(np.sum(np.array(sv)<=0))};res.append(rec)
 if rec['UV0_collapsed_tris'] or edgefail or rec['negative_volume_components'] or mn<.94:badn+=1
output.write_text(json.dumps({'meshes':res,'bad_meshes':badn,'test':'actual OBJ: zero collapsed UV triangles, all individual closed positive-volume shells, opposing manifold edges and normal-direction tests. No optical or GPU assertion.'},indent=2)+'\n');print('checked',len(res),'bad',badn,'collapsed UV faces',sum(x['UV0_collapsed_tris'] for x in res),'shells',sum(x['shells'] for x in res))
