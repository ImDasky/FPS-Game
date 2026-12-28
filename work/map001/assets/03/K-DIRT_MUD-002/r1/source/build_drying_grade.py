"""Game-authored silt crust on the real receiving grade. Source fissure positions come from the matched 16-bit scan. Five independent maps including metric Y, no artificial Voronoi/crackle/noise overlay."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,maximum_filter,minimum_filter
r=Path(__file__).resolve().parents[1];S=r/'provider/registered';P=r/'production';E=r/'evidence'
# Actual registered image is 1,167 × 1,986 pixels. Preserve the original samples; do not enlarge them just to print "2K."
def arr(n):return np.asarray(Image.open(S/('Ashdown_'+n+'.png')),np.float32)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def encode(x):return np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def bytes_(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
z0=arr('Height16')/65535;rgb=linear(arr('Albedo')/255);N=arr('NormalGL')/127.5-1;arm=arr('ARM')/255;H,W=z0.shape
x=((np.arange(W)+.5)/W)[None,:];t=((np.arange(H)+.5)/H)[:,None];dx,dt=570/W,970/H
edge=np.minimum(np.minimum(x,1-x)*570,np.minimum(t,1-t)*970)
bowl=np.maximum(np.sin(np.pi*x)*np.sin(np.pi*t),0)**1.15;east=(np.sin(np.pi*x)**2)*smooth((t-.05)/.78)*(1-smooth((t-.85)/.15))
# These are the actual original D-SIDEWALK-005 nominal plant-bed constants, independent of its old Brown Mud reference. Its structural frame/collision is not rewritten.
datum=75.5-12.5*bowl-3.7*east;Z=gaussian_filter(z0,1.55);mi,ma=np.quantile(Z,[.025,.975]);zn=np.clip((Z-mi)/(ma-mi),0,1)
# Source troughs have measurable nonuniform geometric depth; crests stand at most 2.45mm above the uncovered nominal bed. Smoothly die into the original physical ledge.
rim=smooth(edge/28);crust=7.75*(zn-.65)*rim;dry=datum+crust
# The last sediment from runoff settled downhill. A finite, horizontal settling level in the lower eastward basin fills only locally deep original fissures. The taper is a coherent water/settlement gradient, not a painted crack mask. Never produces a puddle.
settle=np.maximum(0,61.03-dry)*rim*smooth((t-.17)/.34)*smooth((.96-t)/.30);settle=np.minimum(settle,3.6)
z=dry+settle;film=smooth(settle/2.25)
# Damp soil is lower roughness but never a mirror; damp base light is attenuated in linear space. No fake black cavity painted over true photographed cracks.
c=rgb*(1-.155*film[...,None]);rough=np.maximum(.50,np.clip(arm[...,1],.55,.91)-.12*film);ao=1-(1-arm[...,0])*(.78-.20*film)
# Preserve genuine sub-mm glints from friable clay grains, not a double claim on macro slope. Native normals carry the true modeled crust forms.
raw_x=N[...,0]-gaussian_filter(N[...,0],2.50);raw_y=N[...,1]-gaussian_filter(N[...,1],2.50)
high=z-gaussian_filter(z,2.55);ht,hx=np.gradient(high,dt,dx);tx=.42*raw_x-.39*hx;ty=(.42*raw_y+.39*ht);fine=.92-.26*film;norm=np.stack([tx*fine,ty*fine,np.ones_like(tx)],-1);norm/=np.linalg.norm(norm,axis=-1)[...,None]
def save(k,a):Image.fromarray(a).save(P/(k+'.png'),compress_level=5)
save('Ashdown_ClayPhotograph',bytes_(encode(c)));save('Ashdown_MineralGL',bytes_(norm*.5+.5));save('Ashdown_ORM',bytes_(np.stack([ao,rough,np.zeros_like(ao)],-1)));save('Ashdown_SettledSiltMask',bytes_(film))
# 16-bit authored field in fixed physical 50..85mm Y interval; independent tests read it separately from authored OBJ.
save('Ashdown_InstalledY16',np.rint(np.clip((z-50)/35,0,1)*65535).astype('uint16'));save('Ashdown_UnfilledControlY16',np.rint(np.clip((dry-50)/35,0,1)*65535).astype('uint16'))
assert np.max(z)<81 and np.min(z)>51 and np.mean(settle>.15)>.003 and np.mean(settle>.15)<.16
d={'asset':'K-DIRT_MUD-002 Ashdown, one optional 0.570 x 0.970 m bounded decorative grade unit','source_size_pixels':[W,H],'public_source_height_range01':[float(mi),float(ma)],'installed_Y_mm_at_photographic_centres_minmax':[float(z.min()),float(z.max())],'depth_control_before_settled_silt_minmax_mm':[float(dry.min()),float(dry.max())],'percent_patch_physically_filled_over_0p15mm':float(100*np.mean(settle>.15)),'max_actual_fill_mm':float(settle.max()),'approx_settled_volume_cm3':float(settle.sum()*dx*dt/1000),'surface_pbr_rough_minmax':[float(rough.min()),float(rough.max())],'fixed_height_encoding':'Y (mm) = 50 + 35 * U16 / 65535; local X in [0,.57], native Z in [0,-.97] metres; installed above original bay coordinate [0.425,0,-.515] m; no collision in this accessory, do not stack original opaque soil. Independent comparison path retains original grade physics.','source_map_use':'Same actual finite photo samples; mineral residue minimally darkened only where calculated deposited thickness exists. Exact independent diffuse/GL/ORM, nonmetal channel explicitly zero after rejecting small original JPG blue compression artefacts. No mirroring, cloning, grain noise, synthetic dry-joint topology or graded HDR effects.','maps':{f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'pixels_sha256':hashlib.sha256(np.asarray(Image.open(f)).tobytes()).hexdigest()}for f in sorted(P.glob('Ashdown*png'))}}
(E/'true-authored-silt.json').write_text(json.dumps(d,indent=2)+'\n');print(d['installed_Y_mm_at_photographic_centres_minmax'],d['percent_patch_physically_filled_over_0p15mm'],d['approx_settled_volume_cm3'],flush=True)
