"""Project-original periodic 80 mm mineral skin, no scan provenance claims.
Packed RGB: calibrated relief / roughness / exposed mineral tone."""
from pathlib import Path
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parents[1];n=384
ys,xs=np.mgrid[:n,:n]/n;t=2*np.pi
rng=np.random.default_rng(32891)
# Long winding foliated bands, rather than independent white-noise speckles.
warp=ys+.052*np.sin(t*xs)+.019*np.sin(t*(2*xs+.11*np.sin(t*ys)))+.011*np.sin(t*(4*xs-ys))
lam=(.5+.5*np.cos(t*(11*warp+.07*np.sin(t*3*xs))))**9
fine=.00006*np.sin(t*(49*warp+2*xs))+.000025*np.sin(t*(27*xs-14*ys))
height=.00011*(.5-lam)+fine
rough=.68+.08*lam+.04*np.sin(t*(2*ys-xs))
tone=.55-.17*lam+.075*np.sin(t*(4*warp+xs))+.035*np.sin(t*(3*xs+2*ys))
wrap=lambda v:(v+.5)%1-.5
# Flattened slender mineral grains collect along the bedding; calibrated
# connected clusters have relief, diffuse tone and roughness correlation.
for k in range(460):
    x,y=rng.random(2);a=rng.uniform(.0025,.014);b=rng.uniform(.0014,.0041)
    dx,dy=wrap(xs-x),wrap(ys-y);angle=.22*np.cos(t*x)+.06
    u,v=dx*np.cos(angle)+dy*np.sin(angle),dy*np.cos(angle)-dx*np.sin(angle)
    d=(u/a)**2+(v/b)**2
    body=np.maximum(0,1-d)**1.7
    sign=-1 if k%6==0 else 1
    height+=sign*rng.uniform(.000028,.00009)*body
    tone+=sign*.09*body;rough+=.06*body
z=np.stack([height/.00048+.52,rough,tone],axis=-1)
Image.fromarray(np.uint8(np.clip(z,0,1)*255+.5)).save(r/'source/SlateSkin_80mm.png',optimize=True)
