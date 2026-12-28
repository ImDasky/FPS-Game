"""Distant Beryl silhouette (single draw); the four heads are flush inserts, not featureless full-face card."""
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
# Import data structures/mesh writer only; authoring near meshes is isolated in main for local independence.
from form_plate import Mesh,ringbridge
r=Path(__file__).resolve().parents[1]
m=Mesh('BerylDistant');nb=2;na=8; T=.00248
def outer(z,rim):
 a=[]
 for x,y,k in [(29,85,0),(-29,85,90),(-29,-85,180),(29,-85,270)]:
  for t in np.linspace(k,k+90,3)*np.pi/180:a.append([x+rim*np.cos(t),y+rim*np.sin(t),z])
 return np.array(a)
bottom=outer(0,4.65);mid=outer(1.9,5.0);face=outer(2.48,4.05)
def outward(x):return np.r_[np.sign(x[:2])*np.maximum(np.abs(x[:2])-[29,85],1.e-12),.35]
ringbridge(m,bottom,mid,outward,'hem');ringbridge(m,mid,face,outward,'hem')
def fan(loop,center,n,g):
 for a,b in zip(loop,np.roll(loop,-1,axis=0)):m.poly([center,a,b],n,g)
fan(bottom,[0,0,0],(0,0,-1),'back')
rings=[face];ts=np.arange(8)*np.pi/4
for x in [-25,25]:
 for y in [-75,75]:
  rr=np.array([x+3.20*np.cos(ts),y+3.20*np.sin(ts),np.full(8,2.48)]).T
  sub=np.array([x+3.02*np.cos(ts),y+3.02*np.sin(ts),np.full(8,2.34)]).T
  ringbridge(m,rr,sub,(0,0,1),'pocket')
  fan(sub,[x,y,2.435],(0,0,1),'heads')
  rings.append(rr)
v=np.concatenate(rings);labs=np.concatenate([[j]*len(loop) for j,loop in enumerate(rings)])
for ids in Delaunay(v[:,:2]).simplices:
 ll=labs[ids]
 if ll[0] and (ll==ll[0]).all():continue
 m.poly(v[ids],(0,0,1),'face')
import json
data=m.write('SM_URB_Beryl_Fitted_Distant');(r/'evidence/distant-shape-validation.json').write_text(json.dumps(data,indent=2)+'\n')
print(data['triangles'],data['boundary_or_bad_winding'])
