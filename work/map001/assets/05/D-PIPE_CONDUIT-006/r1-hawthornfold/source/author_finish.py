"""Create an original damp-aged paint finish from registered shared project material response, with bounded physical-scale coating-loss events. No downloaded imagery."""
from pathlib import Path
from PIL import Image
import numpy as np,math,json,hashlib,sys
from scipy.ndimage import gaussian_filter
r,z=map(lambda p:Path(p).resolve(),sys.argv[1:3]);p=r/'production/finish';p.mkdir(exist_ok=True,parents=True);W,H=768,384;Y,X=np.mgrid[0:H,0:W];u=(X+.5)/W;v=(Y+.5)/H
def source(n):
 f=z/('TEX_URB_Zinc_Weathered_001_'+n+'.png');return np.asarray(Image.open(f).convert('L').resize((W,H),Image.Resampling.LANCZOS),float)/255.
a=source('BaseColor');b=source('Roughness');F=(a-a.mean())/max(a.std(),.035);Q=(b-b.mean())/max(b.std(),.035);rng=np.random.default_rng(3085764);chips=np.zeros_like(F);high=np.zeros_like(F)
# Coating loss is sparse, chiefly on the elbow crown (rightmost quarter) and around the end edge and clip footprints. No random whole-face grit.
for i in range(530):
 x,y=rng.uniform(0,1,2);prob=.09+.6*max(math.exp(-((x-.20)/.024)**2),math.exp(-((x-.62)/.028)**2),math.exp(-((x-.78)/.045)**2),math.exp(-((x-.063)/.035)**2))
 if rng.random()>prob:continue
 rx,ry=rng.uniform(.0017,.0065),rng.uniform(.0018,.0068);angle=rng.uniform(-1.3,1.3);c,s=np.cos(angle),np.sin(angle);du,dv=u-x,v-y;t=(du*c+dv*s)/rx;w=(-du*s+dv*c)/ry;d=t*t+w*w
 chip=np.clip((1-d)*3,0,1);chips=np.maximum(chips,chip);high=np.maximum(high,np.maximum(1-d,0))
local=.3*np.exp(-((u-.80)/.12)**2-((v-.57)/.17)**2)+.25*np.exp(-((u-.18)/.07)**2-((v-.78)/.17)**2);fade=gaussian_filter(F,12)
lum=1+.035*F+.05*fade-.10*local+.015*Q;coat=np.stack((62*lum,76*lum,77*lum),axis=2);edge=np.stack((117+5*F,110+4*F,88+5*F),axis=2);rgb=np.clip(coat*(1-chips[:,:,None]*.91)+edge*chips[:,:,None]*.91,18,168)
# Coat relief is submillimetre and only surface normal. Actual broad form remains in the mesh.
# Deterministic overlapping shallow coating-highs and dents from bounded millimetre-scale lenses, not white noise.
coatrel=np.zeros_like(F);detailshade=np.zeros_like(F)
for i in range(12500):
 x,y=rng.uniform(0,1,2);rx=rng.uniform(.0007,.00165);ry=rx*rng.uniform(.75,1.25);rad=math.ceil(max(rx*W,ry*H)*1.45)+2;cx=int(x*W);cy=int(y*H);I=slice(max(0,cy-rad),min(H,cy+rad+1));J=slice(max(0,cx-rad),min(W,cx+rad+1));ds=((u[I,J]-x)/rx)**2+((v[I,J]-y)/ry)**2;lens=np.maximum(1-ds,0)**1.5
 coatrel[I,J]+=lens*rng.uniform(-.00010,.00013);detailshade[I,J]+=lens*rng.uniform(-1.0,1.)
rgb=np.clip(rgb+detailshade[:,:,None]*6.,0,255)
h=.000050*gaussian_filter(F,.65)-.00022*high+coatrel;dy,dx=np.gradient(h,.42/H,1.24/W);vec=np.stack((-dx,dy,np.ones_like(dx)),2);vec/=np.sqrt(np.sum(vec**2,axis=2,keepdims=True));nm=np.rint((vec*.5+.5)*255)
rough=np.clip(.78-.16*chips+.049*Q+.08*local+.018*detailshade,.52,.91)
Image.fromarray(rgb.astype('uint8')).save(p/'Hawthornfold_Base.jpg',quality=93,subsampling=0);Image.fromarray(np.rint(255*rough).astype('uint8')).save(p/'Hawthornfold_Rough.jpg',quality=88);Image.fromarray(nm.astype('uint8')).save(p/'Hawthornfold_Normal.jpg',quality=94,subsampling=0)
j={'source_scope':'Original authored paint design, real retained project-authored zinc base and roughness source; not photoscanned paint. Distinct restrained coating wear at curved end and pad bands; no real-world product finish engineering.','dimensions':[W,H],'localized_visible_loss_pct':float(100*(chips>.5).mean()),'normal_rg_std_8bit':[float(x)for x in nm[:,:,:2].std(axis=(0,1))],'source_donors':{f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [z/'TEX_URB_Zinc_Weathered_001_BaseColor.png',z/'TEX_URB_Zinc_Weathered_001_Roughness.png']},'output':{f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in p.glob('*.jpg')}};(r/'evidence/finish-provenance.json').write_text(json.dumps(j,indent=2)+'\n')
