"""Serrin original board-cast face. Generate from exactly pinned ambientCG originals.
Arguments: Concrete040 2K supplier ZIP, Wood092 original 16-bit height PNG, output root.
Genuine stone/aggregate pixels supply pigment and pores. WOOD COLOR IS NEVER LOADED.
Corrected mold negative is physically separate from the mineral and from the thin positive joint fins.
Finite 768x512mm reusable tile. All sub-mm ranges are authored finish choices, not real engineering data."""
from pathlib import Path
import io,json,sys,hashlib,zipfile
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
src=Path(__file__).resolve().parent; zpath=Path(sys.argv[1]); wp=Path(sys.argv[2]);root=Path(sys.argv[3]);prod=root/'production';ev=root/'evidence';prod.mkdir(parents=True,exist_ok=True);ev.mkdir(parents=True,exist_ok=True)
pins=json.loads((src/'provenance.json').read_text());h=lambda b:hashlib.sha256(b).hexdigest()
assert h(zpath.read_bytes())==pins['concrete']['archive_sha256'] and h(wp.read_bytes())==pins['timber']['sha256']
W,H=768.,512.;nx,ny=1152,768;mm=W/nx;ng=23
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def cast8(x):return np.uint8(np.rint(np.clip(x,0.,1.)*255.))
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
def save(name,a):
 im=Image.fromarray(a);p=prod/('Serrin_'+name+'.png');im.save(p,compress_level=8);return {'name':p.name,'size':list(im.size),'mode':im.mode,'bytes':p.stat().st_size,'sha256':h(p.read_bytes())}
def sample(a,y,x):
 if a.ndim==2:return map_coordinates(a,[y,x],order=1,mode='nearest',prefilter=False)
 return np.stack([sample(a[:,:,i],y,x) for i in range(a.shape[2])],axis=2)
def stitchx(a,n,over):
 t=a[:,:n].copy();c=smooth((np.arange(over,dtype='f')+.5)/over)[None,:]
 if t.ndim==3:c=c[:,:,None]
 t[:,:over]=c*a[:,:over]+(1-c)*a[:,n:n+over]
 return t
# One bounded contiguous crop. The same bounded join is used for *all* real mineral fields.
# The join narrowly crossfades beginning and end; the interior is never tiled multiple times or mirrored.
xx=(np.arange(nx+ng,dtype='f')+.5)*mm;yy=(np.arange(ny+ng,dtype='f')+.5)*mm
Y,X=np.meshgrid(yy,xx,indexing='ij');MX=221.+X*2048/1400.;MY=614.+Y*2048/1400.
assert MX.max()<2047 and MY.max()<2047
M={}
with zipfile.ZipFile(zpath) as z:
 for role,r in pins['concrete']['fields'].items():
  b=z.read(r['name']);assert h(b)==r['sha256'];im=Image.open(io.BytesIO(b));a=np.asarray(im)
  v=a.astype('f')/(65535. if a.dtype==np.uint16 or im.mode=='I;16' else 255.);v=sample(v,MY,MX);t=stitchx(v,nx,ng).swapaxes(0,1);M[role]=stitchx(t,ny,ng).swapaxes(0,1).copy()
wood=np.asarray(Image.open(wp),dtype=np.float32)/65535.;assert wood.shape==(1024,1024)
qy,qx=np.gradient(gaussian_filter(wood,2));eig,vec=np.linalg.eigh(np.array([[np.sum(qx*qx),np.sum(qx*qy)],[np.sum(qx*qy),np.sum(qy*qy)]]))
assert eig[1]/eig[0]>6 and abs(vec[1,0])>.94
xb=(np.arange(nx,dtype='f')+.5)*mm;yb=(np.arange(ny,dtype='f')+.5)*mm
Y,X=np.meshgrid(yb,xb,indexing='ij');boardH=np.zeros((ny,nx),'f');fins=boardH.copy();wear=boardH.copy()
ys=[0.,118.,256.,363.,512.]
# Disjoint ribbons across original timber width; variable grain and a different segment of the long source axis.
cuts=[(24.,182.,62.,849.,False),(237.,405.,104.,938.,True),(461.,648.,39.,831.,False),(720.,928.,122.,956.,True)]
stats=[]
for i,(sx0,sx1,sy0,sy1,rev) in enumerate(cuts):
 ya,yz=ys[i:i+2];sel=(yb>=ya)&(yb<yz);u=xx/W;v=(yb[sel]-ya)/(yz-ya)
 AX=np.broadcast_to((sx0+(sx1-sx0)*v)[:,None],(len(v),nx+ng))
 AY=np.broadcast_to((sy1+(sy0-sy1)*u if rev else sy0+(sy1-sy0)*u)[None,:],AX.shape)
 assert min(AY.min(),AX.min())>=0 and max(AY.max(),AX.max())<1023
 orig=stitchx(sample(wood,AY,AX),nx,ng)
 # Exclude broad board relief from pigment; rolled crown retains a local natural fiber imprint.
 slowly=gaussian_filter(orig,sigma=(13./mm,33./mm),mode=('reflect','wrap'))
 read=gaussian_filter(orig,sigma=.48/mm,mode=('reflect','wrap'))-slowly
 body=-.49*np.clip(read/.102,-1.76,1.38) # retain the wider positive swell where genuinely deep grooves impressed; most fibers remain below 0.3mm
 # modest board-wise mold camber, with zero face-depth offsets at the nominal seams
 v2=v[:,None];cam=(.036+(.013*i))*np.sin(np.pi*v2)*(1.-.28*np.cos(xb[None,:]*2*np.pi/W+.57*i))
 boardH[sel]=body+cam
 corr=float(np.corrcoef(read.ravel(),(body).ravel())[0,1]);assert corr<-.99
 stats.append({'board':i+1,'y_mm':[ya,yz],'wood_source_xyxy':[sx0,min(sy0,sy1),sx1,max(sy0,sy1)],'grain_reversed_along_world_x':rev,'negative_height_correlation':corr,'grain_p05_p95_mm':np.percentile(body,[5,95]).tolist()})
