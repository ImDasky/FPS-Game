"""Original Fenside 47 coating, printed civic address, gasket and formed-metal UV zones.
No sourced image or font. Color, roughness, signed normal and metallic have distinct physical roles."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1];dest=root/'project/Map001/Props/B-MAILBOX-001/textures'
W=H=1024;y,x=np.mgrid[:H,:W];u=(x+.5)/W;v=1-(y+.5)/H
face=u<.575;shell=(u>=.575)&(u<.798);hardware=(u>=.798)&(u<.922);liner=(u>=.922)&(u<.963);gasket=u>=.963
# Cast-coated metal: reflected light is dielectric except on intentionally bare trims.
rgb=np.zeros((H,W,3),float);rough=np.zeros((H,W),float);metal=np.zeros((H,W),float);height=np.zeros_like(rough)
for zone,col,rg,mt in [(face,[67,87,83],113,0),(shell,[54,71,69],120,0),(hardware,[154,155,146],91,250),(liner,[44,48,46],157,0),(gasket,[32,36,34],193,0)]:
 rgb[zone]=col;rough[zone]=rg;metal[zone]=mt
X=((u-.015)/.55-.5)*384;Y=(v-.025)/.95*373
# Localized meniscus and hand-polished patch where the right-hand door pull stands proud.
base=np.exp(-((X-97)/24.)**4-((Y-187)/8.5)**2)*face
contact=np.exp(-((X-95)/17.)**4-((Y-178.8)/4.1)**2)*face
rough+=base*6-contact*31
for k in range(3):rgb[:,:,k]+=-base*(2,3,2)[k]+contact*(2,3,2)[k]
# Small downward coherent run under one exposed rivet. Second rivet deliberately stays clean.
drips=(np.exp(-((X+153.8-.55*np.sin((Y-291)/10))/1.17)**2)*np.exp(-((Y-291)/7.)**2)+.35*np.exp(-((X+154.4)/1.7)**2-((Y-286)/9.)**2))*face
rough+=drips*9
for k in range(3):rgb[:,:,k]-=drips*(8,9,8)[k]
# Printed grade marker and original address typography, authored as smooth metric strokes in a local oversample.
S=5;ox,oy,w,h=40,290,400,380
def texpt(x,y):return (((.015+.55*(x/384+.5))*W-ox)*S,((1-(.025+.95*(y/373)))*H-oy)*S)
im=Image.new('L',(w*S,h*S),0);draw=ImageDraw.Draw(im)
def path(pts,tt):
 loc=[texpt(*p) for p in pts];width=max(1,round(tt*(W*.55/384+H*.95/373)*.5*S))
 draw.line(loc,fill=255,width=width,joint='curve')
 for a in [loc[0],loc[-1]]:
  r=width*.36;draw.ellipse((a[0]-r,a[1]-r,a[0]+r,a[1]+r),fill=255)
# Low-contrast but distinctly municipal numbers, unrelated to any existing postal service.
path([(-117,208),(-134,182),(-109,182)],3.25);path([(-113,207),(-113,169)],3.4)
path([(-98,207),(-71,207),(-91,169)],3.4)
glyph={'B':[[(0,0),(0,1),(.51,1),(.7,.83),(.64,.64),(.49,.53),(0,.53)],[(.49,.53),(.73,.38),(.72,.16),(.53,0),(0,0)]],'A':[[(0,0),(.35,1),(.72,0)],[(.13,.4),(.58,.4)]],'S':[[(.67,.87),(.55,.99),(.2,.99),(.02,.82),(.04,.63),(.2,.53),(.51,.47),(.7,.32),(.67,.13),(.5,.02),(.17,.02),(.02,.13)]],'I':[[(.35,0),(.35,1)]],'N':[[(0,0),(0,1),(.7,0),(.7,1)]],'R':[[(0,0),(0,1),(.52,1),(.7,.82),(.68,.62),(.5,.49),(0,.49)],[(.43,.49),(.74,0)]],'O':[[(.35,0),(.09,.09),(0,.28),(0,.74),(.11,.93),(.34,1),(.58,.94),(.7,.73),(.7,.28),(.6,.1),(.35,0)]],'W':[[(0,1),(.16,0),(.40,.57),(.61,0),(.80,1)]]}
pos=-133
for c in 'BASIN ROW':
 if c==' ':pos+=3.7;continue
 for line in glyph[c]:path([(pos+a*6.2,153.4+b*6.9) for a,b in line],.65)
 pos+=5.7
small=im.resize((w,h),Image.Resampling.LANCZOS);mask=Image.new('L',(W,H));mask.paste(small,(ox,oy));ink=(np.asarray(mask)/255.)*face*.95
for k,c in enumerate([202,201,170]):rgb[:,:,k]=rgb[:,:,k]*(1-ink)+c*ink
rough=rough*(1-ink)+126*ink
# Formed metal on the small lip/rivets: one mild draw-polish gradation along the center, no fake AO.
hu=(u-.817)/.091;hv=(v-.03)/.94
satin=np.exp(-((hv-.49)/.22)**2)*hardware
rough-=satin*14
# Three tidy drawing marks confined to exposed stainless, not noise brushed over the shell.
for yy,lo,hi in [(.392,.12,.84),(.458,.28,.75),(.572,.16,.61)]:
 t=np.clip((hu-lo)/(hi-lo),0,1);band=(hu>lo)&(hu<hi);stroke=np.exp(-((hv-yy-.0016*np.sin(t*np.pi))/.0019)**2)*np.sin(t*np.pi)**2*band*hardware
 rough-=stroke*10;height-=stroke*.024
# Two small orange-peel pits at the lower return and one primer nub; otherwise existing coating remains intact.
for a,b,rx,ry,deep in [(-138,40,.85,.64,-.058),(-132.8,42.4,.75,.60,-.039),(153,229.4,.71,1.08,.049)]:
 z=np.exp(-((X-a)/rx)**2-((Y-b)/ry)**2)*face;height+=deep*z;rough+=abs(deep)*130*z
for k in range(3):rgb[:,:,k]+=satin*1.2
dy,dx=np.gradient(height,373/(.95*H),384/(.55*W));norm=np.stack([-dx,dy,np.ones_like(dx)],2);norm/=np.linalg.norm(norm,axis=2)[:,:,None]
dest.mkdir(parents=True,exist_ok=True)
for name,arr in [('BaseColor',rgb),('Roughness',rough),('Metallic',metal),('NormalGL',(norm+1)*127.5)]:
 Image.fromarray(np.clip(arr.round(),0,255).astype('uint8')).save(dest/('Fenside47_'+name+'.png'),optimize=True)
