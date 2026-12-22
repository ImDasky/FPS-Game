"""Model brushed flatsawn stock as continuous fibre, growth, knots and checking. 0.5 mm / sample."""
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
from pathlib import Path
P=Path(__file__).parent
rng=np.random.default_rng(822)
H,W=3072,2560
y,x=np.indices((H,W),dtype='f')*.5
def field(a,b,xx=x,yy=y):
 return map_coordinates(rng.standard_normal((int(1536/b)+5,int(1280/a)+5),dtype='f'),(yy/b+2,xx/a+2),order=1,mode='reflect')
grain=y+4*field(196,100)+1.5*field(70,54)+.17*field(28,4)
eye=grain*0
for j in range(30):
 cx,cy=rng.uniform(15,1265),rng.uniform(0,1536)
 sl=np.s_[max(0,int(cy*2)-152):int(cy*2)+152,max(0,int(cx*2)-302):int(cx*2)+302]
 dx=x[sl]-cx;dy=y[sl]-cy
 r=rng.uniform(5,17)
 d=np.sqrt((dx/r*.63)**2+((dy+dx*.13)/r)**2)
 grain[sl]+=r*.85*np.tanh(dy/r*4)*np.exp(-.38*d*d)
 eye[sl]+=((d<1)*(.4+.27*np.sin(d*18)+.28*(d<.6))+.27*np.exp(-((d-1)*6)**2))
a=np.sqrt((grain%300-150)**2+(62+15*field(360,150))**2)
w=a*.215+field(150,32)*.42+.052*field(25,5)
band=np.exp(-((w%1-.71)/.13)**2)
fib=field(31,.64,x,grain);pores=field(4,.45,x,grain)
checks=np.clip((field(83,.54,x,grain)-1.72)*1.7,0,1)
marks=field(1,60,x+.09*y,y)
v=.89-.23*band-.44*eye+.086*fib+.058*pores-.4*checks+.026*marks+.07*field(120,18,x,grain)+.032*field(.5,.5)
v=np.clip(v,.16,1.18)
gray=np.clip(.15+field(164,14,x,grain)*.18+field(58,4,x,grain)*.11,0,.7)
def save(name,ch):
 Image.fromarray(np.uint8(np.clip(np.stack(ch,-1),0,255))).save(P/(name+'.png'))
save('larch',[v*(i*(1-gray)+gray*164) for i in (198,145,90)])
save('tooling',[134-44*band-93*checks-35*eye+18*fib+16*pores+8*marks,144+41*gray+17*fib+23*band+29*eye,gray*255])
