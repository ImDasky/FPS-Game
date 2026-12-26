"""Farrow R4. Registered 4K bare-plaster detail from one independently surveyed actual region.
15 R1 stamped ridges are NOT reused: interlocking broad blade fields with interrupted, asymmetric release tails.
This is authored material construction, not calibrated survey height or a new whole-source scan."""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from registered16 import load_crop
D=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);pins=json.loads((D/'evidence/input-pins-4k.json').read_text())['files']
pre=json.loads((D/'evidence/chosen-region.json').read_text());assert pre['r3_positive_control']['original_R3_suspect_y128_verified'] and pre['r3_positive_control']['strong_pairs']>=5 and pre['choice']['strong_pairs']==0 and pre['choice']['max_joint']<.63
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
N=1536; B=48; mm=.25; G=256; span=384.; origin=tuple(pre['chosen_source_origin_mm_xy']); P=4096
Q=(np.arange(N+B,dtype='f')+.5)*mm
xx=(origin[0]+Q)*P/1000-.5;yy=(origin[1]+Q)*P/1000-.5
x0=int(np.floor(xx[0]));y0=int(np.floor(yy[0]));x1=int(np.ceil(xx[-1]))+1;y1=int(np.ceil(yy[-1]))+1
Y,X=np.meshgrid(yy-y0,xx-x0,indexing='ij');coords=np.array([Y,X]);img={};alph={}
for role,row in pins.items():
 pp=D/'provider'/row['filename'];assert H(pp)==row['sha256'];raw=load_crop(pp,x0,y0,x1,y1)
 a=raw[:,:,-1];alph[role]=[int(a.min()),int(np.median(a)),int(a.max()),int(np.sum(a<.97*65535))]
 assert alph[role][-1]==0,(role,alph[role])
 channels=[]
 for i in range(raw.shape[2]-1):channels.append(map_coordinates(raw[:,:,i].astype('f')/65535.,coords,order=1,mode='nearest'))
 img[role]=np.stack(channels,axis=-1)
def lums(k):return k[:,:,:3]@np.array([.2126,.7152,.0722],dtype='f')
def photomatch(x):
 # register seam across all fields, do not choose seams separately based on color
 return np.stack((lums(x['Diffuse'])*2.5,x['Displacement'][:,:,0]*1.8,x['Rough'][:,:,0],x['nor_gl'][:,:,0]*.45,x['nor_gl'][:,:,1]*.45),axis=2)
def seam(c):
 rows,cols=c.shape;lo=5;hi=cols-5;cx=cols//2;cost=c[0].astype(float);cost+=np.abs(np.arange(cols)-cx)*.21;cost[:lo]=1e8;cost[hi:]=1e8;trace=np.zeros((rows,cols),dtype=np.int8)
 for y in range(1,rows):
  z=np.vstack((np.r_[1e8,cost[:-1]]+.017,cost,np.r_[cost[1:],1e8]+.017));idx=np.argmin(z,axis=0);trace[y]=idx-1;cost=c[y]+np.min(z,axis=0);cost[:lo]=1e8;cost[hi:]=1e8
 # same starting/ending middle join in the x-periodic second pass, prevent corner zipper
 t=np.zeros(rows,dtype=int);t[-1]=cx
 for y in range(rows-1,0,-1):t[y-1]=t[y]+trace[y,t[y]]
 return t
def stitch(data):
 v=photomatch(data);err=np.sum(abs(v[:,:B]-v[:,N:N+B]),axis=2);cut=seam(err);mask=np.clip((cut[:,None]+1.-np.arange(B)[None,:])/2.,0,1)[:,:,None]
 res={}
 for k,a in data.items():
  t=a[:,:N].copy();t[:,:B]=t[:,:B]*(1-mask)+a[:,N:N+B]*mask;res[k]=t
 return res,cut
