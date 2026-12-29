"""Roof/facade hollow fired-clay channel shard: original decorative fictional object. True closed annular ceramic wall with one open longitudinal cavity. Authored millimetres (+Y-up). No gameplay or real-life destructive guidance."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates
import numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';S=1024
charts={'outer':(.02,.32,.57,.98),'inner':(.59,.32,.98,.98),'left_end':(.02,.17,.98,.29),'right_end':(.02,.02,.98,.14)}
imgs={}
def photo(name,ch,u,v):
 k=(name,ch)
 if k not in imgs:
  a=np.asarray(Image.open(P/'author/stock'/(name+'_'+ch+'.png')));a=a.astype(float)/(65535 if a.dtype==np.uint16 or a.max()>255 else 255);imgs[k]=a if a.ndim==3 else a[...,None]
 a=imgs[k];u,v=np.broadcast_arrays(u,v);sh=u.shape;c=[(1-np.clip(v.ravel(),0,1))*(a.shape[0]-1),np.clip(u.ravel(),0,1)*(a.shape[1]-1)];return np.stack([map_coordinates(a[...,k],c,order=1,mode='nearest')for k in range(a.shape[-1])],-1).reshape(sh+(a.shape[-1],))
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def peak(x,w):return np.maximum(0,1-abs(x)/w)
def atlas(name,u,v):
 a,b,c,d=charts[name];return np.array([a+u*(c-a),b+v*(d-b)])
def ring(horizontal,vertical,arc,inner=False):
 # Rounded rectangular ceramic extrusion in (z,y) imperial-free mm. Segments share exact physically finite 1.2/0.8mm molded corner radius.
 W,H,cy,R=(34.8,7.5,7.8,.85)if inner else(48.2,15.6,7.8,1.35);X=W/2-R;Y=H/2-R
 points=[]
 def line(a,b,n):
  for t in np.arange(n)/n:points.append((1-t)*np.array(a)+t*np.array(b))
 def curve(center,a,b,n):
  for ang in np.deg2rad(a+(b-a)*np.arange(n)/n):points.append(np.array(center)+R*np.array([np.cos(ang),np.sin(ang)]))
 line((-X,H/2),(X,H/2),horizontal);curve((X,Y),90,0,arc);line((W/2,Y),(W/2,-Y),vertical);curve((X,-Y),0,-90,arc);line((X,-H/2),(-X,-H/2),horizontal);curve((-X,-Y),-90,-180,arc);line((-W/2,-Y),(-W/2,Y),vertical);curve((-X,Y),180,90,arc)
 a=np.array(points);a[:,1]+=cy;return a
def contour_u(r):
 dt=np.linalg.norm(np.diff(np.vstack([r,r[0]]),axis=0),axis=1);return np.r_[0,np.cumsum(dt)]/dt.sum()
def circ(a,b):return np.arctan2(np.sin(a-b),np.cos(a-b))
def fired(ch,u,v):
 u,v=np.broadcast_arrays(u,v);ar=np.zeros(u.shape+(3 if ch in('c','n')else 1,));den=np.zeros(u.shape+(1,))
 for k,name in enumerate(('top','front','bottom','back')):
  dist=(v-(k+.5)/4+.5)%1-.5;ww=(1-smooth((abs(dist)-.10)/.075))[...,None];vv=np.clip(.5+dist*4,0,1);value=photo('fired_'+name,ch,u,vv)
  ar+=value[...,:ar.shape[-1]]*ww;den+=ww
 return ar/np.maximum(den,1e-9)
def phase(z,y):
 return np.arctan2((y-7.8)/7.8,z/24.1)
def limits(z,y,inner=False):
 a=phase(z,y);upper=np.clip((y-7.8)/7.8,0,1);side=np.clip(abs(z)/24.1,0,1);left=-48.3+1.2*np.cos(3*a+.5)+3.1*upper*peak(a-1.21,.48)+1.1*np.sin(8*a)
 right=48.6-7.4*upper+2.2*np.sin(2*a+.6)+1.15*np.cos(7*a-.4)-3.7*peak(a-.45,.44)
  # physically sharper local spalls around two open ceramic end arrises; angular event, not global smoothed noise or material dark patch.
 left+=(2.8*peak(circ(a,.83),.24)+2.1*peak(circ(a,-2.05),.20))*(.70 if inner else 1.)
 right-=(3.2*peak(circ(a,2.12),.23)+2.2*peak(circ(a,-.44),.19))*(.64 if inner else 1.)
 if inner:left+=.65*np.sin(5*a+.4);right-=.68*np.cos(5*a-.3)
 return left,right
def pos(s,z,y,inner=False):
 s,z,y=np.broadcast_arrays(s,z,y);l,r=limits(z,y,inner);x=l+(r-l)*s
 if not inner:
  # slight smooth facade-crown curvature, two very low formed underside ribs physically modeled only where a molded return exists.
  top=smooth((y-14.0)/1.6);bottom=smooth((1.4-y)/1.4)
  y=y+top*.55*(1-(z/24.1)**2)+top*.13*(photo('outer','h',s,(z+24.1)/48.2)[...,0]-.55)
  vtop=np.clip((z+22.75)/121.5,0,.38);y+=top*1.65*(fired('h',s,vtop)[...,0]-.76)*smooth(s/.08)*smooth((1-s)/.08)
  # ground-supporting flat underside remains, shallow edges lift into the formed return.
  y+=bottom*.28*smooth((abs(z)-20.0)/4.1)
 return np.stack([x,y,z],-1)
