"""Interrogate the actual delivered meshes. These rays are independent of the source triangulator, measuring 1 versus 2 physically separated leaves through a rolled edge, and a true punched eye."""
import numpy as np
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parents[1];h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def obj(f):
 v=[];t=[]
 for l in f.read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:])))
  if a[0]=='f':t.append([int(c.split('/')[0])-1 for c in a[1:]])
 return np.asarray(v)[np.asarray(t)]
def ray(t,x,z):
 a=t[:,0];u=t[:,1]-a;v=t[:,2]-a;d=np.c_[x-a[:,0],z-a[:,2]];det=u[:,0]*v[:,2]-u[:,2]*v[:,0];ok=abs(det)>1e-15;ii=np.nonzero(ok)[0]
 k=(d[ok,0]*v[ok,2]-d[ok,1]*v[ok,0])/det[ok];m=(u[ok,0]*d[ok,1]-u[ok,2]*d[ok,0])/det[ok];ok2=(k>=-1e-8)&(m>=-1e-8)&(k+m<=1+1e-8);ii=ii[ok2];hits=sorted(a[ii,1]+k[ok2]*u[ii,1]+m[ok2]*v[ii,1]);o=[]
 for v in hits:
  if not o or v-o[-1]>.00001:o.append(float(v))
 return o
def probes():
 t=json.loads((P/'proof/topology.json').read_text())['Near'];rot=np.asarray(t['rotation_basis']);cen=rot@np.asarray([-.085,.00001,-.009]);eye=[float(cen[0]),float(cen[2])]
 return {'hem':[[x,z] for x in [-.133,-.092,-.048,-.004,.031,.085] for z in [.0513,.0526]],'face_neighbors':[[x,z]for x in [-.133,-.092,-.048,-.004,.031,.085]for z in [.040,.0424]],'pierced_center_and_margin':[[eye[0]+dx,eye[1]+dz] for dx,dz in [(0,0),(.002,0),(-.002,0),(0,.0013),(0,-.0013)]],'eye_outside_rim':[[eye[0]+dx,eye[1]+dz]for dx,dz in [(.0103,0),(-.0103,0),(0,.009),(0,-.009)]],'seat_XYZ':t['placement']['receiving_XYZ_m'],'signed_center_barycentric':t['placement']['barycentric_center_weights']}
if __name__=='__main__':
 S=probes(); out={}
 for kind,d in [('actual',P/'production/mesh'),('flat',P/'proof/flat-control')]:
  for tier in ('Near','Far'):
   f=d/f'SM_Halden_{tier}.obj';t=obj(f);rec={}
   for key in ('hem','face_neighbors','pierced_center_and_margin','eye_outside_rim'):rec[key]=[ray(t,*q)for q in S[key]]
   rec['actual_source']=h(f);out[kind+tier]=rec
   print(kind,tier,{k:[len(v)for v in rec[k]]for k in ('hem','face_neighbors','pierced_center_and_margin','eye_outside_rim')})
   assert all(len(x)==(4 if kind=='actual'else 2)for x in rec['hem']) and all(len(x)==2 for x in rec['face_neighbors']) and all(not x for x in rec['pierced_center_and_margin']) and all(len(x)==2 for x in rec['eye_outside_rim'])
 (P/'proof/detached-measured-sections.json').write_text(json.dumps({'tests':S,'results':out,'reason':'Real positive has four separate skins/2 leaves; diagnostic flat has only two skins/one leaf. True open eye in both, supported exterior-face controls reject all-empty response. Underlying punched topology is geometric on the one native mesh.'},indent=2)+'\n')
