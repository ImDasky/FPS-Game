"""Select non-uniform physical motifs by local multi-scale edge/relief energy and search all other positions. This differs from lattice and known-offset survey."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy import ndimage,signal
import numpy as np,json
r=Path(__file__).resolve().parents[1];ds=3;d=r/'source/maps';read=lambda f:np.array(Image.open(d/f),np.float32)
a=read('soil_color.png')@np.array([.2126,.7152,.0722],np.float32);h=read('soil_height8.png');room=read('soil_orm.png');N=read('soil_normal_gl.png');maps=[ndimage.gaussian_filter(z,1.6)[::ds,::ds].astype('float64')for z in [a,h,room[:,:,0],room[:,:,1],N[:,:,1]]];ny,nx=maps[0].shape
score=np.zeros((ny,nx))
for m,c in zip(maps,[.4,.2,.2,.1,.1]):
 for s0 in [1.8,4.6]:
  eg=ndimage.gaussian_gradient_magnitude(m,s0);eg=ndimage.uniform_filter(eg,10);score+=c*(eg/np.mean(eg))
score[:26]=0;score[-26:]=0;score[:,:26]=0;score[:,-26:]=0;pts=[];yy,xx=np.ogrid[:ny,:nx]
for i in range(38):
 y,x=np.unravel_index(np.argmax(score),score.shape);pts.append((int(x),int(y)));score[(yy-y)**2+(xx-x)**2<29**2]=0
cases=[]
for w in [23,35]:
 kern=np.ones((w,w));av=[]
 for c in maps:
  p=signal.fftconvolve(c,kern,'valid');sq=signal.fftconvolve(c*c,kern,'valid');av.append(np.sqrt(np.maximum(1e-10,sq-p*p/(w*w))))
 for x,y in pts:
  x0=x-w//2;y0=y-w//2;cs=[]
  for c,v in zip(maps,av):
   t=c[y0:y0+w,x0:x0+w].copy();t-=t.mean();cs.append(signal.fftconvolve(c,t[::-1,::-1],'valid')/np.maximum(v*(t*t).sum()**.5,1e-12))
  population=np.median(np.stack(cs),axis=0);gy,gx=np.ogrid[:population.shape[0],:population.shape[1]];population[(gx-x0)**2+(gy-y0)**2<(w+6)**2]=-2;y1,x1=np.unravel_index(np.argmax(population),population.shape);vs=[float(c[y1,x1])for c in cs]
  cases.append({'raw_xy1':[x0*ds,y0*ds],'raw_xy2':[int(x1*ds),int(y1*ds)],'edge_width':w*ds,'median':float(np.median(vs)),'roles_albedo_height_AO_roughness_normal':vs})
cases.sort(key=lambda z:-z['median']);p=r/'evidence/independent-motif-repeat-probes.json';p.write_text(json.dumps({'method':'38 independently-selected high-gradient/relief features at each of distinct 69px and 105px supports (76 total), each searched over every sufficiently separated new origin in 3px steps, 5 registered channels. Not a no-repeats proof.','results':cases},indent=2)+'\n');im=Image.open(d/'soil_color.png').convert('RGB');out=Image.new('RGB',(477,370),'#2e3235');dd=ImageDraw.Draw(out)
for i,k in enumerate(cases[:4]):
 for j,n in enumerate(['raw_xy1','raw_xy2']):
  x,y=k[n];w=k['edge_width'];view=im.crop((x-6,y-6,x+w+6,y+w+6));view.thumbnail((102,135));out.paste(view,((i%2)*237+j*111+2,(i//2)*180+3))
 dd.text(((i%2)*237+3,(i//2)*180+123),f"{k['median']:.3f} | {w}px",fill='white')
out.save(r/'evidence/candidate-strongest-motif-pairs.jpg',quality=93);print([(v['edge_width'],round(v['median'],3),[round(z,3) for z in v['roles_albedo_height_AO_roughness_normal']])for v in cases[:5]])
