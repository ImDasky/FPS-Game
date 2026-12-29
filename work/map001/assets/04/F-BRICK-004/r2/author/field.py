"""R2 is a source-backed removal of the smooth sawcut/putty appearance. Inherit the actual R1 forms and photo windows; add physically recessing stretcher-edge damage, exposed mineral facets, and a ragged through-loss in its mortar shell. All positions are mm until the shared exporter. This file and its genuinely new stock are required along with R1/author to reproduce."""
from functools import lru_cache
from pathlib import Path
import importlib.util,sys,os
import numpy as np
from PIL import Image
R1=Path(__file__).resolve().parents[2]/'r1'/'author'
spec=importlib.util.spec_from_file_location('wyndley_r1_field',R1/'field.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
P=Path(__file__).resolve().parents[1];D=P/'production';S=base.S
smooth=base.smooth;interp=base.interp;charts=base.charts;atlas=base.atlas;regions=base.regions;tri=base.tri;plan=base.plan;shoulder=base.shoulder
photo=base.photo;grain=base.grain;patch_uv=base.patch_uv
@lru_cache(None)
def mineral(name,ch):
 im=Image.open(P/'author/stock'/(name+'_'+ch+'.png'));a=np.asarray(im,dtype=np.float32);return a/(65535. if a.max()>255 else 255.)
def mphoto(name,ch,u,v):
 from scipy.ndimage import map_coordinates
 a=mineral(name,ch);u,v=np.broadcast_arrays(u,v);sh=u.shape;xx=(.025+.95*np.clip(u,0,1))*(a.shape[1]-1);yy=(.975-.95*np.clip(v,0,1))*(a.shape[0]-1);co=np.vstack([yy.ravel(),xx.ravel()]);rs=[map_coordinates(a[...,i],co,order=1,mode='nearest',prefilter=False) for i in range(a.shape[2])]if a.ndim==3 else[map_coordinates(a,co,order=1,mode='nearest',prefilter=False)];return np.stack(rs,-1).reshape((*sh,len(rs)))
# The chipped stretcher follows two different shear directions; at either end remains the continuous slim kiln/cast-like case. There are no periodic procedural scratches.
def damage_front(s,h):
 cap=interp(s,[1.18,1.15,.83,.74,.84,.80,.93,1.02,1.02,.80,.73,.60,.55,.66,.53,.45],[0,.09,.135,.19,.255,.32,.38,.44,.54,.64,.69,.75,.81,.87,.93,1])
 up=smooth((h-cap)/.13)
 foot=smooth((.16-h)/.092)*np.exp(-((s-.32)/.11)**2)
 seam=.85*np.exp(-((s-.63-.055*(h-.56))/.026)**2-((h-.56)/.19)**2)
 return np.clip(np.maximum.reduce((up,foot,seam)),0,1)*smooth(s/.05)*smooth((1-s)/.14)
def top_chip(s,t):
 # Directional compression runs from the split crown forward and dies into the original face; local edge bites disturb unlike a catalogue sample.
 cut=smooth((s-shoulder(t)+.027)/.095)
 near_front=smooth((.51-t)/.51)*np.maximum(np.exp(-((s-.20)/.084)**2), .82*np.exp(-((s-.74)/.11)**2))
 return np.maximum(cut,near_front)
def pos(s,t,h,physical=True):
 s,t,h=np.broadcast_arrays(np.asarray(s,float),np.asarray(t,float),np.asarray(h,float));q=base.pos(s,t,h,physical);front=damage_front(s,h);fr=t**4;ff=(1-t)**5
 if physical:
  g=mphoto('coreA','h',s,np.maximum(h,t))[...,0];e=mphoto('exposedEdge','h',s,h)[...,0];chip=top_chip(s,t);ct=smooth((h-.48)/.52)
  # Real geometry breaks the continuous straight worked edge. A narrow directed shelf at s~.70 casts its own shadow with all material maps removed.
  side=front*(1.3+2.1*smooth((h-.45)/.28)+.9*tri(s,h)+5.3*(e-.46))
  q[...,2]+=ff*side
  scraped=np.maximum(0,1-np.abs(s-.69-.13*(t-.45))/.075)*np.maximum(0,1-np.abs(t-.43)/.36)
  q[...,1]+=(h**3)*chip*(4.1*(g-.53)+2.1*tri(s,t)-3.9*scraped)
  q[...,1]-=ff*ct*front*(.50+2.75*smooth((s-.60)/.21)+1.4*np.exp(-((s-.22)/.09)**2))
  # Swell in broken rear is not a casting texture; carrier face keeps metric scale and its original footprint.
  q[...,2]+=fr*smooth(h/.16)*smooth((1-h)/.14)*smooth(s/.12)*smooth((1-s)/.12)*(1.5*tri(s,h)+4.4*(mphoto('coreB','h',s,h)[...,0]-.50))
 return q
# The missing mortar area is offset toward its upper edge. 7-facet irregular inner boundary, cut through the whole bedding, not darkened paint. Radial parameter for the cap begins on that ring.
center=np.array([.377,.544]);dd=(base.patch-center)*[1,.58];ang=np.arctan2(dd[:,1],dd[:,0]);rr=np.linalg.norm(dd,axis=1);idx=np.argsort(ang);beta=np.linspace(-np.pi,np.pi,48,endpoint=False);outer=np.interp(beta,ang[idx],rr[idx],period=2*np.pi)
# Controlled irregular oblique perimeter including one abrupt little bereft lip. Varies only at named broken locations.
outer-=.027*np.exp(-((beta-1.69)/.09)**2)+.051*np.exp(-((beta+.61)/.18)**2);outer+=.012*np.exp(-((beta+2.15)/.20)**2)
patch=center+np.stack([outer*np.cos(beta),outer*np.sin(beta)/.58],axis=-1)
def inner(u):
 a=np.arctan2((u[:,1]-center[1])*.58,u[:,0]-center[0]);rad=np.interp(a,[-3.15,-2.64,-2.19,-1.58,-.98,-.46,.14,.81,1.20,1.92,2.53,3.15],[.035,.043,.041,.028,.035,.031,.039,.056,.044,.029,.040,.035]);return center+np.stack([rad*np.cos(a),rad*np.sin(a)/.58],axis=-1)
def crust(s,t,r,th):
 u,v=patch_uv(s,t);q=pos(s,t,1,True);g=mphoto('mortargrain','h',u,v)[...,0];f=tri(u,v);inside=smooth(r/.13)*(1-smooth((r-.70)/.30))
 # A chipped, dry sandy edge only loosely covers the scraped bed; one topographic ridge trails into the thin end, while the opposite lobe has sheared to a sharp step.
 edge=.68+1.15*smooth((s-.26)/.19)+.65*smooth((.55-t)/.14)
 wedge=1.20*inside+ .9*np.maximum(0,1-np.abs(t-.35-.18*s)/.13)*smooth((s-.16)/.12)*(1-smooth((s-.42)/.11))
 dust=4.15*(g-.48)+.73*f
 thickness=np.maximum(.53,edge+wedge+dust)
 q[...,1]+=-.57+th*(.57+thickness)
 # Undercut localized to the torn rim rather than uniform cylindrical walls.
 ref=np.stack([s-center[0],t-center[1]],axis=-1);ref=ref/np.maximum(np.linalg.norm(ref,axis=-1,keepdims=True),1e-5)
 reach=(1-smooth((1-r)/.105))*th*(.38+.50*np.exp(-((s-.46)/.16)**2));q[...,0]+=reach*ref[...,0];q[...,2]+=reach*ref[...,1]
 return q