# Minute raised fins from distinct separations in the form. Not uniform recessed lines carved into the concrete.
# Short lost intervals represent real local removal of fin material; each has an independently asymmetric ramp.
duty=[]
for i,y0 in enumerate(ys[:-1]):
 curve=y0+.68*np.sin(2*np.pi*X/W+i*.62)+.34*np.sin(6*np.pi*X/W+i*.32)
 dd=(Y-curve+H/2)%H-H/2
 near=np.maximum(dd,0);back=np.maximum(-dd,0)
 width=.61+.18*(1+np.sin(4*np.pi*X/W+i*1.3))
 bead=np.exp(-(near/(width*1.85))**1.22-(back/width)**1.44)
 xx2=xb[None,:];g=np.ones((1,nx),'f')
 for center,span in [[(69+114*i)%W,14.+3*i],[(493+91*i)%W,21.-2*i]]:
  distance=np.abs((xx2-center+W/2)%W-W/2);g*=.06+.94*smooth((distance-span/2)/5.5)
 amp=(.57+.16*i+.06*np.cos(4*np.pi*X/W+i))*g
 fins+=amp*bead;wear=np.maximum(wear,bead*g)
 duty.append({'seam_mm':y0,'lost_intervals_along_x_mm':[(69+114*i)%W,(493+91*i)%W],'max_added_mm':float(np.max(amp))})
rawH=M['height'];mineral=.92*(rawH-gaussian_filter(rawH,13/mm,mode='wrap'))
platen=gaussian_filter(mineral,.78/mm,mode='wrap')
z=platen+boardH+fins
lo,hi=-1.1,1.85;assert z.min()>lo and z.max()<hi
scale=lambda t:np.uint16(np.rint(np.clip((t-lo)/(hi-lo),0.,1.)*65535))
q=scale(z)
# Near 16-bit mesh samples authored local geometric relief directly. Full and residual tangent normals are distinct.
def grad(a):return (np.roll(a,-1,1)-np.roll(a,1,1))/(2*mm),(np.roll(a,-1,0)-np.roll(a,1,0))/(2*mm)
sx,sy=grad(z);tn=M['normal']*2-1.;cx=-tn[:,:,0]/np.maximum(.3,tn[:,:,2]);cy=tn[:,:,1]/np.maximum(.3,tn[:,:,2])
cx-=gaussian_filter(cx,1.1/mm,mode='wrap');cy-=gaussian_filter(cy,1.1/mm,mode='wrap')
# UV and image Y go together on the upright front; +G tangent is the opposite image-down direction.
def nm(a,b):return cast8(unit(np.stack([-a,b,np.ones_like(a)],2))*.5+.5)
grain=boardH-gaussian_filter(boardH,3/mm,mode='wrap')
base=M['base']*(1.-.012*wear[:,:,None]) # concrete pigment only; no sauce baked in for virtual shadow
rough=np.clip(M['rough']+.017*np.clip(np.abs(grain)/.18,0,1)-.046*wear,.27,.96)
orm=np.stack([M['ao'],rough,np.zeros_like(rough)],2)
out=[save('BaseColor',cast8(base)),save('ORM',cast8(orm)),save('NormalMicroGL',nm(.63*cx,.63*cy)),save('NormalFlatGL',nm(sx+.63*cx,sy+.63*cy)),save('Relief16',q)]
# 16-bit single-channel master is not automatically a displacement multiplier in runtime.
# The coarse far/clay witness and deliberate flat control keep the same UVs and set the physical amplitudes explicitly.
checks={'id':'K-CONCRETE-003 / Serrin new R1','scope':'Source first; no GPU/map/visual acceptance. A true analytic first-person witness is paired separately.','tile_mm':[W,H],'size_px':[nx,ny],'authored_height_encoding_mm':[lo,hi],'genuine_relief_percentiles_mm':np.percentile(z,[0,1,5,50,95,99,100]).tolist(),'mineral_source_crop_px':[221,614,float(MX.max()),float(MY.max())],'mineral_nominal_pitch_mm':1400/2048,'working_pitch_mm':mm,'single_bounded_periodic_join_mm':ng*mm,'wood_structure_tensor_long_axis_xy':vec[:,0].tolist(),'wood_anisotropy':float(eig[1]/eig[0]),'timber_disjoint_regions':stats,'joint_fin_regions':duty,'source_checks':{'timber_pigment_used':False,'wood_height_only':True,'complete_wood_height_sha256':h(wp.read_bytes()),'mineral_source_zip_sha256':h(zpath.read_bytes()),'authored_fields_finite':bool(np.isfinite(z).all()),'reused_photograph_to_paint_a_fake_seam':False},'files':out,'performance':'No measured target rendering budget or game integration.'}
(ev/'authored-fields.json').write_text(json.dumps(checks,indent=2)+'\n');print(len(out),sum(x['bytes'] for x in out),checks['genuine_relief_percentiles_mm'])

