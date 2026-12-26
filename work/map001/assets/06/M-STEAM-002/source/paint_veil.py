"""Original folded cold-air opacity atlas. No scans or noise. Each projection is
a stack of deliberately tapering, splitting density ridges, not a generic puff."""
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]/'production'/'TEX_URB_FellCondensation_Opacity.png'
W,H=96,192
def smooth(a,b,v):
 x=np.clip((v-a)/(b-a),0,1);return x*x*(3-2*x)
def bell(dx,s):return np.exp(-.5*(dx/s)**2)
def profile(k):
 u=(np.arange(W)+.5)/W;v=(np.arange(H)+.5)/H
 x,y=np.meshgrid(u,1-v)
 # y in [0,1] from the physical ribbon root to the dispersing tip.
 bends=[(-.10,.21,-.13),(.08,-.18,.23),(-.05,.15,.20)][k]
 a,b,c=bends
 center=.5+a*smooth(.02,.27,y)+b*smooth(.20,.58,y)+c*smooth(.57,.93,y)
 breath=smooth(0,.09,y)*(1-smooth(.63,.995,y))
 width=.034+.054*y+.033*smooth(.45,.79,y)
 core=bell(x-center,width) *(.54+.27*np.cos((y*.73+k*.09)*np.pi)**2)
 # A braid rolls off the main ribbon into diffusion, with staggered endpoints.
 split=(.13+.06*k)*smooth(.15,.8,y)*(1. if k!=1 else -1.)
 flank=.34*bell(x-center-split,width*(.63+.32*y))*smooth(.17,.59,y)*(1-.7*smooth(.64,1,y))
 seam=.24*bell(x-center+.024+.055*y,width*(.4+.2*y))*smooth(.08,.36,y)*(1-smooth(.47,.91,y))
 skirt=.13*bell(x-center-.014,.095+.105*y)*(1-.42*y)
 rho=(core+flank+seam+skirt)*breath*smooth(0,.10,x)*(1-smooth(.90,1,x))
 out=np.zeros((H,W,4),np.uint8);out[:,:,:3]=255;out[:,:,3]=np.rint(np.clip(rho,0,1)*245).astype(np.uint8)
 out[[0,-1],:,3]=0;out[:,[0,-1],3]=0
 guard=np.zeros((H,128,4),np.uint8);guard[:,:,:3]=255;guard[:,16:112,:]=out
 return guard
img=np.concatenate([profile(k) for k in range(3)],axis=1)
Image.fromarray(img,'RGBA').save(P,optimize=True,compress_level=9)
