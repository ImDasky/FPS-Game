"""Forecourt coordinates are millimetres. Distance D increases away from doors, world Y = -D."""
import numpy as np
SINKS=[600,3000,5400,7800,10200]
STRIPE=[4735,7265,9335,11065]
BASINS=[(4560,3450,1170,380,12,-24.4),(7510,609,387,278,11,-22.9),(11520,640,336,203,10,-22.8),(450,578,384,246,10,-22.3),(9870,4460,663,221,8,-22.6),(5702,6830,935,314,9,-20)]
MIN=-5;MAX=14;ROWS=10
def unit(x):return np.clip(x,0,1)
def basin(x,d,b):
    a,z,w,h,depth,level=b
    return ((x-a+.04*w*np.sin(d*.026)+.018*w*np.cos(d*.14))/w)**2+((d-z+32*np.sin(x*.012)+.044*h*np.sin(x*.055)+12*np.cos(x*.021))/h)**2
def raw(x,d,fill=True):
    # Drainage swale and independently settled low areas
    value=-18-9.2*np.exp(-((d-2020)/1010)**2)+.00038*d
    value+=.68*np.sin(.0093*x+.008*d)+.59*np.sin(.017*d-.011*x)+.49*np.sin(x*.034+d*.050)*np.sin(x*.049-d*.003)+.13*np.cos(x*.173+d*.081)
    if fill:
        for b in BASINS:
            if np.min(x)<b[0]+b[2]*1.7 and np.max(x)>b[0]-b[2]*1.7 and np.min(d)<b[1]+b[3]*2 and np.max(d)>b[1]-b[3]*2:
                value-=b[4]*unit(1.13-basin(x,d,b)*.85)**1.15
    for a in SINKS:
        value+=(-28.7-value)*unit((651-np.abs(x-a))/112)*unit((334-np.abs(d-2020))/211)
    return -18+(value+18)*unit((d-165)/230)
def sample(i,j):
    step=10 if i in range(0,11) and j<5 else 25
    cut=(i*1200+600 in SINKS) and j==1
    u=np.unique(np.r_[2,5,10,np.arange(step,1200,step),1190,1195,1198])
    v=np.unique(np.r_[2,5,10,np.arange(step,1100,step),1090,1095,1098])
    x,d=np.meshgrid(u+1200*i,v+1100*j)
    y=raw(x,d)
    if cut:
        q=np.maximum(abs(x-(i*1200+600))-500,abs(d-2020)-100)
    else:q=9999
    edge=np.minimum(np.minimum(np.minimum(x%1200,1200-x%1200),np.minimum(d%1100,1100-d%1100)),abs(q))
    e=np.random.default_rng(99211+i*43+j).random(x.shape)
    damage=unit((10-edge+5*np.cos(d*.057+x*.023)+4*np.sin(x*.079+d*.115)+6*(e-.43))/12)
    height=y-(.7+5*damage)*damage*unit((d-160)/60)
    return x,d,height,cut
def water(x,d,y):
    # Clip a horizontal plane against actual floor elevations. Keep only cells inside the specified basin.
    out=[]
    for b in BASINS:
        if x.min()>b[0]+2*b[2] or x.max()<b[0]-2*b[2] or d.min()>b[1]+2*b[3] or d.max()<b[1]-2*b[3]:continue
        wet=(y<b[5])&(basin(x,d,b)<1.3)
        mask=wet[1:,1:]|wet[1:,:-1]|wet[:-1,1:]|wet[:-1,:-1]
        if mask.any():out.append((mask,b[5]))
    return out
