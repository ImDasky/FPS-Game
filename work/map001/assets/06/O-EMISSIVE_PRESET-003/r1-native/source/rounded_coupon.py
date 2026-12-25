"""Reusable original rounded metric coupon generator, adapted from the lane's previously authored amber witness; no borrowed geometry or texture. Authored XY face looks +Z."""
from pathlib import Path
import numpy as np
qa=Path(__file__).resolve().parents[1]/"production/inspection"
def ring(x,y,rad,z,n):
 out=[]
 for cx,cy,ang in [(x-rad,y-rad,0),(-x+rad,y-rad,90),(-x+rad,-y+rad,180),(x-rad,-y+rad,270)]:
  for t in np.linspace(ang,ang+90,n):a=np.deg2rad(t);out.append((cx+rad*np.cos(a),cy+rad*np.sin(a),z))
 return out
def coupon(name,dims):
 x,y,dep,rad,b=dims;xx=x*.5;yy=y*.5
 rows=[ring(xx-.35*b,yy-.35*b,rad-.35*b,-dep,8),ring(xx,yy,rad,-dep+b*.7,8),ring(xx,yy,rad,-b,8)]
 for theta in np.linspace(22.5,90,4):theta=np.deg2rad(theta);q=b*(1.-np.cos(theta));rows.append(ring(xx-q,yy-q,rad-q,-b*(1.-np.sin(theta)),8))
 N=len(rows[0]);flat=[(x,y,z) for row in rows for x,y,z in row];flat += [(0,0,-dep),(0,0,0)];faces=[]
 for j in range(len(rows)-1):
  for i in range(N):a=N*j+i;c=N*j+(i+1)%N;faces.extend([(a,c,c+N),(a,c+N,a+N)])
 for i in range(N):
  j=(i+1)%N;faces.extend([(len(flat)-2,j,i),(len(flat)-1,(len(rows)-1)*N+i,(len(rows)-1)*N+j)])
 # Author smooth curved outer side normals and truly planar front/back cap. UVs map actual full front chart and fixed unprinted edge swatch.
 vs=np.asarray(flat)*.001;fs=np.asarray(faces);vf=vs[fs];raw=np.cross(vf[:,1]-vf[:,0],vf[:,2]-vf[:,0]);area=np.linalg.norm(raw,axis=1);norm=raw/area[:,None]
 assert area.min()>1e-12 and np.einsum('ij,ij->i',vf[:,0],np.cross(vf[:,1],vf[:,2])).sum()>0
 near={};uvs=[];norms=[];tri=[]
 for i,f in enumerate(fs):
  front=(np.abs(vs[f,2]).max()<1e-9)
  ids=[]
  for v in f:
   p=vs[v];isfront=(abs(norm[i,2]-1)<1e-6 and front)
   uv=(.5+p[0]/(.001*x),.5+p[1]/(.001*y))if isfront else (.0021+.001*(p[0]/(.001*x)+.5),.003+.001*(p[1]/(.001*y)+.5)+.002*(p[2]/(.001*dep)+1))
   # AO type fake rim avoided: cap and edge share continuous analytic normals at contact.
   if isfront:n=(0.,0.,1.)
   elif norm[i,2]<-.9999:n=(0.,0.,-1.)
   else:
    if v not in near:near[v]=np.where((fs==v).any(1))[0]
    zz=near[v];ns=norm[zz];good=(ns@norm[i]>.72);n=np.average(ns[good],axis=0);n=n/np.linalg.norm(n)
   uvs.append(uv);norms.append(n);ids.append((v+1,len(uvs)))
  tri.append(ids)
 q=qa/(name+'.obj')
 with q.open('w') as h:
  h.write('# Original beveled etch-infill witness; true front, solid perimeter, separately inspectable back.\no '+name+'\n')
  for p in vs:h.write('v %.8f %.8f %.8f\n'%tuple(p))
  for u in uvs:h.write('vt %.8f %.8f\n'%u)
  for n in norms:h.write('vn %.8f %.8f %.8f\n'%tuple(n))
  for ff in tri:h.write('f '+' '.join(f'{v}/{i}/{i}'for v,i in ff)+'\n')
 return len(vs),len(fs)
