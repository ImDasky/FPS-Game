"""Original period-neutral office tray finish + original replaceable job card; no scans, borrowed logo or external fonts."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
r=Path(__file__).resolve().parents[1];d=r/'project/Map001/Props/C-BOX_CONTAINER-001/textures';w=h=1024;Y,X=np.mgrid[:h,:w];u=(X+.5)/w;v=1-(Y+.5)/h
pan=u<.622;wire=(u>=.622)&(u<.742);foot=(u>=.742)&(u<.801);zinc=(u>=.801)&(u<.863);paper=u>=.863
rgb=np.zeros((h,w,3));rough=np.zeros((h,w));height=np.zeros((h,w));metal=np.zeros((h,w));du=np.ones((h,w));dv=np.ones((h,w))
for mask,col,rr in [(pan,[83,90,79],111),(wire,[79,85,73],109),(foot,[48,50,45],166),(zinc,[161,158,146],103),(paper,[216,207,177],181)]:
 rgb[mask]=col;rough[mask]=rr
metal[zinc]=255.
px=(u-.008)/.610*238.-119.;pz=(v-.022)/.956*320.-160.
def stamped(mask,a,b,dx,dy):
 # Low orange-peel modulation follows enamel, not all-over fake edge rust. Physical relief
 # stays in separate modelled beads and steel returns. Glints stay broad on small wire.
 wob=(.43*np.cos((a/.94+.04*np.cos(b/2.93))*2*np.pi)*np.cos(2*np.pi*b/1.37)+.31*np.cos(2*np.pi*(a/1.93-b/2.31))+.26*np.cos(2*np.pi*(a/3.24+b/2.74)))
 height[mask]=.0087*wob[mask];rough[mask]+=(2.6*wob)[mask];du[mask]=dx;dv[mask]=dy
stamped(pan,px,pz,238/(.610*w),320/(.956*h))
stamped(wire,(u-.628)/.108*250,(v-.032)/.936*330,250/(.108*w),330/(.936*h))
# Paper drag concentrates specifically at the two rounded bearing beads; this does not paint
# highlights/shadows into albedo. Short interrupted tracks over the centre rather than shared noise.
track=np.exp(-((abs(px)-55.5)/4.3)**2)*np.exp(-((pz+6)/87)**4)*pan
rough-=track*(18.7+3.2*np.cos(pz/19));height*=1-.52*track
for k,c in enumerate([4.4,3.9,2.9]):rgb[:,:,k]+=track*c
# Soft rubber feet and visible bare nesting collars should read as physically distinct finishes.
zX=(u-.805)/.054*180;zY=(v-.03)/.94*100;st=.5*np.sin(zX*1.9+.07*np.cos(zY/3.5))+.5*np.sin(zX*2.85)
rough+=zinc*st*6;ru=foot*np.cos(2*np.pi*(u*71.+v*35.));rough+=ru*2.1
# Draw the tiny civic card at higher coverage than its output resolution. All letter paths are
# drawn here; no licensed mark or existing typeface. Width is limited by actual 3D label size.
glyph={'I':[[(0,0),(.65,0)],[(.325,0),(.325,1)],[(0,1),(.65,1)]],'N':[[(0,0),(0,1),(.70,0),(.70,1)]],'0':[[(.17,.99),(.54,.99),(.69,.81),(.69,.18),(.53,0),(.17,0),(0,.18),(0,.81),(.17,.99)]],'4':[[(.57,1),(.015,.33),(.75,.33)],[(.57,1),(.57,0)]]}
# A small local orthographic drafting canvas in physical 0.02 mm units, remapped to sheet UV.
unit=45;im=Image.new('L',(36*unit,13*unit));z=ImageDraw.Draw(im)
def physical(points,mm,value=255):
 p=[((x-44)*unit,(37-y)*unit) for x,y in points];k=max(1,round(mm*unit));z.line(p,fill=value,width=k,joint='curve')
 for a,b in [p[0],p[-1]]:z.ellipse([a-k*.47,b-k*.47,a+k*.47,b+k*.47],fill=value)
def text(s,x,y,mm,step,width):
 for g in s:
  for pts in glyph[g]:physical([(x+a*mm*.8,y+b*mm)for a,b in pts],width)
  x+=step
text('IN',47.1,27.49,5.65,4.72,.63);text('04',68.7,27.85,4.65,4.0,.47)
physical([(63.5,27.3),(65.5,33.2)],.34,189);physical([(47.0,34.3),(59.9,34.3)],.18,125)
# Original blank-stock blue-gray ruling just inside the card lip.
physical([(46.1,26.45),(76.85,26.45)],.19,107)
U,V=np.meshgrid((np.arange(w)+.5)/w,1-(np.arange(h)+.5)/h)
lx=(U-.868)/.12*36;ly=(1-(V-.03)/.94)*13;ix=np.clip((lx*unit).astype('int32'),0,im.width-1);iy=np.clip((ly*unit).astype('int32'),0,im.height-1)
# Axis-resolved antialias before anisotropic atlas sampling: blur x by the output's physical
# footprint, but preserve the high-density long UV-axis detail in y.
from scipy.ndimage import gaussian_filter
art=gaussian_filter(np.asarray(im,dtype=float),(max(.15,13/(.94*h)*unit*.42),36/(.12*w)*unit*.43))
mark=(art[iy,ix]/255.)*paper*(lx>=0)*(lx<=36)*(ly>=0)*(ly<=13)
for k,ink in enumerate([48.,65.,61.]):rgb[:,:,k]=rgb[:,:,k]*(1-.94*mark)+ink*.94*mark
rough-=mark*13.4
# Paper receives only low-strength longitudinal fibre impression, much smaller than the card stock.
fA=(u-.868)/.12*36.;fB=(v-.03)/.94*13
f=.54*np.cos(2*np.pi*(fB/.33+.09*np.cos(fA/2.5)))+.23*np.cos(2*np.pi*(fB/.59+fA/1.5));height+=paper*f*.0038*(1-mark*.6);du[paper]=36/(.12*w);dv[paper]=13/(.94*h)
gy,gx=np.gradient(height);v3=np.stack([-gx/du,gy/dv,np.ones_like(height)],2);v3/=np.linalg.norm(v3,axis=2,keepdims=True)
for name,arr in [('BaseColor',rgb),('Roughness',rough),('Metallic',metal),('NormalGL',(v3+1)*127.5)]:
 Image.fromarray(np.round(np.clip(arr,0,255)).astype('uint8')).save(d/('RegistryTray_'+name+'.png'),optimize=True)
