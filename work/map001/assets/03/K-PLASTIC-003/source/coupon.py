#!/usr/bin/env python3
"""Create a purely decorative, 72x50mm massed test fascia, with a soft recess, drafted rounded return and lower mould junction; no functional hardware or inventory credit. OBJ UV = physical metres."""
import sys,math,json,hashlib
from pathlib import Path
import numpy as np
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);S=96
# [rx,ry,topheight,p-shape, cx,cy] in mm. Recess transitions into shoulder, outer circumference gets a later 1.35mm return.
spec=[
 (3.2,1.9,-1.48,2,-7.3,2.0),(7.0,3.2,-1.48,2,-7.3,2.0),(7.7,3.8,-1.40,2,-7.3,2.0),
 (8.25,4.22,-1.14,2,-7.3,2.0),(8.85,4.79,-.60,2,-7.3,2.0),(9.41,5.35,.21,2,-7.3,2.0),
 (9.97,5.91,.78,2,-7.3,2.0),(10.45,6.36,1.07,2,-7.3,2.0),(11.00,6.82,1.18,2.02,-7.3,2.0),
 (11.74,7.52,1.206,2.10,-7.15,1.9),(15.8,10.3,1.27,2.3,-6.5,1.7),(20.1,13.2,1.30,2.65,-5.1,1.45),
 (24.4,16.3,1.313,3.05,-3.6,1.1),(28.3,19.4,1.30,3.50,-2.20,.72),(31.3,21.1,1.27,3.90,-.92,.28),
 (34.2,23.2,1.20,4.50,0,0)]
# fixed elliptical section around outer round. Smooth, made object rather than slab.
for k in range(1,11):
 a=math.pi*k/20;spec.append((34.2+1.36*math.sin(a),23.2+1.36*math.sin(a),1.20-1.36*(1-math.cos(a)),4.5,0,0))
split=len(spec)-1
# protect the fine (not raised razor edge) parted shell line from being mistaken for material grooves.
for step,h in [(.024,-.76),(.075,-2.15),(.135,-3.31),(.149,-3.43),(.179,-3.50),(.213,-3.545),(.25,-3.57),(.29,-3.582),(.31,-3.62),(.31,-3.77),(.269,-3.808),(.204,-3.894),(.181,-3.97),(.185,-4.06),(.202,-4.55),(.235,-4.94),(.29,-5.11),(.40,-5.245),(.60,-5.32),(.79,-5.34)]:spec.append((35.56-step,24.56-step,h,4.5,0,0))
theta=np.arange(S)*math.tau/S;c=np.cos(theta);ss=np.sin(theta);rings=[]
for ax,ay,z,p,ox,oy in spec:
 radial=(np.abs(c)**p+np.abs(ss)**p)**(-1/p);r=np.c_[(ax*radial*c+ox)/1000,np.ones(S)*z/1000,-(ay*radial*ss+oy)/1000];rings.append(r)
pos=np.vstack([*rings,np.array([[-.0073,-.00148,-.002], [0,spec[-1][2]/1000,0]])]); top=len(pos)-2;bottom=len(pos)-1
# Standard right-handed OBJ: normal faces +Y across front, where meter V is -Z.
tri=[];uv=[];side=[]
def topuv(i):return np.array([pos[i,0]+.036,-pos[i,2]+.025])
def face(ids,vt):tri.append(ids);uv.extend(vt)
for i in range(S):
 j=(i+1)%S;ix=[top,i,j];face(ix,[topuv(k) for k in ix])
def enduv(i):return np.array([pos[i,0]+.036,pos[i,2]+.025])
# side unwrap: along perimeter physically; v increases upward, uses a split at the low-visibility side/mould datum
per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([rings[split],rings[split][0]]),axis=0),axis=1))]
dists=np.zeros((len(rings),S)); 
for rr in range(split+1,len(rings)):dists[rr]=dists[rr-1]+np.linalg.norm(rings[rr]-rings[rr-1],axis=1)
for rr in range(len(rings)-1):
 for i in range(S):
  j=(i+1)%S;a=rr*S+i;b=rr*S+j;cc=(rr+1)*S+i;dd=(rr+1)*S+j
  if rr<split:
   for ids in ([a,cc,dd],[a,dd,b]):face(ids,[topuv(k) for k in ids])
  else:
   st=[np.array([per[t],-dists[row,k]]) for t,k,row in ((i,i,rr),(i+1,j,rr),(i,i,rr+1),(i+1,j,rr+1))]
   face([a,cc,dd],[st[0],st[2],st[3]]);face([a,dd,b],[st[0],st[3],st[1]])
last=(len(rings)-1)*S
for i in range(S):
 j=(i+1)%S;ids=[bottom,last+j,last+i];face(ids,[enduv(k) for k in ids])
tri=np.asarray(tri,int);uv=np.asarray(uv);a=pos[tri[:,0]];b=pos[tri[:,1]];cc=pos[tri[:,2]];cross=np.cross(b-a,cc-a);area=np.linalg.norm(cross,axis=1);assert area.min()>1e-13
# corner-angle weighed geometric normals; insensitive to tessellation across shoulder.
norm=np.zeros_like(pos);unit=cross/area[:,None]
for k in range(3):
 a1=pos[tri[:,(k+1)%3]]-pos[tri[:,k]];a2=pos[tri[:,(k+2)%3]]-pos[tri[:,k]];angle=np.arctan2(np.linalg.norm(np.cross(a1,a2),axis=1),np.sum(a1*a2,axis=1));np.add.at(norm,tri[:,k],angle[:,None]*unit)
norm/=np.linalg.norm(norm,axis=1)[:,None]; assert norm[top,1]>.999 and norm[bottom,1]<-.999
assert np.sum(np.sum(pos[tri[:,0]]*np.cross(pos[tri[:,1]],pos[tri[:,2]]),axis=1))/6>0
for name,coords in [('mould-frontage',uv),('mould-frontage-cross-axis',np.c_[uv[:,1],-uv[:,0]])]:
 pts=coords.reshape((-1,3,2));aa=pts[:,1]-pts[:,0];bb=pts[:,2]-pts[:,0];det=np.abs(aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0]);assert det.min()>1e-14
 obj=out/(name+'.obj')
 with obj.open('w') as f:
  f.write('# original detached metric material test only, one closed 72x50mm moulded sample, OBJ UV units = 1m\no MouldLayCoupon\n')
  np.savetxt(f,pos,fmt='v %.10f %.10f %.10f');np.savetxt(f,norm,fmt='vn %.9f %.9f %.9f');np.savetxt(f,coords,fmt='vt %.10f %.10f')
  for ti,ids in enumerate(tri):
   f.write('f '+' '.join('%s/%s/%s'%(vi+1,ti*3+kk+1,vi+1) for kk,vi in enumerate(ids))+'\n')
print(len(pos),len(tri),'native fixture topology, top Y/mm:',pos[:,1].max()*1000,'bottom:',pos[:,1].min()*1000)
