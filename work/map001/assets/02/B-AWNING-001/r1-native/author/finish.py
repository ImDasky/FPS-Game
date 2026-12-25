"""Original woven textile, printed fictional TALLO / MARKET hand-lettered valance, powder coat and naked cap finishes. Use no sampled game art, real insignia or external fonts. Width resolved in physical cloth coordinates."""
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]/'project/Map001/Props/B-AWNING-001/textures';w=h=2048;tp=2*np.pi
cl=lambda x:np.clip(x,0,1)
def smooth(x):x=cl(x);return x*x*(3.-2*x)
G={'T':[[(0,1),(.9,1)],[(.45,1),(.45,0)]],'A':[[(0,0),(.40,1),(.53,1),(.93,0)],[(.18,.39),(.74,.39)]],'L':[[(.08,1),(.08,.04),(.81,.04)]],'O':[[(.23,.02),(.64,.02),(.81,.13),(.9,.32),(.9,.72),(.8,.91),(.65,.99),(.24,.99),(.05,.87),(0,.67),(0,.31),(.08,.13),(.23,.02)]],'M':[[(.03,0),(.03,.99),(.46,.39),(.89,.99),(.89,0)]],'R':[[(.06,0),(.06,.99),(.61,.99),(.78,.91),(.83,.79),(.83,.66),(.76,.53),(.60,.46),(.06,.46)],[(.42,.46),(.87,0)]],'K':[[(.07,0),(.07,.99)],[(.88,.99),(.12,.37)],[(.39,.57),(.90,0)]],'E':[[(.80,.99),(.06,.99),(.06,.02),(.82,.02)],[(.06,.52),(.67,.52)]]}
SEG=[]
def add_text(s,x,y,height,width,stroke,step):
 for i,g in enumerate(s):
  for shape in G[g]:
   pts=[(x+i*step+a*width,y-b*height) for a,b in shape];SEG.extend((a,b,stroke)for a,b in zip(pts,pts[1:]))
# Canvas side is 800mm ×141mm. The upper pair of original shop names shares a baseline.
add_text('TALLO',190,89.0,43.0,34.0,3.35,39.);add_text('MARKET',441,86.2,25.5,18.9,2.12,23.5)
SEG+= [((406.,45.),(399.,91.),1.95)]
def ink_mask(px,py):
 dst=np.full(px.shape,999.);rr=np.ones_like(px)
 for (x0,y0),(x1,y1),r in SEG:
  qx=x1-x0;qy=y1-y0;f=cl(((px-x0)*qx+(py-y0)*qy)/(qx*qx+qy*qy+1e-12));dist=np.sqrt((px-x0-f*qx)**2+(py-y0-f*qy)**2)-r*.5;dst=np.minimum(dst,dist)
 return smooth((.65-dst)/1.3)
def yarn(x,y):
 # Larger warp/weft floats alternate across yards of plain double-pick canvas. Slightly
 # uneven spin comes from smoothly varying yarn pitch, not uncorrelated image-space noise.
 a=tp*(x/2.65+.045*np.sin(y/29.7)+.018*np.sin(x/57.+y/37.));b=tp*(y/2.15+.032*np.cos(x/33.));e=.5+.5*np.cos(a);f=.5+.5*np.cos(b)
 over=.5+.5*np.cos(a*.5)*np.cos(b*.5);rel=.184*over*e**2.4+.166*(1-over)*f**2.15+.03*e*f
 return rel,over,e,f
def weave(x,y):
 hh,ov,e,f=yarn(x,y);d=.06;hx=(yarn(x+d,y)[0]-yarn(x-d,y)[0])/(2*d);hy=(yarn(x,y+d)[0]-yarn(x,y-d)[0])/(2*d);shade=(hh-.053)*21.5;return shade,hx,hy,ov,e,f
