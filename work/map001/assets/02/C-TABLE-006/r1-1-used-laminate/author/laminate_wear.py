"""Original restrained unique use marks on actual registered pressed-sheet laminate. No random noise or fake scans; metric ring/scuff masks only."""
import numpy as np,json
from PIL import Image
from pathlib import Path
from scipy.ndimage import map_coordinates
from geometry import P,A,O
W,H=2048,1356;xx=(np.arange(W)+.5)/W*.948-.474;zz=(1-(np.arange(H)+.5)/H)*.628-.314;X,Z=np.meshgrid(xx,zz)
base=P/'Map001/Props/C-TABLE-005/textures'
def src(n,mode='RGB'):
 a=np.asarray(Image.open(base/n).convert(mode),dtype=float);h,w=a.shape[:2]
 u=(X/.48)%1*w;v=(1-(Z/.48)%1)*h
 if a.ndim==2:return map_coordinates(a,[v,u],order=1,mode='wrap')
 return np.stack([map_coordinates(a[:,:,k],[v,u],order=1,mode='wrap')for k in range(a.shape[2])],axis=-1)
def write(n,a):
 q=A/'textures'/(n+'.png');Image.fromarray(a).save(q);return 'Map001/Props/C-TABLE-006/textures/'+q.name
def ring(cx,cz,r,w,strength,phase):
 x=X-cx;z=Z-cz;ang=np.arctan2(z,x);r0=r+.0008*np.sin(3*ang+phase)+.0004*np.sin(7*ang-.3)
 radial=np.sqrt(x*x+z*z)
 # broken residue bands follow actual cup-base geometry; angular fading follows wiping, not noise.
 coverage=np.clip(.48+.42*np.cos(ang+phase)+.15*np.cos(4*ang-.7),0,1)
 return strength*coverage*np.exp(-((radial-r0)/w)**2)
ring_a=ring(-.182,.108,.0364,.0017,.84,.54);ring_b=ring(.137,-.102,.0318,.0012,.26,1.46);cup=np.maximum(ring_a,ring_b)
def scratch(x0,z0,x1,z1,width,amount):
 dx=x1-x0;dz=z1-z0;t=np.clip(((X-x0)*dx+(Z-z0)*dz)/(dx*dx+dz*dz),0,1)
 d=np.hypot(X-(x0+t*dx),Z-(z0+t*dz));fall=(np.sin(np.pi*t))**.65
 return np.exp(-(d/width)**2)*fall*amount
# Directed abrasions occur in a bounded tray-placement area near accessible edge; sparse, not all-over grit.
sc=np.maximum.reduce([
scratch(.217,.171,.300,.211,.00042,.48),
scratch(.226,.159,.283,.185,.00033,.35),
scratch(.244,.152,.318,.191,.00037,.40),
scratch(.199,.179,.256,.208,.00028,.24),
scratch(.263,.179,.323,.212,.00029,.25),
scratch(-.319,-.168,-.265,-.147,.00035,.24),
scratch(-.302,-.178,-.250,-.157,.00028,.19)])
stock=src('Elsen_PressedSheet_BaseColor.png');tone=stock@np.array([.2126,.7152,.0722]);col=np.array([172.,163.,142.])+(tone-tone.mean())[:,:,None]*2.0
col-=cup[:,:,None]*np.array([11.,13.,16.]);col+=sc[:,:,None]*np.array([11.,10.,8.])
ar=src('Elsen_PressedSheet_ARH.png');rough=ar[:,:,1]/255.;rough=np.clip(rough+.075*sc-.034*cup,0,1)
normal=src('Elsen_PressedSheet_NormalGL.png')/127.5-1
# Physically tiny directed scuff height field, 15 micrometres max; no displaced table silhouette.
height=-.000015*sc
gz,gx=np.gradient(height,-.628/H,.948/W);normal[:,:,0]-=gx;normal[:,:,1]-=gz
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
new={'base':write('Linton_UsedIvory_UniqueLaminate_BaseColor',np.uint8(np.clip(col,0,255).round())),'rough':write('Linton_UsedIvory_UniqueLaminate_Roughness',np.uint8(np.clip(rough*255,0,255).round())),'normal':write('Linton_UsedIvory_UniqueLaminate_NormalGL',np.uint8(np.clip((normal+1)*127.5,0,255).round())),'ao':write('Linton_UsedIvory_UniqueLaminate_AO',np.uint8(np.clip(ar[:,:,0],0,255).round()))}
metrics={'scope':'Actual original physically small unique directed wear atop existing exact registered pressed-sheet source maps. No random noise, fake new scans or geometry displacement claim. Two wiped ring residue patterns; bounded directionally worn tray scuffs.','dimensions_px':[W,H],'physical_top_area_m':[.948,.628],'ring_radius_m':[.0364,.0318],'maximum_scuff_height_m':float(np.max(np.abs(height))),'max_ring_color_delta_srgb':float((cup*16).max()),'cup_affected_area_percent':float((cup>.12).mean()*100),'scuff_affected_area_percent':float((sc>.08).mean()*100),'normal_max_angular_change_claim':'Local physically tiny scuff-gradient only; original source micro normal retained.'}
(O/'actual-unique-laminate-masks.json').write_text(json.dumps(metrics,indent=2)+'\n');return_value=new
