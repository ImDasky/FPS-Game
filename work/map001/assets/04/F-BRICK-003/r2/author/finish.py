"""Original glaze and fresh-clay faces; exact original CC0 scan is restricted to intact unglazed stock."""
from pathlib import Path
import numpy as np, math, random
from PIL import Image,ImageFilter,ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt
from form import PORES
P=Path(__file__).resolve().parents[1];D=P/'production/maps';src=P/'author/captured';N=512
def normout(gx,gy):
 n=np.stack((-gx,gy,np.ones_like(gx)),axis=-1);n/=np.linalg.norm(n,axis=2,keepdims=True);return np.uint8(np.clip(np.rint((n*.5+.5)*255),0,255))
def save(k,x):Image.fromarray(np.uint8(np.clip(np.rint(x),0,255))).save(D/(k+'.png'),optimize=True)
def authored_earth():
 # Registered rectangular substrate capture, extended with pad pixels rather than repeated crop.
 yy,xx=np.mgrid[0:N,0:N]; u=(xx+.5)/N;v=1-(yy+.5)/N
 def donor(role):
  im=Image.open(src/f'RawIntactClay_{role}.png')
  size=(N,N);x=np.clip(np.rint(((u-.016)/.966)*(im.width-1)).astype(int),0,im.width-1);y=np.clip(np.rint((1-(v-.51)/.455)*(im.height-1)).astype(int),0,im.height-1)
  return np.array(im)[y,x]
 clay=np.array(donor('BaseColor'),float);nr=np.array(donor('NormalGL'),float);rf=np.array(donor('Roughness'),float);ao=np.array(donor('AO'),float);h=np.array(donor('HeightSource16'),np.float32)
 r=(u-.025)/.95;s=(v-.025)/.42
 # Split mineral spec: bounded original discrete grit particles visible on the broken cross-section only.
 rng=np.random.default_rng(148);N0=512;C=np.zeros((N,N));R=np.zeros_like(C);Z=np.zeros_like(C);Fe=np.zeros_like(C)
 for o in range(5100):
  ps=rng.uniform(-.03,1.03);pr=rng.uniform(-.03,1.03);# Fine nonuniform fired grog. The chip is a coherent matte clay matrix, not
  # a homogeneous collection of coarse, equally pale chips as on polished terrazzo.
  band0=np.exp(-((ps-.32-.35*pr-.035*np.sin(9*pr))/.12)**2)
  cluster=.20+.41*band0+.25*np.exp(-((ps-.71)/.18)**2-((pr-.28)/.18)**2)
  if rng.uniform()>cluster:continue
  mm=rng.triangular(.032,.069,.265) if o%17 else rng.triangular(.12,.17,.37)
  rr=mm/43;ss=mm/50*rng.uniform(.58,1.7);blend=float(rng.uniform(.5,.96));xi=(.025+.95*pr)*N;yi=(1-(.025+.42*ps))*N
  x0=max(0,int(xi-rr*N*1.7)-1);x1=min(N,int(xi+rr*N*1.7)+2);y0=max(0,int(yi-ss*N*1.2)-1);y1=min(N,int(yi+ss*N*1.2)+2)
  if x1<=x0 or y1<=y0:continue
  sl=np.s_[y0:y1,x0:x1];za=(r[sl]-pr)/rr;zb=(s[sl]-ps)/ss;ang=np.arctan2(zb,za);rho=np.hypot(za,zb)/(1+.14*np.cos(3*ang+o*.78)+.06*np.sin(5*ang))
  w=np.clip((1.05-rho)*3.4,0,1)*blend
  if o%7==0:Fe[sl]=np.maximum(Fe[sl],w);Z[sl]-=w*.016
  else:C[sl]=np.maximum(C[sl],w);Z[sl]+=w*(.010 if o%3 else .027)
  R[sl]+=w*(.065 if o%7 else -.035)
 pfield=np.zeros_like(C); lip=np.zeros_like(C)
 for ps,pr,ds,dr,rot,dep,ph in PORES:
  sx=s-ps;ry=r-pr;a=(sx*np.cos(rot)+ry*np.sin(rot))/ds;b=(-sx*np.sin(rot)+ry*np.cos(rot))/dr;theta=np.arctan2(b,a);rad=np.hypot(a,b)/(1+.105*np.sin(3*theta+ph)+.077*np.sin(5*theta-.7*ph))
  pfield=np.maximum(pfield,np.clip(1-rad,0,1));lip=np.maximum(lip,np.exp(-((rad-.96)/.18)**2))
 band=np.exp(-((s-.31-.48*r)/.12)**2);# A darker fired heart / warmer dusty margin on the break, varied along
 # the physical cleavage process, not false directional shading in basecolor.
 margin=np.minimum(np.minimum(np.maximum(0,r),np.maximum(0,1-r)),np.minimum(np.maximum(0,s),np.maximum(0,1-s)))
 kiln=np.exp(-((margin/.13)**2));ochre=np.exp(-((s-.70+.08*r)/.23)**2)*np.exp(-((r-.42)/.32)**2)
 brown=np.array([113,64,42])[None,None,:]+np.array([10,8,5])[None,None,:]*band[:,:,None]+kiln[:,:,None]*np.array([16,10,7])+ochre[:,:,None]*np.array([12,6,2])
 brown=brown+C[:,:,None]*np.array([16,19,13])-Fe[:,:,None]*np.array([28,19,12])-pfield[:,:,None]*np.array([7,5,3])+lip[:,:,None]*np.array([3,2,2])
 rough=np.clip(.845+R*.72+.044*band+.057*pfield,0,1)*255
 gy,gx=np.gradient(gaussian_filter(Z,.45),50/(.42*N),43/(.95*N));fractnorm=normout(gx,gy)
 inside=v<.477;clay[inside]=brown[inside];rf[inside]=rough[inside];nr[inside]=fractnorm[inside];ao[inside]=np.clip(255*(1-.17*pfield),0,255)[inside];h[inside]=np.clip((.5+Z/.19)*65535,0,65535)[inside]
 save('Clay_Color',clay);save('Clay_Normal',nr);save('Clay_Rough',rf);save('Clay_AO',ao)
 Image.fromarray(np.asarray(np.clip(h,0,65535),dtype='<u2')).save(D/'Clay_ResidualHeight.png',optimize=True)
