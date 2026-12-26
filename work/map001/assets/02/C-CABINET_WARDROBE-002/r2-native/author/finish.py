"""Original role-specific small atlas, not a scan. Restrained handling and brush response:
true formed metal comes from mesh; no material simulates folds or the recessed mouths."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'production/Map001/Props/C-CABINET_WARDROBE-002/textures'; OUT.mkdir(parents=True,exist_ok=True)
N=1024;S=256;yy,xx=np.mgrid[0:S,0:S];x=(xx+.5)/S;y=(yy+.5)/S
C=np.empty((N,N,3),np.uint8);nor=np.empty_like(C);M=np.zeros((N,N),np.uint8);R=M.copy();AO=np.full_like(M,255)
def loadfont(f,s):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+f+'.ttf',s)
for t in range(16):
 col,row=t%4,t//4;sl=np.s_[row*S:(row+1)*S,col*S:(col+1)*S]
 edge=np.clip(np.minimum.reduce([x,1-x,y,1-y])/.10,0,1)
 # Sparse fabrication-origin fine waves, directional unlike white-noise grain.
 # Enamel color contrast deliberately millimetric in roughness not silver random chips.
 wave=(.52*np.sin(2*np.pi*(x*9.1+.42*np.sin(y*6.2)))+.32*np.cos(2*np.pi*(y*5.4+x*.5))+.16*np.sin(2*np.pi*(y*29.2-x*1.6)))
 if t in [0,1,4,5,6,7,15]:
  shade=np.array([104,116,110],float) if t!=1 else np.array([98,111,105],float)
  broad=1.85*np.sin(np.pi*x)*np.sin(np.pi*y)+.55*wave
  if t in [4,5,6,7,15]:
   # The modest vertical wipe is restricted to the fan beneath the three central hand positions.
   wipe=np.exp(-((x-.50)**2/.009+(y-.46)**2/.25))*(.55+.45*np.sin(7*y+1.9*t)**2)
  else:wipe=np.zeros_like(x)
  base=shade[None,None,:]+broad[:,:,None]+np.array([.8,1.,.98])*wipe[:,:,None]
  rough=.535+.023*wave-.041*wipe;metal=0; dh=.00055*wave
 elif t in [2,14]:
  if t==2: tone=[149,153,147];metal=.89;rough0=.34
  else:tone=[142,135,112];metal=.78;rough0=.46
  # A finite fine mill grain follows the pull, and three hand patches locally buff its centre.
  brush=.52*np.sin(yy*.71+.28*np.sin(xx*.05))+.23*np.sin(yy*1.94+.17*np.cos(xx*.12))+.25*np.sin(yy*.23+.22*np.cos(xx*.06))
  hand=np.exp(-((x-.47)**2/.065+(y-.47)**2/.14))*.75
  base=np.array(tone)[None,None,:]+(.74*brush+hand)[:,:,None];rough=rough0+.047*brush-.055*hand;dh=.00047*brush
 elif t in range(8,13):
  shade=np.array([200,194,174],float);paper=.41*np.sin(xx*.58+np.sin(yy*.53))+.22*np.sin(yy*1.35+xx*.02)
  base=shade[None,None,:]+(.86*paper-1.2*(1-edge))[:,:,None];rough=.72+.017*paper;metal=0;dh=.00045*paper
 elif t==13:
  blackbrush=np.sin(yy*.67+np.sin(xx*.16))*np.sin(np.pi*y)
  base=np.array([56,59,54])[None,None,:]+blackbrush[:,:,None]*.55;rough=.745+.022*blackbrush;metal=0;dh=.00035*blackbrush
 else:
  base=np.array([74,78,73])[None,None,:]+wave[:,:,None]*1.2;rough=.61+.018*wave;metal=.09;dh=.00045*wave
 # Derive bounded tangent normals from the same physical microfinish, not an RGB noise mask.
 gy,gx=np.gradient(dh);vx=-gx*4;vy=gy*4;den=np.sqrt(vx*vx+vy*vy+1)
 nor[sl]=np.round(np.stack([vx/den,vy/den,1/den],2)*127.5+127.5).clip(0,255).astype(np.uint8)
 C[sl]=np.rint(base).clip(0,255).astype(np.uint8); R[sl]=np.round(rough*255).clip(0,255).astype(np.uint8);M[sl]=int(round(metal*255))
img=Image.fromarray(C)
# Physical paper labels in their own surfaces. Lettering, rules and design original; use the
# free DejaVu Sans family locally for conservative legibility. Font is rasterized, not distributed.
for k,title in enumerate(['SURVEYS','LAND USE','ELEVATIONS','ARCHIVE','REVISIONS']):
 t=8+k;ox=t%4*S;oy=t//4*S
 badge=Image.new('RGBA',(730,250),(0,0,0,0));d=ImageDraw.Draw(badge)
 d.line([(50,116),(682,116)],fill=(96,92,77,192),width=3)
 d.text((46,31),f'{k+1:02d}   /   VELIN',font=loadfont('DejaVuSans',40),fill=(63,69,64,255))
 d.text((48,137),title,font=loadfont('DejaVuSansCondensed',58),fill=(54,64,58,255))
 resize=badge.resize((232,232),Image.Resampling.LANCZOS);img.paste(resize,(ox+12,oy+12),resize)
files={'BaseColor':img,'NormalGL':Image.fromarray(nor),'Roughness':Image.fromarray(R),'Metallic':Image.fromarray(M)}
for ch,im in files.items():im.save(OUT/f'Velin_{ch}.png',optimize=True)
print({p.name:p.stat().st_size for p in OUT.glob('*.png')})
