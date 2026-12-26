"""True measured R3 render recurrence and targeted source chart re-survey. For sources with repeated nonstationary acquisition details, local contrast is more diagnostic than a global color similarity cutoff."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,hashlib,sys
from scipy.ndimage import gaussian_filter,uniform_filter,maximum_filter
from scipy.fft import rfft2,irfft2
from scipy.signal import fftconvolve
R=Path(sys.argv[1]);out=Path(sys.argv[2]);H=lambda v:hashlib.sha256(v.read_bytes()).hexdigest();kmap=json.loads((R/'evidence/input-pins-1k.json').read_text())['files'];roles=['Diffuse','Displacement','Rough','nor_gl'];fields={}
for role in roles:
 f=R/'provider'/kmap[role]['filename'];assert H(f)==kmap[role]['sha256']
 c=np.asarray(Image.open(f).convert('RGB'),dtype='f')
 v=.22*c[:,:,0]+.70*c[:,:,1]+.08*c[:,:,2] if role=='Diffuse' else (.64*c[:,:,0]+.36*c[:,:,1] if role=='nor_gl' else c[:,:,0]);fields[role]=v-gaussian_filter(v,8)
# Three actual aligned image channels + normals. First use whole-chart shift correlation to suggest nonlocal repeats.
def shifts(v):
 win=np.zeros((2048,2048),'f');win[:1024,:1024]=v
 q=rfft2(win,workers=1);ac=irfft2(np.conj(q)*q,workers=1).real
 yy=np.arange(-540,541);xx=np.arange(-540,541);F=ac[np.ix_(yy%2048,xx%2048)]/((1024-np.abs(yy[:,None]))*(1024-np.abs(xx[None,:]))*np.var(v))
 same=(F==maximum_filter(F,7));yy,xx=np.meshgrid(yy,xx,indexing='ij');same &= (np.hypot(yy,xx)>45)&((yy>0)|((yy==0)&(xx>0)))&(np.abs(yy)<405)&(np.abs(xx)<405)
 ij=np.where(same);best=np.argsort(F[ij])[::-1][:48];return [(int(yy[ij][i]),int(xx[ij][i]),float(F[ij][i])) for i in best]
ss={}; 
for role in roles:
 for dy,dx,val in shifts(fields[role]):ss[(dy,dx)]=max(ss.get((dy,dx),-1),val)
print('whole chart meaningful shifts',sorted(ss.items(),key=lambda a:-a[1])[:12],flush=True)
orig=(45,302,410); cand=[orig]+[(x,y,410) for x in range(10,605,48) for y in range(10,605,48)];score={p:{'high_area_pixels':0,'largest_pocket_score':-1.,'events':[]} for p in cand}
# Coarse region counts by 6px raster sampling, high-pass local NCC over 33px real photo squares.
def local(a,b):
 aa=uniform_filter(a,33);bb=uniform_filter(b,33);m=uniform_filter(a*b,33)-aa*bb;va=uniform_filter(a*a,33)-aa*aa;vb=uniform_filter(b*b,33)-bb*bb;return m/np.sqrt(np.maximum(va*vb,1.e-5))
def calc_rel(dy,dx):
 y1=max(0,-dy);y2=min(1024,1024-dy);x1=max(0,-dx);x2=min(1024,1024-dx);reg=(slice(y1,y2),slice(x1,x2));oth=(slice(y1+dy,y2+dy),slice(x1+dx,x2+dx))
 qs=[]
 for role in roles:
  a=fields[role];q=local(a[reg],a[oth]);qs.append(q[16:-16:6,16:-16:6])
 q=np.minimum.reduce([qs[0],qs[1]*.98,qs[2],qs[3]*1.04]);yy,xx=np.indices(q.shape);Y=y1+16+yy*6;X=x1+16+xx*6;return q,Y,X
for j,((dy,dx),v) in enumerate(sorted(ss.items(),key=lambda a:-a[1])[:28]):
 if v<.008:continue
 q,Y,X=calc_rel(dy,dx)
 for p,vv in score.items():
  x,y,w=p;keep=(Y>y+20)&(Y<y+w-20)&(X>x+20)&(X<x+w-20)&(Y+dy>y+20)&(Y+dy<y+w-20)&(X+dx>x+20)&(X+dx<x+w-20)
  if not np.any(keep):continue
  z=q[keep].max();nn=int(np.sum(q[keep]>.64))*36
  if z>vv['largest_pocket_score']:vv['largest_pocket_score']=float(z)
  vv['high_area_pixels']+=nn
  if z>.66:vv['events'].append([dy,dx,round(float(z),4),nn])
print('R3 score',score[orig],flush=True)
sort=sorted(cand,key=lambda p:(score[p]['high_area_pixels'],score[p]['largest_pocket_score']))
print('best',[(p,score[p]) for p in sort[:9]],flush=True)
def check_views():
 f=R/'preview/matched-current/02-blade-rake.png';img=np.array(Image.open(f)).astype(float);a=img.mean(2);a-=gaussian_filter(a,8);k=20;outl=[]
 for x,y in [(328,69),(335,55),(345,58),(358,65),(344,84)]:
  patch=a[y-k:y+k+1,x-k:x+k+1].copy();patch-=patch.mean();kerr=np.ones_like(patch);sq=fftconvolve(a*a,kerr,mode='same')-fftconvolve(a,kerr,mode='same')**2/kerr.size;sc=fftconvolve(a,patch[::-1,::-1],mode='same')/(np.linalg.norm(patch)*np.sqrt(np.maximum(sq,1e-7)));yy,xx=np.indices(a.shape);sc[(xx-x)**2+(yy-y)**2<75**2]=-1;sc[:20,:]=-1;sc[-20:,:]=-1;sc[:,:20]=-1;sc[:,-20:]=-1;Y,X=np.unravel_index(np.argmax(sc),sc.shape);outl.append({'source_pixel_xy':[x,y],'matching_pixel_xy':[int(X),int(Y)],'ncc':float(sc[Y,X])})
 assert all(abs(u['matching_pixel_xy'][1]-u['source_pixel_xy'][1]-249)<=1 and u['ncc']>.78 for u in outl)
 im=Image.open(f).convert('RGB');c=Image.new('RGB',(672,258),'#21242b');D=ImageDraw.Draw(c)
 for i,(x,y,txt) in enumerate([(342,64,'Upper pocket'),(342,313,'Same actual frame, 249 pixels lower')]):
  ch=im.crop((x-60,y-45,x+60,y+45)).resize((320,218),Image.Resampling.LANCZOS);c.paste(ch,(i*336,0));D.text((i*336+6,230),txt,fill='white')
 c.save(out/'preview/R3-actual-repeat.jpg',quality=90,subsampling=0)
 return dict(source_sha256=H(f),results=outl)
sf=(out/'evidence/photo-resurvey.json');sf.write_text(json.dumps({'id':'K-PLASTER-003 R4 selection vs held R3','method':'Bandpass images, full chart correlation for seed shifts; local 33px four-role co-occurrence. Candidate area reported as count of sampled pixels x 36, not exact affected area; extra rotated/partial/indirect repeats remain possible. Original 1K author chart, not proof of a clean render.','check':check_views(),'r3':{'xy_width':orig,**score[orig]},'highest_chart_shifts':[[*k,v] for k,v in sorted(ss.items(),key=lambda a:-a[1])[:28]],'best_candidates':[{'xy_width':p,**score[p]} for p in sort[:15]]},indent=2)+'\n');print('survey',H(sf))
