"""Editable physical design for Wyndley, a fictional pale fine-grain masonry shard with a surviving stretcher face and adhered bedding mortar. Coordinates in millimetres until export to metric Godot. No fracture or load specifications for real masonry."""
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.interpolate import LinearNDInterpolator
P=Path(__file__).resolve().parents[1];D=P/'production';S=768
def smooth(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)
def interp(t,x,ys=None):
 return np.interp(t,np.linspace(0,1,len(x))if ys is None else ys,x)
# Atlas (left, bottom, right, top); every physical face owns padded, unique islands.
charts={'top':(.025,.706,.615,.978),'bottom':(.026,.470,.616,.677),'front':(.025,.283,.616,.440),'back':(.024,.034,.616,.253),'left':(.646,.730,.977,.975),'right':(.648,.470,.978,.698),'mortar':(.646,.198,.977,.441),'lip':(.648,.024,.979,.165)}
def atlas(key,s,t):
 ax,ay,bx,by=charts[key];return (ax+s*(bx-ax),ay+t*(by-ay))
# The single directional release across the shoulder emerges specifically from these plane intersections. Faces are sparse hand-authored mineral facet samples rather than noise.
samples=[[0,0,0],[1,0,0],[1,1,0],[0,1,0],[.09,.25,-.7],[.13,.79,.65],[.22,.43,.2],[.26,.11,.95],[.33,.7,-1.65],[.40,.39,1.25],[.41,.93,-.4],[.52,.30,-1.1],[.53,.69,.25],[.65,.92,1.6],[.65,.42,-.7],[.74,.16,1.2],[.80,.65,-.1],[.91,.91,.7],[.95,.38,-.6]]
tri=LinearNDInterpolator(np.array(samples)[:,:2],np.array(samples)[:,2],fill_value=0)
@lru_cache(None)
def source(name,ch):
 if name=='mortar':
  zz=[source('mortar'+str(i),ch) for i in range(6)];parts=[]
  for i,z in enumerate(zz):
   if i:
    edge=(parts[-1][-1]+z[0])*.5;parts[-1][-1]=edge;z=z.copy();z[0]=edge
   parts.append(z.copy())
  return np.concatenate(parts)
 im=Image.open(P/'author/stock'/(name+'_'+ch+'.png'));a=np.array(im,dtype=np.float64)
 return a/(65535. if a.max()>255 else 255.)
regions={'top':('stocklight',(.13,.06,.70,.93)),'bottom':('stockend',(.02,.02,.94,.97)),'front':('stockwarm',(.05,.06,.68,.96)),'back':('stocksand',(.05,.04,.83,.97)),'left':('stockend',(.58,.05,.91,.98)),'right':('stocklight',(.68,.08,.97,.97)),'mortar':('mortar',(.12,.01,.84,.98)),'lip':('mortar',(.0,.43,.95,.70))}
def photo(chart,ch,u,v):
 name,(x0,y0,x1,y1)=regions[chart];a=source(name,ch);u,v=np.broadcast_arrays(np.array(u,float),np.array(v,float));sh=u.shape;xx=(x0+(x1-x0)*u)*(a.shape[1]-1);yy=(1-(y0+(y1-y0)*v))*(a.shape[0]-1);coords=np.vstack((yy.ravel(),xx.ravel()));res=[map_coordinates(a[...,k],coords,order=1,mode='nearest',prefilter=False)for k in range(a.shape[2])]if a.ndim==3 else[map_coordinates(a,coords,order=1,mode='nearest',prefilter=False)];return np.stack(res,-1).reshape((*sh,len(res)))
def grain(chart,u,v):return (photo(chart,'h',u,v)[...,0]-.60)
def front_z(s):return interp(s,[-26.6,-27.1,-27.2,-27.4,-27.3,-27.2,-27.1,-24.9,-24.0], [0,.10,.23,.40,.58,.69,.76,.89,1])
def back_z(s):return interp(s,[14.8,19.1,21.3,28.7,26.9,34.4,33.0,36.5,29.0,29.8,24.3,12.8,11.4],[0,.081,.161,.268,.32,.411,.48,.555,.62,.70,.79,.918,1])
def xl(t):return -58+.46*(58+interp(t,[-60.3,-59.9,-65.0,-64.2,-56.6,-53.1,-49.8,-47.0,-44.4]))
def xr(t):return 64+.45*(-64+interp(t,[69.8,68.6,68.9,61.4,58.4,60.2,56.9,49.9,47.0]))
def shoulder(t):return interp(t,[.63,.66,.60,.607,.57,.62,.573,.529,.548])
def top_y(s,t,physical=True):
 k=shoulder(t);fade=smooth((s-k+.014)/.046);inbreak=np.maximum(0,s-k)
 crown=41.3+1.1*t-.4*s + .5*np.minimum(np.abs(t-.34),.4)
 # One steep shoulder with sequential cleavage and two chipped shelves, not a repeated waveform.
 wedge=54.5*inbreak + 12.7*np.maximum(0,s-(.81-.085*t))+6.0*np.maximum(0,t-(.73-.12*s))*fade
 base=crown-wedge
 if physical:
  z=tri(s,t);cap=grain('top',s,t);shallow=.28*cap
  # Guided diagonal shell and one minor localized stepped pore on exposed heart.
  tooth=1.75*smooth((s+.16*t-.815)/.018)*(1-smooth((s+.16*t-.890)/.048))*smooth((t-.22)/.18)*(1-smooth((t-.76)/.12))
  pocket=np.exp(-((s-.846+.034*(t-.51))/.040)**2-((t-.50)/.14)**2)
  base+=shallow*(1-fade) + fade*(2.6*z+1.75*cap + tooth -2.1*pocket)
 return base