def authored_glaze():
 uu=(np.arange(N)[None,:]+.5)/N;ww=1-(np.arange(256)[:,None]+.5)/256;rng=np.random.default_rng(3840)
 pool=np.exp(-((ww-.751)/.078)**2)*np.ones((1,N));thin=np.clip((uu-.87)/.13,0,1)*np.exp(-((ww-.54)/.24)**2);base=np.zeros((256,N,3))+np.array([67,94,86])[None,None,:]
 brush=(np.sin((uu*3.1+.37*np.sin(ww*5))*np.pi*2)*.45+np.cos((uu*1.45-ww*.92)*2*np.pi)*.55)
 # Alkali pigment pools subtly at the molded nose; warmer where the broken glaze thins.
 base+=np.array([4,6,3])[None,None,:]*brush[:,:,None]-pool[:,:,None]*np.array([7,6,4])+thin[:,:,None]*np.array([9,4,-1])
 micro=np.zeros((256,N));pinholes=np.zeros_like(micro)
 # Few discrete kiln pinholes in the glass, not a full-frame crackle filter.
 for i in range(59):
  x0=rng.uniform(0,1);y0=rng.uniform(0,1);rx=rng.uniform(.0005,.0018);ry=rx*rng.uniform(1.6,3.1)
  rad=((uu-x0)/rx)**2+((ww-y0)/ry)**2;ip=np.exp(-rad)
  micro-=ip*rng.uniform(.026,.061);pinholes=np.maximum(pinholes,ip)
 damage=Image.new('L',(N*2,512));d=ImageDraw.Draw(damage)
 # Three truncated craze branches start at the physical broken edge only.
 for poly in [[(.999,.582),(.972,.573),(.948,.584),(.933,.568),(.91,.571)],[(.973,.574),(.958,.541),(.945,.51)],[(.997,.469),(.976,.476),(.962,.458)],[(.992,.772),(.974,.758),(.953,.762)]]:
  d.line([(round(x*(N*2-1)),round((1-y)*511)) for x,y in poly],fill=160,width=1)
 lines=np.asarray(damage.resize((N,256),Image.Resampling.LANCZOS),float)/255
 base-=lines[:,:,None]*np.array([18,18,11])+pinholes[:,:,None]*np.array([7,8,6])
 rough=np.clip(.244+.036*brush-.065*pool+.12*pinholes+.18*lines,.13,.48)
 gy,gx=np.gradient(gaussian_filter(micro-.028*lines,.42),65/256,146/N)
 save('Glaze_Color',base);save('Glaze_Rough',rough*255);save('Glaze_Normal',normout(gx,gy))
if __name__=='__main__':D.mkdir(exist_ok=True);authored_earth();authored_glaze()
