"""Veynor: a narrow detached precast edge, not a broken curb reproduction. All geometric coordinates in mm, true smooth front with local recessed mold seam. Coherent chart edge positions. Original CC0 registered photo data, no stochastic texture substitute."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates
import numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';S=1024
charts={'top':(.02,.77,.98,.98),'bottom':(.02,.53,.98,.75),'front':(.02,.29,.98,.51),'back':(.02,.025,.67,.27),'left':(.69,.025,.83,.27),'right':(.85,.025,.98,.27)}
imgs={}
def raw(name,ch):
 k=(name,ch)
 if k not in imgs:
  a=np.asarray(Image.open(P/'author/stock'/(name+'_'+ch+'.png')));v=a.astype(float)/(65535 if (a.dtype==np.uint16 or a.max()>255) else 255);imgs[k]=v if v.ndim==3 else v[...,None]
 return imgs[k]
def photo(name,ch,u,v):
 a=raw(name,ch);u,v=np.broadcast_arrays(u,v);shape=u.shape;u=u.ravel();v=v.ravel();coord=[(1-np.clip(v,0,1))*(a.shape[0]-1),np.clip(u,0,1)*(a.shape[1]-1)];return np.stack([map_coordinates(a[...,k],coord,order=1,mode='nearest')for k in range(a.shape[-1])],axis=-1).reshape(shape+(a.shape[-1],))
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def peak(x,w):return np.maximum(0,1-np.abs(x)/w)
def atlas(name,u,v):
 a,b,c,d=charts[name];return a+u*(c-a),b+v*(d-b)
def edgefade(u,v,m=.055):return smooth(u/m)*smooth((1-u)/m)*smooth(v/m)*smooth((1-v)/m)
def fracture(name,u,v):
 if name=='top':return smooth((v-(.28+.07*np.sin(8*u)+.05*np.cos(15*u)))/.17)
 if name in ('back','left','right','bottom'):return np.ones_like(v)
 return np.clip(.95*peak(u-.094,.078)*peak(v-.91,.23)+.85*peak(u-.855,.09)*peak(v-.95,.24),0,1)
clasts={'top':[(.18,.73,.019,.070),(.29,.86,.023,.090),(.47,.65,.024,.062),(.59,.89,.014,.060),(.74,.72,.027,.088),(.885,.84,.018,.06)],
'back':[(.075,.53,.020,.065),(.16,.24,.021,.090),(.23,.75,.019,.1),(.34,.39,.015,.070),(.43,.85,.024,.089),(.54,.57,.028,.102),(.69,.27,.021,.069),(.77,.76,.019,.073),(.87,.53,.020,.091),(.94,.30,.013,.060)],
'left':[(.24,.45,.095,.115),(.58,.66,.055,.105),(.75,.30,.085,.085)],'right':[(.30,.70,.09,.10),(.68,.42,.075,.12)],'bottom':[(.13,.61,.023,.090),(.47,.52,.02,.1),(.68,.75,.024,.08),(.91,.46,.021,.1)]}
def clast(name,u,v):
 f=np.zeros(np.broadcast(u,v).shape)
 for j,(x,y,a,b) in enumerate(clasts.get(name,[])):
  dx=(u-x)/a;dy=(v-y)/b;ang=np.arctan2(dy,dx)
  r=np.hypot(dx,dy)/(1+.135*np.sin(3*ang+j*.7)+.075*np.cos(5*ang-j))
  f=np.maximum(f,1-smooth((r-.73)/.38))
 return f*fracture(name,u,v)
def rough_height(name,u,v):
 a=photo('stone_exposedEdge' if name in('top','back')else 'stone_coreA','h',u,v)[...,0]; b=photo(name,'h',u,v)[...,0]
 return 1.25*(a-.56)+.65*(b-.53)+clast(name,u,v)*.62
def seam(s,h,open=True):
 if not open:return np.zeros(np.broadcast(s,h).shape)
 c=.35+.012*np.sin(5*s)-.009*s
 return -1.45*smooth((s-.20)/.065)*smooth((.69-s)/.07)*peak(h-c,.037)**1.28
def chip_factor(s,t,h):
 # two localized asymmetric brittle flake losses at arris transitions; cut planes rather than an all-along weathering veil.
 a=np.maximum(0,1-np.abs(s-.178+(t-.035)*.039)/.048-np.maximum(t-.02,0)/.29)
 b=np.maximum(0,1-np.abs(s-.792-(t-.04)*.071)/.043-np.maximum(t-.015,0)/.25)
 return np.maximum(a,b)*np.clip((h-.76)/.24,0,1)
def pos(s,t,h,opened=True):
 s,t,h=np.broadcast_arrays(s,t,h);shape=s.shape;front=1-t;back=t;left=1-s
 # tapered triangular broken cross section. Formed front and narrow square lip retained. Back is an irregular lower broken plane.
 end=(1-s)**12*(1.1+3.0*t+1.7*(h-.5))*np.sin(5.7*t+1.7*h)+s**12*(-.7+2.5*t+1.35*h)*np.sin(6.1*t-2.4*h)
 x=-89+178*s+end
 tip1=7.2*peak(s-.095,.082)*smooth((h-.64)/.36);tip2=5.5*peak(s-.86,.074)*smooth((h-.70)/.30);tip=tip1+tip2
 slope=12.0*smooth((t-.28)/.72)*(1+.12*np.sin(13*s)+.12*np.sin(29*s+2*t));top=35.5+slope*-.88 +.8*np.sin(8*s)*smooth(t/.4)-tip*(.75+.25*front)
 # shallow rounded formed arris approximated by coherent edge taper shared across charts. No painted boundary.
 cham=2.0*smooth((h-.90)/.1)+1.25*smooth((.085-h)/.085)
 z=-21.3+42.5*t + cham*front**6 -4.0*h*t**3 + t**8*(2.7*np.sin(12*s+1.1)+1.5*np.sin(24*s-3*h)+.95*np.cos(37*s+10*h)) +tip*.33*front**7
 # seam is physically removed from the otherwise formed fascia. z increases inward. Taper to real endpoints.
 z-=seam(s,h,opened)*front**6
 y=h*top + (1-h)*(.12+.72*(np.maximum(abs(s-.5)-.37,0)/.13)**1.4+.38*(t-.45)**2)
 # low ground seating is exact over broad physical bottom; useful also for floor placement checks. On three points near and far using common grid.
 y-= (1-h)*(.12+.38*(t-.45)**2)
 # actual skin detail, vanishing at chart edges; asymmetric facets are part of broad geometry, not mapped only.
 y+=h**12*edgefade(s,t)*rough_height('top',s,t)*fracture('top',s,t)
 z+=t**12*edgefade(s,h)*rough_height('back',s,h)*(1+.25*np.sin(11*s))
 z-=front**12*edgefade(s,h)*(photo('front','h',s,h)[...,0]-.5)*.42
 x+=(-left**12*edgefade(t,h)*rough_height('left',t,h)+s**12*edgefade(t,h)*rough_height('right',t,h))
 flake=chip_factor(s,t,h); y-=2.35*flake;z+=1.65*flake*np.maximum(0,1-t/.29)
 return np.stack([x,y,z],axis=-1)