zz,cutx=stitch(img); zz={k:a.transpose(1,0,2) for k,a in zz.items()};zz,cuty=stitch(zz);zz={k:a.transpose(1,0,2).copy() for k,a in zz.items()};del img
S=zz['Displacement'][:,:,0];bio=zz['Rough'][:,:,0];ao0=zz['AO'][:,:,0];col=zz['Diffuse'];tn=2*zz['nor_gl']-1
X,Y=np.meshgrid((np.arange(N,dtype='f')+.5)*mm,(np.arange(N,dtype='f')+.5)*mm);wrap=lambda a:(a+span*.5)%span-span*.5
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
coarse=gaussian_filter(S,2.2/mm,mode='wrap');broad=gaussian_filter(S,18/mm,mode='wrap')
# Normalized source displacement only: absolute millimeter amplitudes are art choices, not field measurements.
sub=.94*(S-coarse)+.94*(coarse-broad)+.50*(broad-np.median(broad))
D0=np.zeros((N,N),dtype='f');beds=D0.copy();mark=D0.copy();lift=D0.copy()
# independent spread passes: mixing is maximum surviving pressure footprint, not additive repeated ribbons.
passes=[
 (53,63,-17,132,49,3.1,.087),(159,78,-9,167,55,-1.9,.074),(286,51,-20,166,65,4.1,.101),
 (64,155,-26,142,62,2.8,.093),(206,155,-31,185,77,3.5,.102),(339,129,-15,128,54,1.6,.065),
 (32,244,6,141,56,2.6,.089),(151,258,-18,173,70,-2.3,.086),(294,228,-11,153,69,2.1,.076),
 (75,345,-9,167,68,1.4,.081),(247,333,-27,178,64,3.2,.104)]
for j,(cx,cy,angle,L,W,bend,force) in enumerate(passes):
 a=np.deg2rad(angle);u=np.cos(a)*wrap(X-cx)+np.sin(a)*wrap(Y-cy);v=-np.sin(a)*wrap(X-cx)+np.cos(a)*wrap(Y-cy);q=u/L+.5
 trace=bend*(4*(q-.5)**2-.4)+.85*np.sin(u*.031+j*.93)+.19*np.sin(u*.23+.6*j)
 dv=v-trace;inlen=smooth((q+.02)/.18)*(1-smooth((q-.74)/.29))
 # tool field is broad on the working side and feathered at the exit; no symmetrical gaussian crown
 border=2.4+1.2*np.cos(.75*j+u*.017)
 wide=(smooth((dv+W*1.1)/(W*.40))*(1-smooth((dv-1.)/(border*1.36)))*inlen)
 # ridges form on discontinuous loaded intervals, not along the whole stroke. Grain interrupts the blade.
 w1=smooth((q-.31-(j%3)*.042)/.13)*(1-smooth((q-.55-(j%2)*.045)/.10))
 w2=(.33+.16*(j%3))*smooth((q-.73)/.055)*(1-smooth((q-.85)/.075))
 substrate=smooth((.64-S)*6.5)
 tail=(w1+w2)*inlen*(.20+.80*substrate)
 ridge=force*tail*(np.exp(-np.maximum(0,dv)/(1.13+.21*(j%4)))*np.exp(-np.maximum(0,-dv)/(5.7+.37*(j%5))))
 # edge-only thin supernatant / intermittent drag fissure (no ubiquitous ring outlining a sink)
 scar=force*.24*w2*inlen*np.exp(-.5*((dv+4.4+.4*np.sin(u*.07))/.62)**2)
 D0=np.maximum(D0,.034*wide+ridge)-scar;mark=np.maximum(mark,tail*(np.abs(dv)<4));beds=np.maximum(beds,wide);lift=np.maximum(lift,tail*np.exp(-abs(dv)/3.))
# Source already contains fine stone/pores. No second copy of encoded slopes on physically displaced surface.
shape=sub+D0
macro=gaussian_filter(sub,1.18/mm,mode='wrap')+D0
g=np.arange(G,dtype='f')*(N/G)-.5;gy,gx=np.meshgrid(g,g,indexing='ij');mg=map_coordinates(macro,[gy,gx],order=1,mode='grid-wrap');lo=-.44;hi=.62
if mg.min()<lo or mg.max()>hi:raise ValueError(('geometry calibration insufficient',mg.min(),mg.max()))
enc=lambda v:(np.rint(np.clip(v,0,1)*255)).astype(np.uint8)
Q=enc((mg-lo)/(hi-lo)); interp=map_coordinates(Q.astype('f')/255*(hi-lo)+lo,[Y*G/span,X*G/span],order=1,mode='grid-wrap')
def grad(t):return ((np.roll(t,-1,axis=1)-np.roll(t,1,axis=1))/(2*mm),(np.roll(t,-1,axis=0)-np.roll(t,1,axis=0))/(2*mm))
# Use the real captured normal's high-frequency residual only; lower frequencies come from coherent displacement.
dx,dy=grad(shape);ix,iy=grad(interp);nx=-tn[:,:,0]/np.maximum(.28,tn[:,:,2]);ny=tn[:,:,1]/np.maximum(.28,tn[:,:,2]);hx=nx-gaussian_filter(nx,.85/mm,mode='wrap');hy=ny-gaussian_filter(ny,.85/mm,mode='wrap')
px=dx+.47*hx;py=dy+.47*hy
def norm(x,y):
 k=np.stack([-x,y,np.ones_like(x)],axis=2);k/=np.linalg.norm(k,axis=2,keepdims=True);return enc(k*.5+.5)
