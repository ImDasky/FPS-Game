"""Author non-periodic cast patina and roughness from the real retained, project-authored zinc source. No random dirt field. Takes the registered original texture directory and output root."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
root,base=map(Path,sys.argv[1:3]);n=640
e=root/'production/finish';e.mkdir(exist_ok=True,parents=True)
# Map top physical footprint -0.35..+.35m around the local plate; original zinc maps still supply local surface structure.
arr=lambda f:np.asarray(Image.open(base/f).convert('L').resize((n,n),Image.Resampling.LANCZOS),float)/255.
Y,X=np.mgrid[0:n,0:n];x=(X+.5)/n-.5;y=.5-(Y+.5)/n;s=np.maximum(abs(x),abs(y))
basefield=arr('TEX_URB_Zinc_Weathered_001_BaseColor.png');rough=arr('TEX_URB_Zinc_Weathered_001_Roughness.png')
bn=(basefield-np.mean(basefield))/max(np.std(basefield),.035);rn=(rough-np.mean(rough))/max(np.std(rough),.035)
# Drainage staining confined to sheltered edges; broad asymmetrical heel sweep across the walk; the four corners retain the patina. All deterministic.
border=np.exp(-((s-.423)/.048)**2);corner=(abs(x*y)*5.5)**1.55
sweep=np.exp(-((.88*x-.39*y-.025)/.20)**2)*(1-np.exp(-((s-.45)/.06)**2));edge=np.clip((np.clip(s-.435,0,1)/.06),0,1)
macro=gaussian_filter(bn,15);soft=gaussian_filter(rn,4);grain=np.clip(bn,-2.7,2.7)
stain=np.clip(.14+border*.41+corner*.50-.20*sweep+macro*.17+soft*.06,0,.7)
lum=55+20*sweep-15*border+7*edge+grain*3.3+macro*8
cold=np.stack((lum*.987,lum,lum*1.01),2)
oxide=np.stack((lum*.96+18,lum*.78+7,lum*.62+6),2)
rgb=np.clip(cold*(1-stain[:,:,None])+oxide*stain[:,:,None],10,145)
Image.fromarray(rgb.astype('uint8')).save(e/'Lindenfold_face_base.jpg',quality=94,subsampling=0)
rgh=np.clip(.76+.12*stain-.14*sweep+rn*.044,.48,.92)
Image.fromarray(np.rint(rgh*255).astype('uint8')).save(e/'Lindenfold_face_rough.png',optimize=True)
print('authored map range',rgb.min(),rgb.max(),rgh.min(),rgh.max())