def low_y(s,t,physical=True):
 # Three actual lower contact nubs triangulate the sitting plane. Same sites appear at both LODs. No hidden collision used to fake contact.
 ds=np.minimum.reduce([((s-x)/.25)**2+((t-y)/.36)**2 for x,y in [(.25,.25),(.75,.25),(.5,.75)]])
 b=np.minimum(ds,.8)*5.3 + smooth(ds/.65)*(2.4+ .5*t +1.7*np.maximum(0,s-.6))
 if physical:b+=smooth(ds/.15)*(1.3*tri(1-s,t)+1.4*grain('bottom',s,t))
 return b
def plan(s,t):
 s=np.asarray(s);t=np.asarray(t);return (1-s)*xl(t)+s*xr(t),(1-t)*front_z(s)+t*back_z(s)
def pos(s,t,h,physical=True):
 s,t,h=np.broadcast_arrays(np.asarray(s,float),np.asarray(t,float),np.asarray(h,float));x,z=plan(s,t);top=top_y(s,t,physical);bottom=low_y(s,t,physical)
 # Actual edge-radiusing: only original tooling faces get a continuous ~0.6–0.9mm eased lip. Broken rim is irregularly split and not globally beveled.
 corner=(np.maximum(0,(h-.952)/.048)**1.8 +np.maximum(0,(.050-h)/.05)**1.65)
 inset=corner*(.34+.5*(1-t)+.18*(1-s));x+=inset*(1-2*s);z+=inset*(1-2*t);y=bottom*(1-h)+top*h
 if physical:
  # small nonuniform ledges on broken rear and end surfaces, taper exactly at common boundaries.
  v=smooth(h/.12)*smooth((1-h)/.13);midS=smooth(s/.10)*smooth((1-s)/.12);midT=smooth(t/.12)*smooth((1-t)/.13)
  seam=tri(s,h);rel=v*(2.65*seam+2.0*grain('back',s,h) -1.7*np.exp(-((s-.54)/.09)**2-((h-.65)/.16)**2))
  z+=midS*(t**5)*rel
  z-=midS*((1-t)**7)*v*(.28*grain('front',s,h))
  x+=midT*v*((s**6)*(3.4*tri(t,h)+2.8*grain('right',t,h)) -((1-s)**6)*(3.0*tri(1-t,h)+1.8*grain('left',t,h)))
 return np.stack([x,y,z],axis=-1)
# Upper joint remnant is a separate *closed* mesh with two visible tapered toes and an incised corner, not an overlaid texture or floating ribbon.
patch=np.array([(.077,.26),(.122,.235),(.152,.194),(.193,.208),(.245,.157),(.283,.175),(.318,.151),(.372,.202),(.422,.189),(.47,.235),(.512,.244),(.564,.303),(.549,.345),(.58,.392),(.55,.443),(.492,.466),(.478,.497),(.503,.529),(.559,.537),(.550,.62),(.500,.66),(.484,.700),(.431,.735),(.417,.785),(.374,.779),(.328,.843),(.264,.803),(.23,.82),(.215,.753),(.168,.742),(.149,.685),(.091,.641),(.112,.553),(.079,.498),(.087,.445),(.065,.410),(.105,.349)])
center=np.array([.302,.472])
# Resample on monotone angles in physical plan so the two narrow fingers cannot produce overlapping radial triangles near the hub; jagged boundary radii remain the original hand-defined outline.
dd=(patch-center)*np.array([1.,.58]);ang=np.arctan2(dd[:,1],dd[:,0]);radius=np.linalg.norm(dd,axis=1);sorted_i=np.argsort(ang);step=np.linspace(-np.pi,np.pi,42,endpoint=False);rad=np.interp(step,ang[sorted_i],radius[sorted_i],period=2*np.pi);patch=center+np.stack([rad*np.cos(step),rad*np.sin(step)/.58],axis=-1)
def patch_uv(s,t):return np.clip((s-.055)/.535,0,1),np.clip((t-.13)/.734,0,1)
def crust(s,t,r,th,edge_frac=1.):
 u,v=patch_uv(s,t);q=pos(s,t,1,True);geo=grain('mortar',u,v)
 # Crumb taper, two retained spreading ridges and a clean pull-out break. One edge remains visibly 2–4mm high.
 inside=1-smooth((r-.65)/.34)
 wedge=1.05+1.25*smooth((s-.31)/.12)+1.65*inside
 ridge=1.35*np.exp(-((t-.33-.22*s)/.052)**2)*smooth((s-.11)/.13)*(1-smooth((s-.39)/.17))
 taper=.36+ .64*(1-np.exp(-((s-.145)/.089)**2-((t-.32)/.16)**2))
 h=(wedge+ridge+.65*(tri(u,v)+.5)*inside + 2.5*geo)*taper
 # Interior penetrates by 0.55mm; invisible back is safely embedded, not coplanar.
 q[...,1]+=-.55+th*(.55+np.maximum(.52,h));return q
