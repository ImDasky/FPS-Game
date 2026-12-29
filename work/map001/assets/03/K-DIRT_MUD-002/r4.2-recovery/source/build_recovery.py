"""Explicitly NEW R4.2 recovery for K-DIRT_MUD-002, not R2.1/R3/R3.1/R3.2. Reads ordinary Git deposits only. Invoke: python build_recovery.py /path/to/K-DIRT_MUD-002/r1 . No destructive edits to any prior revision."""
from pathlib import Path
import os, sys, hashlib, json, shutil, tempfile, subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
r=Path(__file__).resolve().parents[1]; base=Path(sys.argv[1]).resolve(); fan=base/'variants/settling-fan'; p=r/'production'; e=r/'evidence'; p.mkdir(exist_ok=True); e.mkdir(exist_ok=True)
hsh=lambda pa:hashlib.sha256(pa.read_bytes()).hexdigest()
def im(pa):return np.asarray(Image.open(pa),np.float32)
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def u8(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
def rgbnorm(v):return v/np.maximum(1.e-9,np.linalg.norm(v,axis=2,keepdims=True))
def save(name,a):Image.fromarray(a).save(p/(name+'.png'),compress_level=5)
r1=base/'production'; ds=fan/'provider/registered'; source16=r1/'Ashdown_InstalledY16.png'; Y=50+35*im(source16)/65535; H,W=Y.shape
X,T=np.meshgrid((np.arange(W,dtype='f')+.5)/W,(np.arange(H,dtype='f')+.5)/H);dx=570/W;dt=970/H
def alias(role):
 a=im(ds/('Fan_'+role+'.png')); co=[T*(a.shape[0]-1),X*(a.shape[1]-1)]
 g=map_coordinates(a,co,order=1,mode='nearest') if a.ndim==2 else np.stack([map_coordinates(a[...,i],co,order=1,mode='nearest') for i in range(3)],-1)
 return g/(65535 if role=='Height16' else 255)
grain=alias('Height16'); glo,ghi=np.quantile(grain,[.02,.98]);gn=np.clip((grain-glo)/(ghi-glo),0,1)
shore=np.minimum(np.minimum(X*570,(1-X)*570),np.minimum(T*970,(1-T)*970))
# Real basin floor receives shallow silts from the high end; shape follows the underlying topography, with a gentle downstream grade rather than a geometric oval painted on the source.
# There is no invented grit: mineral height comes from the registered scan. A small windward lee at the north bank drains the otherwise level deposit.
upper=73.8 - 1.85*T + .52*X - 1.2*sm((X-.68)/.32)*sm((.46-T)/.22)
granules=1.66*(gn-.45)+.46*(gaussian_filter(gn,6)-.45)
# R4.2.1 revision: the original dry receiver has a genuinely low, organic thalweg. A watercourse must remain connected, not get plastered level with mineral fill.
# Fit a continuously connected low corridor to actual cross-section elevation; use the lower broad terrain envelope rather than porting dark photo crack pixels.
from scipy.ndimage import gaussian_filter1d
low_profile=gaussian_filter(Y,(33,46)); low_shelf=low_profile.min(axis=1,keepdims=True); prob=np.exp(-np.minimum((low_profile-low_shelf)/.98,60))
mid=gaussian_filter1d((prob*X).sum(1)/prob.sum(1),sigma=56,mode='nearest')[:,None]; side=np.abs(X-mid)*570
ch=sm((T-.15)/.18)*sm((.96-T)/.19); bank_inner=44+26*T;bank_outer=100+36*T; open_path=ch*(1-sm((side-bank_inner)/(bank_outer-bank_inner)))
# Distinct physically modeled draining condition. At thalweg the minimum flows expose the existing matched dry earth; neither a black line nor random noise.
deposit=np.maximum(0,upper+granules-Y)*sm(shore/19)*(1-open_path)
# A real unfilled high island and dry margin survive. Transfer material only through physically present fine sediment, with lower-layer contact occasionally visible in the transition.
# The previous open bed exposed dry polygonal plates and read as a line of paving. Here actual scour removes friable crests, the creek bed takes the neighboring sediment level, and a thin mineral deposit from the exact same secondary stock lies over it.
# Model those as real signed surfaces. Do not just exchange color. The receiving planter/collision stays immutable. Remaining dry margins retain the earlier source entirely.
scoured=gaussian_filter(Y,(25.,28.))-.95-.25*sm(T)
# The heavy R4.2 dry plates contain high, stable polygons; a true settled stream bed has continuous washout through their crests + a thin layer of fine stock.
cut=np.maximum(Y-scoured,0)*open_path; floor=Y-cut
veneer=(1.03+.95*gn)*open_path; particulate_fill=np.maximum(scoured-floor,0)*open_path
new_deposit=deposit+veneer+particulate_fill;z=floor+new_deposit
weight=np.maximum(sm((deposit-.07)/1.63),sm((veneer-.06)/.82)*sm(open_path/.75));tints=lin(alias('Albedo')); ochre=lin(im(r1/'Ashdown_ClayPhotograph.png')/255)
# Matching the known drainage of a sunlit urban planter, only thick alluvium remains slightly moist; unsaturated, nonmetallic, no clearcoat.
damp=sm((deposit-2)/8);c=ochre*(1-weight[...,None])+tints*(.97-.085*damp)[...,None]*weight[...,None]
dn=alias('NormalGL')*2-1; high=dn-gaussian_filter(dn,(2.5,2.5,0)); hy=z-gaussian_filter(z,2.2); gz,gx=np.gradient(hy,dt,dx);tr=rgbnorm(np.stack([.58*high[...,0]-.24*gx,.58*high[...,1]+.24*gz,np.ones_like(gz)],-1))
oldn=im(r1/'Ashdown_MineralGL.png')/127.5-1;nn=rgbnorm(oldn*(1-weight[...,None])+tr*weight[...,None]);arm=alias('ARM');old_a=im(r1/'Ashdown_ORM.png')/255
a=old_a[...,0]*(1-weight)+(1-(1-arm[...,0])*.78)*weight;rough=old_a[...,1]*(1-weight)+np.clip(arm[...,1]-.036*damp,.55,.96)*weight
save('Ashdown_ClayPhotograph',u8(srgb(c)));save('Ashdown_ORM',u8(np.stack([a,rough,np.zeros_like(a)],-1)));save('Ashdown_MineralGL',u8(.5+.5*nn));save('Ashdown_SettledSiltMask',u8(weight));save('Ashdown_InstalledY16',np.rint(np.clip((z-50)/35,0,1)*65535).astype('uint16'))
shutil.copyfile(source16,p/'Ashdown_UnfilledControlY16.png')
# R4.2's exact closed, nonuniform native LOD meshes under the retained project's verified adaptive Silt generation method. The original grid vertices/UVs are preserved on exterior contact.
with tempfile.TemporaryDirectory()as temp:
 w=Path(temp);[(w/n).mkdir() for n in ['source','production','evidence']]
 shutil.copyfile(base/'source/physical_silt.py',w/'source/physical_silt.py')
 for n in ['Ashdown_InstalledY16.png','Ashdown_UnfilledControlY16.png']:shutil.copyfile(p/n,w/'production'/n)
 subprocess.run([sys.executable,str(w/'source/physical_silt.py')],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
 for f in (w/'production').glob('*.obj'):shutil.copyfile(f,p/f.name)
 for f in (w/'evidence').glob('*.json'):shutil.copyfile(f,e/f.name)
for f in (fan/'production').iterdir():
 if f.suffix in ['.tscn','.tres']:
  text=f.read_text()
  if f.suffix=='.tres':text=text.replace('actual four-channel riverbed stock, finite wet-to-dry sediment','R4.2 new recovery: shallow two-source mineral deposition')
  if f.suffix=='.tscn':text=text.replace('metadata/asset_id =','metadata/revision = "R4.2 explicitly new recovery, same inventory slot"\nmetadata/asset_id =')
  (p/f.name).write_text(text)
sources=[source16,r1/'Ashdown_ClayPhotograph.png',r1/'Ashdown_MineralGL.png',r1/'Ashdown_ORM.png',base/'source/physical_silt.py',*sorted(ds.glob('*.png'))]
if not 30<np.mean(weight>.97)*100<89 or np.mean(weight==0)<.08:raise ValueError('deposit mask did not preserve a real contact zone')
info={'asset':'K-DIRT_MUD-002 Ashdown | R4.2 new count-neutral recovery','not_claimed':'Not identical to unavailable R2.1/R3.x; earlier restored JPEGs represent historical views only. No recreation claim for R3.x leaf. No new inventory slot, approved grade or GPU frame.','description':'0.570 x 0.970m native bounded alluvial insert: authentic photo-registered fine-earth stock exposed only where enough real sediment lies over prior dried clay. Contact with adjacent planter and original optional non-colliding fit retained.','license':'Both photographic stocks CC0, eye-candy.xyz / Poly Haven Dirt Floor and Poly Haven Mud Cracked Dry Riverbed 002. See r1/evidence/actual-registered-sediment-basis.json and r1/variants/settling-fan/evidence/sediment-fan-secondary-stock.json. Original R4.2 build, no derived commercial game art.','pin':'75c22cea19aaff3f0c4c82000ea74f8bcec9347a','source_r1_root_relative_to_asset':'r1','source_hashes_relative_to_r1':{f.relative_to(base).as_posix():hsh(f)for f in sources},'native_texture_px':[W,H],'new_photo_fully_open_percent':float(100*np.mean(weight>.97)),'original_photo_untouched_percent':float(100*np.mean(weight==0)),'added_mass_volume_cubic_centimetres':float(new_deposit.sum()*dx*dt/1000),'max_deposit_mm':float(deposit.max()),'actual_surface_minmax_mm':[float(z.min()),float(z.max())],'continuous_thalweg_centerline_x_m_minmax':[float(mid.min()*.57),float(mid.max()*.57)],'connected_central_outlet_open_above_90pct_share':float(np.mean(open_path>.90)*100),'localized_depth_delta_vs_basin_R4_formula_max_mm':float((np.maximum(0,upper+granules-Y)*sm(shore/19)-deposit).max()),'outermost_half_pixel_max_delta_mm':float(np.max(deposit[shore<.26])),'roughness_minmax':[float(rough.min()),float(rough.max())],'maps':{f.name:{'bytes':f.stat().st_size,'sha256':hsh(f)}for f in sorted(p.glob('*.png'))}}
for k in info['maps']:
 info['maps'][k]['pixels_sha256']=hashlib.sha256(np.asarray(Image.open(p/k)).tobytes()).hexdigest()
(e/'true-authored-silt.json').write_text(json.dumps(info,indent=2)+'\n')
(e/'new-recovery-source-and-construction.json').write_text(json.dumps(info,indent=2)+'\n')
print('ASHDOWN_R4.2',info['new_photo_fully_open_percent'],info['original_photo_untouched_percent'],info['added_mass_volume_cubic_centimetres'], flush=True)
