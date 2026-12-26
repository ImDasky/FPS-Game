"""Original reed-pulp fiber fields, compression and one original two-ink maker's stamp. No external content."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import json,math,random
P=Path(__file__).resolve().parents[1];D=P/'production'/'maps';D.mkdir(parents=True,exist_ok=True)
# simple single-stroke scaleable letterforms drawn for this fictional paper supplier
font={'S':[(1,0),(0,0),(0,.49),(1,.49),(1,1),(0,1)],'E':[(1,0),(0,0),(0,1),(1,1),None,(0,.50),(.8,.50)],
'L':[(0,0),(0,1),(1,1)],'V':[(0,0),(.49,1),(1,0)],'A':[(0,1),(.46,0),(.59,0),(1,1),None,(.19,.68),(.81,.68)],
'G':[(1,.19),(.85,0),(.17,0),(0,.16),(0,.82),(.18,1),(.85,1),(1,.83),(1,.55),(.53,.55)],
'I':[(.50,0),(.5,1)],'N':[(0,1),(0,0),(1,1),(1,0)],'0':[(.2,0),(.8,0),(1,.2),(1,.8),(.8,1),(.2,1),(0,.8),(0,.2),(.2,0)],'4':[(.83,1),(.83,0),(0,.70),(1,.70)],' ':[]}
def word(draw,txt,x,y,h,w,stroke):
 for c in txt:
  pts=[]
  for p in font[c]+[None]:
   if p is not None:pts.append((round(x+p[0]*w),round(y+p[1]*h)))
   elif pts:
    if len(pts)>=2:draw.line(pts,fill=255,width=stroke,joint='curve')
    pts=[]
  x+=w*1.52
def field(N,seed,density):
 r=random.Random(seed);a=Image.new('L',(N,N),128);draw=ImageDraw.Draw(a)
 for i in range(int(N*N*density)):
  x=r.uniform(-5,N);y=r.uniform(-5,N)
  ang=r.triangular(-1.38,1.38,.19);l=r.triangular(1.2,9.1,2.3)*(N/1024)**.35
  dx,dy=l*math.cos(ang),l*math.sin(ang)
  draw.line([(x,y),(x+.52*dx,y+.52*dy+r.uniform(-.7,.7)),(x+dx,y+dy)],fill=r.choice([94,106,115,121,137,142,150,159]),width=1)
 return a
def create(name,N,base,seed,inked):
 r=random.Random(seed);fib=field(N,seed,.097);F=(np.asarray(fib,dtype=np.float32)-128)/42
 # Smooth stock formation from differently flattened formed pulp flocks, not full-frame white noise.
 low=Image.new('L',(N//4,N//4),128);bl=ImageDraw.Draw(low)
 for j in range(330):
  x,y=r.uniform(-25,N/4),r.uniform(-10,N/4);w,h=r.uniform(5,25),r.uniform(1,6)
  bl.ellipse((x,y,x+w,y+h),r.choice([113,118,122,129,132,136,140]))
 B=(np.asarray(low.filter(ImageFilter.GaussianBlur(2)).resize((N,N),Image.Resampling.BICUBIC),np.float32)-128)/15
 yy,xx=np.mgrid[0:N,0:N];u=(xx/(N/2))%1;v=(1-yy/(N/2))%1
 # shallow manufacturing draw and lightly burnished paper at the four actual crease lines
 shallow=.10*np.cos((u+.0018*np.sin(v*2*np.pi))*2*np.pi*56)*np.maximum(0,1.0-abs(v-.608)*3.1)
 ird=np.maximum(0,1-abs(v-.608)*55);ink=np.zeros((N,N),np.float32)
 if inked:
  im=Image.new('L',(N*2,N*2));d=ImageDraw.Draw(im);n=N*2
  def coord(side,x,y):return((side%2+x)*n/2,(1-(side//2+y)*.5)*n)
  def xy(side,x,y):return tuple(map(round,coord(side,x,y)))
  # panel0 lower left maker stamp: a hand-drawn woven-seam emblem, design word and lot.
  sx,sy=xy(0,.095,.315);f=n/2048; W=lambda k:max(1,round(k*f))
  for j in range(3):
   a=sx+j*W(5);d.line([(a,sy+W(20)),(a+W(8),sy),(a+W(12),sy+W(20)),(a+W(20),sy)],fill=242,width=W(3))
  word(d,'SELVAGE',sx+W(38),sy,W(18),W(11),W(2));word(d,'LINEN 04',sx+W(39),sy+W(27),W(10),W(5),W(2))
  # Two modest upright handling arrows, not a military mark.
  for ax in (.70,.76):
   px,py=xy(1,ax,.27);d.line([(px,py),(px,py-W(43))],fill=246,width=W(5));d.polygon([(px-W(9),py-W(32)),(px,py-W(46)),(px+W(9),py-W(32))],fill=246)
  # plain blue mill rule segmented rather than dirt spread uniformly
  a,b=xy(2,.12,.21),xy(2,.36,.21);d.line([a,b],fill=205,width=W(3))
  ink=np.asarray(im.resize((N,N),Image.Resampling.LANCZOS),np.float32)/255
  ink*=np.clip(.92-.09*np.maximum(0,F*1.3+B*.22),.68,.94)
 stock=np.array(base,np.float32)[None,None,:]+(3.35*F+2.85*B+1.3*shallow-.9*ird)[:,:,None]*np.array([1,.86,.66])
 stock=stock*(1-ink[:,:,None])+np.array([55,64,61])*(ink[:,:,None])
 Image.fromarray(np.uint8(np.clip(np.rint(stock),0,255))).save(D/f'{name}_Color.png',optimize=True)
 R=np.rint(np.clip(204+7*F+5*B-9*ird-8*ink,167,224)).astype('uint8')
 Image.fromarray(R).resize((512,512),Image.Resampling.LANCZOS).save(D/f'{name}_Rough.png',optimize=True)
 height=(.8*F+.9*B+1.4*shallow-.27*ird); g,h=np.gradient(height);gain=.11
 normal=np.stack((-h*gain,-g*gain,np.ones_like(g)),axis=-1);normal/=np.linalg.norm(normal,axis=2,keepdims=True)
 Image.fromarray(np.uint8(np.rint((normal*.5+.5)*255))).resize((512,512),Image.Resampling.LANCZOS).save(D/f'{name}_Normal.png',optimize=True)
if __name__=='__main__':
 create('Outer',1024,[164,137,100],410,True)
 create('Inner',512,[172,147,112],847,False)
 # Kraft paper tape shares the quiet fiber response of its backing, but is a discrete physical strip.
 print('Independent original outside/inside colors, roughness and normal fields emitted.')
