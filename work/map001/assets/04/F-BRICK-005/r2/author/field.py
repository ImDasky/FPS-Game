"""Kilnmere original thin fired-clay corner wedge. Real bent planar fracture surfaces, no processed or commercial game assets. Shared chart edges are geometrically coherent. Dimensions authored in millimetres."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.interpolate import LinearNDInterpolator
import numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';S=1024
charts={'top':(.02,.66,.62,.98),'bottom':(.02,.34,.62,.64),'front':(.02,.17,.62,.32),'back':(.02,.02,.62,.15),'left':(.64,.66,.98,.84),'right':(.64,.46,.98,.64)}
imgs={}
def raw(name,ch):
 k=(name,ch)
 if k not in imgs:
  a=np.asarray(Image.open(P/'author/stock'/(name+'_'+ch+'.png')));v=a.astype(float)/(65535 if (a.dtype==np.uint16 or a.max()>255)else 255);imgs[k]=v if v.ndim==3 else v[...,None]
 return imgs[k]
def photo(name,ch,u,v):
 a=raw(name,ch);u,v=np.broadcast_arrays(u,v);shape=u.shape;u=u.ravel();v=v.ravel();c=[(1-np.clip(v,0,1))*(a.shape[0]-1),np.clip(u,0,1)*(a.shape[1]-1)];return np.stack([map_coordinates(a[...,k],c,order=1,mode='nearest')for k in range(a.shape[-1])],axis=-1).reshape(shape+(a.shape[-1],))
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def peak(x,w):return np.maximum(0,1-np.abs(x)/w)
def atlas(name,u,v):
 a,b,c,d=charts[name];return a+u*(c-a),b+v*(d-b)
def fade(u,v):return smooth(u/.06)*smooth((1-u)/.06)*smooth(v/.06)*smooth((1-v)/.06)
# Inherited fracture facets: bounded manually shaped nodes, deterministic asymmetric piecewise planar surfaces; not replicate stone cube or slab.
st=np.array([(s,t)for t in [0,.16,.38,.64,1]for s in [0,.22,.48,.71,1]])
topgrid=np.array([[0,0,0,0,0],[-.6,2.8,-3.4,1.8,-2.2],[1.9,-4.1,4.0,-4.7,2.5],[-2.4,4.9,-3.,3.6,-3.4],[0,-4.1,3.7,-2.1,-3.3]]).ravel()
topfacet=LinearNDInterpolator(st,topgrid,fill_value=0.)
backgrid=np.array([[0,.5,-1.6,2.2,0],[2.5,-2.3,3.2,-1.5,1.5],[-1.2,3.6,-4.7,2.1,-1.7],[3.4,-2.1,3.1,-2.,1.4],[0,-4,1.2,2.2,-2.8]]).ravel()
backfacet=LinearNDInterpolator(st,backgrid,fill_value=0.)
def chip(s,t,h):
 a=np.maximum(0,1-np.abs(s-.095+.04*t)/.115-t/.36)
 b=np.maximum(0,1-np.abs(s-.875-.08*t)/.088-t/.3)
 return np.maximum(a,b)*np.clip((h-.67)/.33,0,1)
def fracture(name,u,v):
 if name=='front':return np.clip(chip(u,0,v)*.98+smooth((v-.91)/.09)*.48*peak(u-.57,.11),0,1)
 if name=='right':return smooth((u-.19)/.20)
 return np.ones(np.broadcast(u,v).shape)
def pos(s,t,h,details=True):
 s,t,h=np.broadcast_arrays(s,t,h);front=1-t;back=t
 # One retained rectilinear front manufactured face and shoulder of original right corner. Diagonal thin cast-clay spall, not a full brick.
 depth=55.8-8.5*peak(s-.05,.27)-6.8*peak(s-.79,.19)+4.3*peak(s-.41,.21)
 x=-56.5+113.0*s+13.0*(1-s)**9*t+(-2.8*t+1.8*peak(h-.64,.37))*s**12*t
 z=-27.6+depth*t-4.7*h*t**6+1.15*smooth((h-.91)/.09)*front**8
 # The molten face remains 18–26mm high; the fractured back dwindles into an asymmetric wedge.
 crown=25.9-12.8*t + 3.6*peak(s-.45,.28)*t -4.0*peak(s-.055,.18)*(1-.65*t)-5.0*peak(s-.86,.15)*(1-.32*t)
 # Keep the centerline native feet grounded, ends and broken reverse underside slightly irregular.
 y=h*crown+ (1-h)*(2.5*((np.maximum(np.abs(s-.5)-.31,0)/.19)**1.4)+1.15*np.maximum((t-.84)/.16,0))
 if details:
  f=topfacet(s,t);g=backfacet(s,h)
  y+=.77*h*f
  z+=.64*t**8*g
  # Two brittle actual flake missing volumes break the shoulder. Relief on fractured broad surfaces remains moderate and actual scan-registered.
  ck=chip(s,t,h);y-=3.25*ck;z+=2.0*ck
  flaty=photo('grain_exposedEdge','h',s,t)[...,0]-.81;flatz=photo('grain_coreB','h',s,h)[...,0]-.78
  y+=4.2*h**10*fade(s,t)*flaty*fracture('top',s,t)+1.2*h**10*fade(s,t)*(photo('top','h',s,t)[...,0]-.79)
  z+=3.2*t**10*fade(s,h)*flatz
  x+=-(1-s)**8*fade(t,h)*(1.25*photo('grain_coreA','h',t,h)[...,0]-.63)
  x+=s**8*fade(t,h)*fracture('right',t,h)*(1.25*photo('grain_coreB','h',t,h)[...,0]-.63)
 z-=front**18*fade(s,h)*.31*(photo('front','h',s,h)[...,0]-.5)
 return np.stack([x,y,z],axis=-1)