luma=lums(col); # local source color and material patina preserved. Pressed binder slightly lighter only where actual tool passed.
coating=col*(.94+.018*beds[:,:,None])+.043*luma[:,:,None]+(.009*beds-.006*lift)[:,:,None]
rough=np.clip(.17+.89*bio-.072*beds-.032*lift,.40,.94);ao=np.clip(1.-.34*np.maximum(0.,(np.percentile(ao0,80)-ao0)),.76,1)
pore=np.clip(1.-smooth((S-np.percentile(S,4))/(np.percentile(S,25)-np.percentile(S,4))),0,1)
def png(name,a):Image.fromarray(a).save(out/name,optimize=True)
png('Farrow_BaseColor.png',enc(coating));png('Farrow_AO_Rough_Wear.png',np.stack([enc(ao),enc(rough),enc(pore)],2))
png('Farrow_NormalPhysical.png',norm(px-ix,py-iy));png('Farrow_NormalFlat.png',norm(px,py));png('Farrow_MeshHeight.png',Q)
hi16lo=-.75;hi16hi=.95; assert shape.min()>=hi16lo and shape.max()<=hi16hi;png('Farrow_Height16.png',np.uint16(np.rint((shape-hi16lo)/(hi16hi-hi16lo)*65535)))
r={'id':'K-PLASTER-003 R4','authority':'Actual original Farrow R4 construction on 5 registered CC0 photographs/derived measured-source channels from Grey Plaster 03 / Rob Tuytel, https://polyhaven.com/a/grey_plaster_03. Not an untouched scan and metric relief is authored. Whole donor rejected for repeated defects; use only audited bounded region.','pinned_sources':pins,'width_mm':span,'raw_resolution':P,'registered_source_origin_mm_xy':origin,'source_rect_in_pixel_xyxy':[x0,y0,x1,y1],'output_N':N,'overlap_mm':B*mm,'overlap_method':'same constrained low-cost boundary cut for all PBR fields, 0.5mm transition; full 384 mm symmetric repeat verified separately','seam_paths':{'vertical_xy_sha256':hashlib.sha256(cutx.astype('<i2').tobytes()).hexdigest(),'horizontal_xy_sha256':hashlib.sha256(cuty.astype('<i2').tobytes()).hexdigest()},'16bit_alpha_range_image_and_count_below_97pct':alph,'input_crop_repeat_screen':pre,'tool_fields':len(passes),'actual_geometry_range_mm':[float(mg.min()),float(mg.max())],'native_height_calibration_mm':[lo,hi],'source_height16_calibration_mm':[hi16lo,hi16hi],'full_height_range_mm':[float(shape.min()),float(shape.max())],'deposition_max_mm':float(D0.max()),'roughness_p1_p50_p99':np.percentile(rough,[1,50,99]).tolist(),'pbr_roles':'Nonmetal; R short-range AO, G roughness, B substrate pore mask. Near normal excludes physical lower-scale slopes, far retains full native shape equivalent. No emissive, opacity, albedo-multiplied AO or claim of field measurement.','files':{f.name:{'sha256':H(f),'bytes':f.stat().st_size} for f in sorted(out.glob('Farrow_*.png'))}}
(out/'original-fields.json').write_text(json.dumps(r,indent=2)+'\n')
print('true full and macro',r['full_height_range_mm'],r['actual_geometry_range_mm'],'deposition_mm',r['deposition_max_mm'])
