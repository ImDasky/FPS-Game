"""Unlit steel fields in the local frame. Used by the jamb, boot, and returned faces."""
import numpy as np,sys
from pathlib import Path
from scipy.ndimage import gaussian_filter,map_coordinates
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parents[1]))
from brick.skin import rnd
from history.lab.build import save,smooth,c,mix
from response.signals import srgb,sat,slope
from junction.model import recipe
def paint(folder,key,w,h,base):
    # Sample the section at half millimetre pitch. Use physically separate damage and deposition.
    Z,X=(np.indices((2*h,2*w),dtype='f')+.5)*.5
    def f(stream,dx,dz=None):
        dz=dz or dx
        g=rnd((stream,key)).standard_normal((int(h/dz)+6,int(w/dx)+6),dtype='f')
        return map_coordinates(g,[Z/dz+2,X/dx+2],order=1)*1.43
    fine=f('grit',.61);medium=f('flake',3.5,5);macro=f('stock',21,64)
    edge=np.minimum(X,w-X);stress=1.34*np.exp(-edge/2.7)+.26*np.exp(-edge/9)
    ring=X*0;streak=X*0
    if key[1:] in ('lip','boot'):
        for z in recipe()['anchors']:
            if key.endswith('boot'):z-=7
            dx=X-(37 if key[0]=='L' else 36)
            d=np.hypot(dx,Z-z)
            ring+=np.exp(-((d-12.3)/2.7)**2)
            streak+=np.exp(-((dx+6+medium*.44)/3.6)**2)*smooth((z-Z-9)/5)*smooth((Z-z+105+9*macro)/79)
    scuff=smooth(1-np.abs(Z-(230 if h<400 else 1030))/115)*smooth((f('rub',41,.66)-.74)*2.2)
    stress+=.59*ring+.98*scuff+.25*macro+.32*medium+.19*fine
    total=smooth((stress-.69)*2.91);bare=smooth((stress-1.08)*2.63)*total
    rust=smooth((medium+.34*macro+.31*fine+.2)*1.45)*bare
    pigment=base*np.clip(.96+.057*macro+.021*fine+.03*medium,.48,1.52)[...,None]
    pigment=mix(pigment,c(151,106,62),total)
    pigment=mix(pigment,c(159,150,131),bare)
    pigment=mix(pigment,c(129,55,23),sat(rust+.36*streak))
    rough=sat(.414+.046*fine+.04*macro+.124*total-.148*bare+.32*rust+.14*streak)
    save(folder,key+'-base',srgb(pigment))
    save(folder,key+'-normal',slope(-.104*total+.047*rust+.019*fine+.026*medium,.5)*.5+.5)
    save(folder,key+'-response',np.stack([rough,np.zeros_like(X),bare-rust],axis=2))
if __name__=='__main__':
    for k in ('L','R'):
        for p,w,h,color in [('lip',73,2400,c(46,97,100)),('boot',73,330,c(183,117,39)),('core',220,2400,c(44,92,95))]:
            paint(Path(sys.argv[1]),k+p,w,h,color)
