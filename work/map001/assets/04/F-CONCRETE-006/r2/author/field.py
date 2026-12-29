"""Selden original compact two-direction square-returned precast step fragment. A decorative fictional fragment, physical short returned underside in two perpendicular directions, not real structural design or actual stair-nose reuse. Metric source authored mm."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
import numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';S=1024
charts={'top':(.02,.52,.47,.98),'bottom':(.02,.02,.47,.48),'front':(.49,.79,.98,.98),'left':(.49,.58,.98,.77),'under':(.49,.45,.98,.56),'lip':(.49,.25,.98,.43),'fracture':(.49,.02,.98,.23)}
imgs={}
def photo(f,k,u,v):
 z=(f,k)
 if z not in imgs:
  a=np.asarray(Image.open(P/'author/stock'/(f+'_'+k+'.png')));a=a.astype(float)/(65535 if a.dtype==np.uint16 or a.max()>255 else 255);imgs[z]=a if a.ndim==3 else a[...,None]
 a=imgs[z];u,v=np.broadcast_arrays(u,v);sh=u.shape;c=[(1-np.clip(v.ravel(),0,1))*(a.shape[0]-1),np.clip(u.ravel(),0,1)*(a.shape[1]-1)];return np.stack([map_coordinates(a[...,i],c,order=1,mode='nearest')for i in range(a.shape[-1])],-1).reshape(sh+(a.shape[-1],))
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def peak(x,w):return np.maximum(0,1-abs(x)/w)
def atlas(f,u,v):
 a,b,c,d=charts[f];return np.array([a+(c-a)*u,b+(d-b)*v])
def uv2(x,z):return np.clip((x+40)/82,0,1),np.clip((z+40)/82,0,1)
def broken_fraction(x,z):
 # authored broken diagonal upper edge, predominantly intact real tread over the front/left.
 return smooth((x+z+27+4*peak(x-5,20)-3.5*peak(z-15,16))/29)
def top(x,z):
 u,v=uv2(x,z);dam=broken_fraction(x,z)
 return 43.-dam*(5.0+1.55*peak(x-10,17)+1.4*peak(z-14,18))-2.6*dam*peak(x-22,11)*peak(z-4,13)+1.5*dam*peak(x+12,17)*peak(z-3,17)+.25*(photo('top','h',u,v)[...,0]-.55)+dam*(3.2*(photo('stone_exposedEdge','h',u,v)[...,0]-.77)+1.7*(photo('fracture','h',u,v)[...,0]-.56))+(1-dam)*.42*(photo('micro_top','h',u,v)[...,0]-.58)
def outline(nfront,nback,cham):
 points=[];tags=[];uvs=[]
 def line(f,a,b,n,u0,u1):
  for i in range(n):
   t=i/n;points.append((1-t)*np.array(a)+t*np.array(b));tags.append(f);uvs.append((f,u0+(u1-u0)*t,u0+(u1-u0)*(i+1)/n))
 line('front',(-36,-38),(29,-38),nfront,0.,1.)
 b=np.array([(29,-38),(38,-28),(32,-12),(23,-3),(12,13),(-4,22),(-20,35),(-38,34)]);ll=np.linalg.norm(np.diff(b,axis=0),axis=1);arc=np.r_[0,np.cumsum(ll)]/ll.sum()
 for j in range(len(b)-1):line('fracture',b[j],b[j+1],nback,arc[j],arc[j+1])
 line('left',(-38,34),(-38,-36),nfront,0.,.97)
 line('left',(-38,-36),(-36,-38),cham,.97,1.)
 return np.array(points),tags,uvs
def lower(xy,ctrl=False):
 x,z=xy
 if ctrl:return xy.copy()
 return xy+np.array([11.4*smooth((-x-19)/19),11.1*smooth((-z-19)/19)])
def topedge(xy):
 x,z=xy;return xy+np.array([1.65*smooth((-x-32)/6),1.65*smooth((-z-32)/6)])
def level(s,xy,ctrl=False):
 # genuine nonmonotonic footprint at the underside return, same upper cast exterior; control retains full lower footprint.
 L=lower(xy,ctrl)
 if s==0:X=L;y=0.
 if s==1:X=L;y=9.
 if s==2:X=L;y=18.4
 if s==3:X=L*.92+xy*.08;y=22.0
 if s==4:X=L*.47+xy*.53;y=22.5
 if s==5:X=xy;y=23.1
 if s==6:X=xy;y=min(30.2,float(top(*topedge(xy)))-5.2)
 if s==7:X=xy;y=min(37.2-2.2*broken_fraction(*xy),float(top(*topedge(xy)))-2.4)
 if s==8:X=topedge(xy);y=top(*X)
  # two discrete brittle top-edge chips preserve actual under-return and native probe regions.
 if s>=7:
  X=np.array(X);a=peak(xy[0]-25,8)*smooth((-xy[1]-32)/6);b=peak(xy[1]-25,8)*smooth((-xy[0]-32)/6);f=.55 if s==7 else 1.;X[1]+=1.65*a*f;X[0]+=1.8*b*f;y-=1.9*(a+b)*f
 return np.array([X[0],y,X[1]])
