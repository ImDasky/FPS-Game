"""Original object-specific PBR artwork: binder, weathered formed tread and registered crushed minerals.
Not photogrammetry. No extracted imagery, recycled LFS data, embedded light direction or generic noise pass.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from form import charts,features,sm,lerp_curve
D=Path(__file__).resolve().parents[1];dst=D/'production/textures';N=768
Y,X=np.mgrid[:N,:N];U=(X+.5)/N;V=1-(Y+.5)/N
A=np.zeros((N,N,3));A[:]=[139,137,122];R=np.full((N,N),199.);AO=np.full((N,N),255.);NN=np.zeros((N,N,3));NN[:]=[127.5,127.5,255.]
axes={'top':(150,80),'front':(150,46),'right':(75,46),'left':(78,46),'back':(140,45),'bottom':(139,73)}
raw={'top':(129,132,123),'front':(140,140,127),'back':(151,148,131),'left':(153,149,133),'right':(145,143,127),'bottom':(143,140,124)}
finepal=[np.array(z,dtype=float) for z in [(126,126,116),(177,171,149),(116,119,109),(160,143,122),(184,180,159)]]
for group,(x0,y0,x1,y1) in charts.items():
 rows,cols=np.where((U>x0-3/N)&(U<x1+3/N)&(V>y0-3/N)&(V<y1+3/N)); yy=np.arange(min(rows),max(rows)+1);xx=np.arange(min(cols),max(cols)+1);gy,gx=np.meshgrid(yy,xx,indexing='ij');s=np.clip((U[gy,gx]-x0)/(x1-x0),0,1);t=np.clip((V[gy,gx]-y0)/(y1-y0),0,1);sh=s.shape;L,H=axes[group]
 M=np.zeros((*sh,3));M[:]=raw[group];rough=np.full(sh,199.);height=np.zeros(sh);ao=np.full(sh,255.);restr=np.zeros(sh);rng=np.random.default_rng(2020+list(charts).index(group)*317)
 if group in ('back','right','left'):
  relief,masks,cov,restr=features(group,s,t,True)
  # Variable hydration in the original pour; a few irregular shear planes open, not universal dark outline.
  plane=.6*np.tanh((t-.41+.12*np.sin(s*6.1))*12)+.4*np.tanh((t-.62+s*.08)*7)
  M+=plane[:,:,None]*np.array([3.0,2.5,2.1]);rough+=2.3*plane
  for i,(m,col,rr) in enumerate(zip(masks,[(91,99,91),(183,180,156),(156,133,110),(118,117,104)],[148,157,163,214])):
   var=2.9*np.sin(11*s+7*t+i*.9)+1.5*np.sin(23*s-5*t);s0=.84*m
   M=M*(1-s0[:,:,None])+(np.array(col)+var[:,:,None])*s0[:,:,None];rough=rough*(1-s0)+(rr+var)*s0
  ao-=masks[3]*27
 else:
  if group=='top':
   fr=lerp_curve(s,[-42,-45,-45.5,-45.5,-45.5,-45,-44.8,-44,-39]);bk=lerp_curve(s,[24,31,29,39,34,38,31,33,25,25,16]);distance=(bk-fr)*t
   groove=np.exp(-((distance-12.1)/1.55)**2)+np.exp(-((distance-20.5)/1.72)**2)
   walk=sm((1-t)/.70)*sm((s+.02)/.26)*sm((1.01-s)/.27)
   grime=sm((t-.70)/.33)*(.54+.46*np.cos(8*s)**2);M+=walk[:,:,None]*[5.7,5.2,4.7]-groove[:,:,None]*[12,13,15]-grime[:,:,None]*[6.2,5.8,6.0];rough-=35*walk;rough+=15*groove;ao-=9*groove
  elif group=='front':
   washed=sm((t-.61)/.32);bottom=sm((.23-t)/.26);M+=washed[:,:,None]*[5.8,5.5,4.0]-bottom[:,:,None]*[7.4,7.6,6.6];rough-=19*washed
 # Add individual physical fine grains with material-specific size distribution, orientation and finish.
 # Work only a small local patch per inclusion; major exposed stones are not tiled or duplicated.
 fx=s[0];fy=t[:,0];tot=int(L*H*(.078 if group in ('back','right','left') else .074));lim=.95 if group in ('back','right','left') else .62
 for i in range(tot):
  a,b=rng.uniform(.00,1.,2);rx=float(rng.triangular(.17,.46,1.38))*lim;ry=rx*rng.uniform(.36,.88)
  usex=np.flatnonzero(np.abs(fx-a)<rx/L*1.8);usey=np.flatnonzero(np.abs(fy-b)<ry/H*1.8)
  if not (len(usex) and len(usey)):continue
  sl=np.ix_(usey,usex);du=(s[sl]-a)*L/rx;dv=(t[sl]-b)*H/ry;sk=rng.uniform(-.40,.40);p=np.maximum.reduce([np.abs(du+dv*sk),np.abs(dv)*.94,.64*np.abs(du)-.60*dv,.74*dv-.62*du]);m=sm((1.02-p)/.45)*(1-restr[sl]*.88)*rng.uniform(.3,.72)
  col=finepal[int(rng.choice(5,p=[.22,.23,.21,.21,.13]))];M[sl]=M[sl]*(1-m[:,:,None])+col*m[:,:,None];rough[sl]-=m*rng.uniform(7,27);height[sl]+=m*rng.uniform(28,74)
 # Sparse air cavities in binder only; leave rock cores and tread-polish field comparatively clear.
 count=int(L*H*(.017 if group in ('back','right','left') else .008))
 for i in range(count):
  a,b=rng.uniform(0,1,2);rx=rng.uniform(.13,.63);ry=rx*rng.uniform(.55,1.0);ix=np.flatnonzero(abs(fx-a)<rx/L*1.8);iy=np.flatnonzero(abs(fy-b)<ry/H*1.8)
  if not(len(ix) and len(iy)):continue
  sl=np.ix_(iy,ix);q=((s[sl]-a)*L/rx)**2+((t[sl]-b)*H/ry)**2;mask=np.exp(-q*1.5)*(1-restr[sl]);M[sl]-=mask[:,:,None]*[19,18.5,16.8];rough[sl]+=mask*8;ao[sl]-=mask*22;height[sl]-=mask*rng.uniform(50,125)
 # Fine buttressed detail only; coarse 0.5–3 mm mineral surfaces are already truly modeled.
 hy,hx=np.gradient(height);px=L/(N*(x1-x0));py=H/(N*(y1-y0));nr=np.dstack((-hx/(px*1000),hy/(py*1000),np.ones(sh)));nr/=np.linalg.norm(nr,axis=2)[:,:,None]
 A[gy,gx]=M;R[gy,gx]=rough;AO[gy,gx]=ao;NN[gy,gx]=(nr*.5+.5)*255.
for postfix,arr in [('BaseColor',A),('Roughness',R),('NormalGL',NN),('AO',AO)]:
 im=Image.fromarray(np.uint8(np.clip(arr,0,255))).resize((512,512),Image.Resampling.LANCZOS);im.save(dst/('TEX_URB_CivicPrecastNosing_002_'+postfix+'.png'),optimize=True)