base=np.empty((h,w,3),'u1');rough=np.empty((h,w),'u1');metal=np.empty((h,w),'u1');normal=np.empty((h,w,3),'u1')
for y0 in range(0,h,80):
 ys,xs=np.mgrid[y0:min(h,y0+80),:w];u=(xs+.5)/w;v=1-(ys+.5)/h;rr=np.full(u.shape,144.);mm=np.zeros(u.shape);cc=np.full((*u.shape,3),[42.,62.,65.]);nx=np.zeros_like(rr);ny=nx.copy()
 web=u<.630;px=(u-.014)/.606*810.;py=(v-.019)/.962*988.5;t=cl(py/988.5);sx,hx,hy,ov,wd,wf=weave(px,py)
 # Soft transverse solar exposure and a quietly more sheltered seam return. Color variation
 # follows the field/threshold; do not paint a black occlusion band inside the geometry.
 exposed=1.9*smooth((.99-t)/.23)*smooth((t-.045)/.20);rim=cl(1-np.minimum(abs(px-7.0),abs(px-803.5))/6.0);cr=origs=[47.5,70.,76.8]
 for k in range(3):cc[:,:,k][web]=(cr[k]+sx+exposed*[.95,.92,.78][k]+.70*np.cos(px/117+py/290)-1.35*rim)[web]
 rr[web]=(188.+4.8*(ov-.5)+3.0*(wd-wf)+2.4*exposed-rim*3.2)[web];nx[web]=hx[web];ny[web]=hy[web]
 for j,a in enumerate([.636,.730,.824]):
  mask=(u>=a-.006)&(u<a+.0885);x=(v-.018)/.962*800.;yt=(u-a)/.084;yy=yt*143.;wcol,hx,hy,ov,wd,wf=weave(x,yy);edge=smooth((yt-.905)/.018)*(1-smooth((yt-.974)/.014));st=smooth((yt-.883)/.008)*(1-smooth((yt-.902)/.008));art=ink_mask(x,yy) if j==2 else 0.*x
  # One subdued original warm double rule follows the chosen panel's true rounded hem curvature.
  art=np.maximum(art,.58*st);trim=.36*edge;sub=[40.2,60.0,66.3];ink=[202.,198.,168.]
  for k in range(3):pix=(sub[k]+wcol+.8*np.sin(x/111.0+yt*.5))*(1.-trim)+trim*[77,82,75][k];cc[:,:,k][mask]=(pix*(1-art*.91)+art*.91*(ink[k]+wcol*.40))[mask]
  rr[mask]=(185+4.0*(wd-wf)+2.3*ov-art*14.+edge*1.6)[mask];nx[mask]=hy[mask]*.94;ny[mask]=hx[mask]*.96
 for lo,col,r0,me in [(.918,[46,56,54],133.,0.),(.943,[142,144,136],112.,1.),(.968,[33,48,52],181.,0.)]:
  mask=(u>=lo)&(u<lo+.025+1e-8);x=(u-lo)/.025*180.;z=v*420.;minor=.62*np.cos(tp*x/15+.01*np.sin(z/13.))+.38*np.sin(tp*z/24+.12*np.sin(x/8.))
  for k in range(3):cc[:,:,k][mask]=(col[k]+.56*minor)[mask]
  rr[mask]=(r0+minor*(6.8 if me else 2.65))[mask];mm[mask]=255*me;nx[mask]=.023*np.sin(x[mask]*.75) if not me else .011*np.cos(x[mask]*.45);ny[mask]=.020*np.sin(z[mask]*.85)
 vv=np.stack([-nx,-ny,np.ones_like(ny)],2);vv/=np.linalg.norm(vv,axis=2,keepdims=True);iy=slice(y0,min(h,y0+80));conv=lambda k:np.round(np.clip(k,0,255)).astype('u1');base[iy]=conv(cc);rough[iy]=conv(rr);metal[iy]=conv(mm);normal[iy]=conv((vv+1)*127.5)
for name,arr in [('BaseColor',base),('NormalGL',normal),('Roughness',rough),('Metallic',metal)]:Image.fromarray(arr).save(P/('TalloCanvas_'+name+'.png'),optimize=True)
