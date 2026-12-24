"""Original civic register graphics and textile/paper maps; no external models, photos, text or fonts."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1];dst=root/'project/Map001/Props/C-BOOK_MAGAZINE-001/textures'
W,H=1536,1024;y,x=np.mgrid[:H,:W];u=(x+.5)/W;v=1-(y+.5)/H
front=u<.481;back=(u>=.481)&(u<.716);paper=(u>=.716)&(u<.795);leaf=(u>=.795)&(u<.818);spine=(u>=.818)&(u<.895);end=(u>=.895)&(u<.93);tape=(u>=.93)&(u<.969);cord=u>=.969
rgb=np.zeros((H,W,3),float);rough=np.zeros((H,W));height=np.zeros((H,W));du=np.ones((H,W));dv=np.ones((H,W))
for mask,col,r in [(front,[57,73,73],171),(back,[55,70,70],171),(paper,[185,174,148],188),(leaf,[192,184,158],194),(spine,[91,54,46],159),(end,[106,119,97],176),(tape,[171,86,53],130),(cord,[130,82,56],150)]:
 rgb[mask]=col;rough[mask]=r
# Weave is deterministic interlaced thread structure, not noise. We resolve the underlying two-ply
# bookcloth at the physically matched local scales; far mips average its highlights.
def woven(mask,mx,mz,sx,sz,px,pz,amplitude,contrast):
 gu=mx/px;gv=mz/pz;i=np.floor(gu).astype(int);j=np.floor(gv).astype(int)
 xx=(gu%1)-.5;yy=(gv%1)-.5
 wx=(np.maximum(0.,1-(xx/.50)**2))**.61;wy=(np.maximum(0.,1-(yy/.50)**2))**.58
 # A 2/1 twill crossing; warp rises over two wefts, then ducks. Modest reduction at the crossover.
 warp=((i-j)%3)!=2;prof=np.where(warp,wx*(.76+.24*np.cos(np.pi*yy)),wy*(.76+.24*np.cos(np.pi*xx)))
 hloc=prof*amplitude;med=prof-.74
 height[mask]=hloc[mask];du[mask]=sx;dv[mask]=sz
 rough[mask]-=(med*8)[mask]
 for k,kk in enumerate([1.,.86,.68]):rgb[:,:,k][mask]+=(med*contrast*kk)[mask]
X=(u-.016)/.459*153.-76.;Z=(v-.022)/.95*212.-106.
woven(front,X,Z,153/(.459*W),212/(.95*H),.86,.89,.033,14.)
bx=(u-.488)/.217*153.-76.;bz=(v-.025)/.95*212.-106.
woven(back,bx,bz,153/(.217*W),212/(.95*H),1.05,.89,.031,12.)
spx=(u-.823)/.064*23.;spz=(v-.025)/.95*212.-106.
woven(spine,spx,spz,23/(.064*W),212/(.95*H),.80,.91,.037,15.)
rx=(u-.932)/.031*12;rz=(v-.04)/.91*35
woven(tape,rx,rz,12/(.031*W),35/(.91*H),.50,.68,.027,20.)
# One restricted thumb-polish zone near the lower forecorner and a rubbed seam; not all-over artificial distress.
thumb=np.exp(-((X-62.)/13.)**2-((Z-84.)/18.)**2)*front
rough-=thumb*16
for k,kk in enumerate([6.0,4.7,2.25]):rgb[:,:,k]+=thumb*kk
# The physical paper signatures carry finer real leaf-end lines, with subtly variable physical page intervals.
yp=(v-.05)/.9*28;xp=(u-.725)/.065*212.
period=.159;phase=yp/period+.09*np.sin(xp/49)+.017*np.sin(yp*4.3);edge=(.5+.5*np.cos(2*np.pi*phase))**5
fold=(.5+.5*np.cos(2*np.pi*yp/1.79))**12
height+=paper*(-.008*edge-.010*fold);du[paper]=212/(.065*W);dv[paper]=28/(.9*H);rough-=paper*(edge*6+fold*3)
for k,kk in enumerate([6.4,7.6,8.0]):rgb[:,:,k]-=paper*(edge*kk+fold*2.1)
# Edge cord has visibly alternating sewn yarns in an unambiguously bounded trim region.
cy=(v-.04)/.92*28;cordink=(.5+.5*np.cos(cy*2*np.pi/1.38))**1.5
for k,kk in enumerate([52,60,49]):rgb[:,:,k]+=cord*cordink*kk
rough-=cord*cordink*9
# Vector upper-case screen + original number forms. Coordinate x is right, z is down on the closed book.
shapes={
'A':[[(0,1),(.37,0),(.76,1)],[(.13,.65),(.59,.65)]],'B':[[(0,1),(0,0),(.46,0),(.68,.14),(.68,.35),(.52,.47),(0,.47)],[(.53,.47),(.73,.62),(.73,.83),(.54,1),(0,1)]],
'C':[[(.72,.14),(.55,.01),(.23,.01),(.05,.15),(0,.37),(0,.66),(.09,.87),(.25,1),(.53,1),(.72,.85)]],'D':[[(0,1),(0,0),(.37,0),(.62,.13),(.72,.38),(.72,.66),(.62,.86),(.39,1),(0,1)]],
'E':[[(.67,0),(0,0),(0,1),(.67,1)],[(0,.48),(.52,.48)]],'F':[[(.68,0),(0,0),(0,1)],[(0,.48),(.54,.48)]],
'G':[[(.72,.13),(.55,.01),(.23,.01),(.05,.15),(0,.37),(0,.67),(.09,.87),(.24,1),(.57,1),(.72,.85),(.72,.58),(.43,.58)]],
'I':[[(.12,0),(.56,0)],[(.34,0),(.34,1)],[(.12,1),(.56,1)]],'L':[[(0,0),(0,1),(.65,1)]],
'N':[[(0,1),(0,0),(.72,1),(.72,0)]],'O':[[(.35,0),(.13,.06),(0,.25),(0,.73),(.12,.92),(.34,1),(.58,.93),(.72,.73),(.72,.25),(.58,.07),(.35,0)]],
'R':[[(0,1),(0,0),(.51,0),(.70,.15),(.69,.33),(.52,.50),(0,.50)],[(.42,.50),(.77,1)]],
'S':[[(.70,.15),(.53,.01),(.22,.01),(.04,.16),(.05,.34),(.23,.47),(.52,.53),(.70,.67),(.69,.85),(.50,.99),(.19,.99),(.02,.84)]],
'T':[[(0,0),(.76,0)],[(.38,0),(.38,1)]],'W':[[(0,0),(.15,1),(.39,.46),(.62,1),(.79,0)]],
'0':[[(.37,0),(.15,.05),(.02,.22),(.02,.78),(.15,.95),(.37,1),(.58,.94),(.70,.78),(.70,.22),(.57,.06),(.37,0)]],
'4':[[(.57,0),(.04,.67),(.76,.67)],[(.57,0),(.57,1)]],'/':[[(0,1),(.59,0)]]}
ox,oy=8,15;cw,ch=736,990;ss=4
im=Image.new('L',(cw*ss,ch*ss),0);d=ImageDraw.Draw(im)
def pix(a,b):return (((.016+.459*((a+76)/153.))*W-ox)*ss,((1-(.022+.95*((b+106)/212.)))*H-oy)*ss)
def stroke(coords,mm,value=255):
 pts=[pix(*q) for q in coords];width=max(1,round(mm*(.459*W/153+.95*H/212)/2*ss));d.line(pts,fill=value,width=width,joint='curve')
 for q in (pts[0],pts[-1]):
  radius=.47*width;d.ellipse([q[0]-radius,q[1]-radius,q[0]+radius,q[1]+radius],fill=value)
def text(word,sx,sz,h,w,track,ink,wide):
 for c in word:
  if c==' ':sx+=w*.54;continue
  for line in shapes[c]:stroke([(sx+a*w,sz+b*h) for a,b in line],wide,ink)
  sx+=w*.79+track
text('BASIN WARD',-35.8,-72.,4.2,4.1,.85,195,.44)
stroke([(-36,-61.2),(56,-61.2)],.47,204)
text('FRONTAGE',-36.,-41.,11.1,11.0,1.72,249,.91)
text('REGISTER',-36.,-22.,11.1,11.0,1.72,249,.91)
stroke([(-36,46.8),(57,46.8)],.48,201);text('FIELD SERIES',-36.,53.,4.6,4.25,.62,182,.41)
text('04',33.3,53.3,18.7,12.5,.9,247,.98)
# Two discreet matching index ticks align the type system; nothing copied from a real cover.
stroke([(-36,75.8),(-26.2,75.8)],.67,177);stroke([(-36,78.4),(-30.7,78.4)],.50,157)
small=im.resize((cw,ch),Image.Resampling.LANCZOS);mask=Image.new('L',(W,H));mask.paste(small,(ox,oy));mark=np.asarray(mask)/255.*front
for k,val in enumerate([211,201,169]):rgb[:,:,k]=rgb[:,:,k]*(1-.91*mark)+val*.91*mark
# Letterpress slightly compresses the cloth weave normal and roughness; no metallic invented for ordinary pigment.
height=height*(1-.72*mark)-.026*mark;rough=rough*(1-.9*mark)+123*.9*mark
# Compute signed gradient from local UV-zone physical texel pitch. Mask zone edge gutters are unreferenced.
gy,gx=np.gradient(height);vx=-gx/du;vy=gy/dv;norm=np.stack([vx,vy,np.ones_like(vx)],2);norm/=np.linalg.norm(norm,axis=2)[:,:,None]
for name,arr in [('BaseColor',rgb),('Roughness',rough),('NormalGL',(norm+1)*127.5)]:
 Image.fromarray(np.clip(arr.round(),0,255).astype('uint8')).save(dst/('BasinRegister_'+name+'.png'),optimize=True)
