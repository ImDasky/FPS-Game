"""Oriel Reach | one finite original 800x240mm exterior stone belt: genuine weathered splits, physically calmer drafted margins, no colored faux construction joint."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,maximum_filter
r=Path(__file__).resolve().parents[1];P=r/'production';S=r/'provider/registered';E=r/'evidence'
receipt=json.loads((E/'registered-stock.json').read_text());W,H=2048,614;SX,SY=800/W,240/H
def load(f):return Image.open(S/f)
def linear(s):return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def encode(s):return np.where(s<=.0031308,s*12.92,1.055*np.maximum(0,s)**(1/2.4)-.055)
def u8(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
base=np.empty((H,W,3),np.float32);orm=np.empty_like(base);norm=np.empty_like(base);rel=np.empty((H,W),np.float32);margins=np.empty((H,W),np.float32)
facts=[]
# Coordinates in mm in 800x240 nominal socket; all externally visible seams are actual empty/bedded geometry.
for label,a,b,lo,hi,sel in [('Long',3,511,3,237,(0,1316)),('Short',517,797,3,237,(1316,2048))]:
 ix0,ix1=sel; nx=ix1-ix0; xx=((np.arange(ix0,ix1)+.5)*SX)[None,:];yy=(240-(np.arange(H)+.5)*SY)[:,None]
 # Clamp pixels outside stone to actual edge stock: runtime texture alone must not create a fake black joint.
 X=np.broadcast_to(np.clip((xx-a)/(b-a),0,1),(H,nx));Y=np.broadcast_to(np.clip((hi-yy)/(hi-lo),0,1),(H,nx))
 def sample(name,mono):
  img=np.asarray(load(label+'_'+name+'.png'),dtype=np.float32);n=65535 if name=='Height16'else 255
  from scipy.ndimage import map_coordinates
  coords=[Y*(img.shape[0]-1),X*(img.shape[1]-1)]
  return (map_coordinates(img,coords,order=1,mode='nearest') if img.ndim==2 else np.stack([map_coordinates(img[...,k],coords,order=1,mode='nearest')for k in range(img.shape[-1])],-1))/n
 D=linear(sample('Albedo',False));A=sample('AO',True);R=sample('Rough',True);N=sample('NormalGL',False)*2-1;Z=sample('Height16',True)
 # A split field between cut margins. Slight local dressing overruns are constrained by real local Stock-H ridges; not cellular/noise weathering.
 dg=np.minimum(np.minimum(xx-a,b-xx),np.minimum(yy-lo,hi-yy)); dh=np.minimum(yy-lo,hi-yy); dv=np.minimum(xx-a,b-xx)
 loc=gaussian_filter(Z,4,(0,0))-.5
 horizontal=dh- (9.4+.55*np.cos((xx-a)*.032)+.35*np.sin((xx-a)*.070)+1.5*loc)
 vertical=dv- (11.8+.45*np.cos((yy-lo)*.059)+.37*np.sin((yy-lo)*.13)+1.8*loc)
 part=smooth((np.minimum(horizontal,vertical)+.6)/2.8)
 # Draft mark channels lightly traversing each cut run end naturally at the shoulder. Raised split face remains the registered quarry striation, not synthetic noise.
 stock_low=gaussian_filter(Z,2.0);mn,mx=np.quantile(stock_low[8:-8,8:-8],[.025,.975]);zn=np.clip((stock_low-mn)/(mx-mn),0,1)
 # 1.3..7.8mm split above a 19.3mm installed face base; undulating local grain retained. Dressed margins sit on a shallow 20.0mm plane.
 plateau=20.00+.12*(gaussian_filter(Z,6)-.5);peak=20.95+6.15*zn
 phase=(xx if label=='Long' else xx-1.15)+.30*np.sin(yy/37)
 # Select 8 coarse interruptions per long margin; not a perfectly uniform comb or a generic noise mask.
 stepx=5.65+.48*np.sin((xx-a)/61)+.27*np.cos((xx-a)/31)
 line=np.mod(phase+.15*yy,stepx);tool=.095*np.exp(-((line-.47)/.47)**2)*(.65+.35*np.cos((xx-a)/37))
 tool*=smooth((dh-1.5)/2)*smooth((14.-dh)/4)
 # Actual tiny arris radius. Secondary split at irregular center/margin contact is not painted into the base channel.
 arris=.62*(1-smooth(np.maximum(dg,0)/1.15))
 z=(1-part)*(plateau-tool)+part*peak-arris
 # Original stock dark patina is retained centrally. Drafted face uses same local mineral donor and no invented grout/color line.
 bright=maximum_filter(gaussian_filter(D,(1.35,1.35,0)),size=(9,9,1));draft=.61*D+.39*bright
 color=D*part[...,None]+draft*(1-part[...,None]);rough=np.clip(R*.83+.125,.44,.94)*(part)+np.clip(.55+.13*(R-.5),.46,.7)*(1-part)
 # Maximal shallow path preserving physical angle across real longitudinal split. Detail normals remove stored donor geometry represented by the new height mesh.
 GY,GX=np.gradient(z,SY,SX);hf=z-gaussian_filter(z,2.2);hy,hx=np.gradient(hf,SY,SX)
 tx=N[...,0]-gaussian_filter(N[...,0],2.4);ty=N[...,1]-gaussian_filter(N[...,1],2.4)
 tx=part*(.38*tx-.36*hx)+(1-part)*(-.3*hx);ty=part*(.38*ty+.36*hy)+(1-part)*(.3*hy)
 normals=np.stack([tx,ty,np.ones_like(tx)],-1);normals/=np.linalg.norm(normals,axis=2)[...,None]
 sl=np.s_[:,ix0:ix1];base[sl]=encode(color);orm[sl]=np.stack([1-(1-A)*(.24+.71*part),rough,np.zeros_like(part)],-1);norm[sl]=.5+.5*normals;rel[sl]=z;margins[sl]=1-part
 facts.append({'id':label,'x_range_mm':[a,b],'y_range_mm':[lo,hi],'split_face_z_minmax_mm':[float(z[part>.98].min()),float(z[part>.98].max())],'drafted_face_z_minmax_mm':[float(z[(part<.02)&(dg>2)].min()),float(z[(part<.02)&(dg>2)].max())],'stock_normalization_percentiles':[float(mn),float(mx)],'split_and_margin_same_photographic_source':True})
for name,x in [('Oriel_CutStock',base),('Oriel_MicroGL',norm),('Oriel_ORM',orm),('Oriel_DraftedMargin',margins)]:Image.fromarray(u8(x)).save(P/(name+'.png'),compress_level=5)
# 16-bit normalized height in a fixed 16..28mm interval; independent native mesh builder explicitly consumes this registered input.
Image.fromarray(np.rint(np.clip((rel-16)/12,0,1)*65535).astype('uint16')).save(P/'Oriel_TrueFaceZ16.png',compress_level=5)
d={'asset':'K-STONE-003 Oriel Reach','regions':facts,'canvas_px':[W,H],'canvas_mm':[800,240],'metric_face_data':'Oriel_TrueFaceZ16: Z mm = 16 + 12*integer/65535. This is authored from vendor displacement at controlled relief depth, not a calibrated dimensional scan. No gameplay collision claim.','source_basis':'Two physically distinct rectangles with 16-bit source. Split vs drafted area, not uniform weathering; normalized height in each usable face. Nonmetal channel is zero, normal file carries fine residual only. Roughness/base/AO remain co-registered.','total_actual_visible_seam_width_mm':6,'output':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in sorted(P.glob('Oriel*png'))}}
(E/'original-finish-and-depth.json').write_text(json.dumps(d,indent=2)+'\n');print([(f['id'],f['split_face_z_minmax_mm'],f['drafted_face_z_minmax_mm'])for f in facts],flush=True)
