"""Synthesize original physical surface maps, including aggregate, mortar, rubber, paint and metal."""
from terrain import *
import json,math
from pathlib import Path
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent/'data';P.mkdir(exist_ok=True)
def png(name,img):
    Image.fromarray(np.clip(img,0,255).astype('uint8')).save(P/(name+'.png'),compress_level=2)
def init(w,h,n,m,seed):
    global R,X,Y,rnd,N
    rnd=np.random.default_rng(seed)
    Y,X=np.indices((m,n),dtype='f');Y=(Y+.5)*np.float32(h/m);X=(X+.5)*np.float32(w/n)
    def N(a,b=None):
        b=b or a
        q=rnd.standard_normal((int(h/b+5),int(w/a+5)),dtype='f')
        return map_coordinates(q,[Y/b+1,X/a+1],order=1)*1.42
def mix(a,b,x):return a+(np.asarray(b,dtype='f')-a)*unit(x)[...,None]
def save(n,a,b,c,d):
    png(n+'-color',a);png(n+'-data',np.stack([b,c,d],2)*255)
def aggregate():
    # One metre fine relief, continuous at tile edges
    init(1024,1024,1536,1536,554)
    def periodic(q):
        a=rnd.standard_normal((q,q),dtype='f');return map_coordinates(a,[X/1024*q,Y/1024*q],mode='grid-wrap',order=1)*1.48
    mid=periodic(178);g=periodic(740);micro=periodic(1250);broad=periodic(42)
    core=unit((mid+.26*g+.13*broad-.98)*3)
    pits=unit((-g-.2*mid-1.48)*3);grain=unit((g+.52*micro-1.25)*3)
    data=np.stack([.62-.23*core+.17*core*broad-.14*pits-.12*grain+.081*micro+.057*g,.65-.19*core+.09*g+.12*pits,.55-.23*core-.32*pits+.06*mid+.07*micro+.07*g+.12*grain],2)*255
    png('aggregate',data)
def pavement():
    w=300;h=275
    images=[np.zeros((h*ROWS,w*(MAX-MIN),3),'uint8') for _ in range(2)]
    for i in range(MIN,MAX):
        for j in range(ROWS):
            init(1200,1100,w,h,27966+i*43+j)
            x=X+1200*i;d=Y+1100*j
            fine=rnd.standard_normal(X.shape,dtype='f');small=N(8);mid=N(26);big=N(144);age=N(375)
            grade=raw(x,d);gap=np.minimum(np.minimum(X,1200-X),np.minimum(Y,1100-Y))
            if i*1200+600 in SINKS and j==1:
                gap=np.minimum(gap,np.abs(np.maximum(abs(X-600)-500,abs(Y-920)-100)))
            rim=np.exp(-gap/24);chips=unit((.8*np.exp(-gap/16)+.21*mid+.22*small+.11*fine-.62)*4)
            # Contraction fissure with changing aperture. Some panels remain intact.
            crack=0
            if rnd.random()<.37 or (i,j)==(4,1):
                m=rnd.uniform(.44,1.3);dist=(Y-.46*1100)-(X-563)*m
                dist+=N(145)*37+N(29)*7+N(10)*3+small*1.6
                crack=unit((5.4-np.abs(dist))/4)*unit((rnd.uniform(585,1260)-X)/120)
            stain=unit(.46+.34*mid+.2*small+.12*fine+.22*big)*rim
            wet=unit(.15+.052*big+.13*age+.24*rim+.38*np.exp(-((d-2020)/454)**2)+.14*small+.06*fine-.18)
            for b in BASINS:
                if abs(x.mean()-b[0])<1800+b[2] and abs(d.mean()-b[1])<1600+b[3]:
                    wet=np.maximum(wet,unit((b[5]-grade+6)/7+.087*mid+.045*fine)*unit(1.9-basin(x,d,b)))
            for a in (338,7440,11460):wet=np.maximum(wet,unit(1-d/1100+.09*small)*np.exp(-((x-a+45*mid)/167)**2))
            k=rnd.uniform(.91,1.06)
            paint=0
            for a in STRIPE:
                if abs(a-x.mean())>690:continue
                stripe=abs(x-a+2.1*small+.85*fine);dist=(d-630)%772
                paint=np.maximum(paint,unit((40-stripe)/4)*unit((325-abs(dist-326)+2*small)/5)*unit((gap-6)/8)*unit((.62+.19*mid+.22*small+.14*big+.25*fine-.26*rim)*2.1))
            # Turning tracks, grit lines and patchy worn centers
            rubber=0
            for a,b in [(5530,-.000058),(6450,-.000058),(9880,.000034),(10590,.000034)]:
                dx=(x-a-b*(d-200)**2)*.93+1.4*small
                bands=np.where((abs(dx)%34)>28,.23,1)*np.where((d+.44*abs(dx))%68<9,.20,1)
                rubber=np.maximum(rubber,unit((110-np.abs(dx))/43)*(.31+.39*bands)*unit(.57+.18*big+.12*mid+.21*fine)*unit(d/1180))
            dry=np.array([137,133,124],'f')*(k+.032*big+.027*mid+.039*small+.065*fine+.02*age+.032*N(112,7))[...,None]
            dry=mix(dry,[99,93,84],chips*.8);dry=mix(dry,[60,54,47],stain*.73)
            dry=mix(dry,np.array([229,165,65],'f')*(1+.09*small+.04*big+.07*fine)[...,None],paint)
            dry=mix(dry,[36,35,33],rubber*.76);dry=mix(dry,[45,39,33],crack*.83)
            dry*=1-.39*wet[...,None]
            rough=unit(.74+.05*mid+.056*fine-.14*paint-.54*wet-.17*rubber)
            bump=unit(.64-.51*crack-.28*chips+.11*paint+.06*fine+.047*small)
            for img,a in zip(images,[dry,255*np.stack([rough,wet,bump],2)]):
                img[j*h:(j+1)*h,(i-MIN)*w:(i-MIN+1)*w]=np.clip(a,0,255).astype('uint8')
    for k,img in zip(['color','data'],images):png('yard-'+k,img)
if __name__=='__main__':pavement();aggregate()
