"""Source-coherent optical repair on one existing tile interior, not a new material and not altered physical geometry. Preserve actual stock albedo, ARM, both normals and all meshes unchanged. Use one nearby real clean tile interior from the SAME registered supplier scan to estimate a local clean reflectance response. Remove only the broad stain/dirt component: transplant the donor's low frequency linear color and roughness, preserving original recipient high frequency, height, AO and normal. Both corrected channels and spatial mask are explicit tiny native resources. No synthetic material, noise, source photograph replacement, UV phase change, or arbitrary global recolor."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
r=Path(__file__).resolve().parents[1];P=r/'production';base=r.parent/'terracotta-r1';S=base/'production';E=r/'evidence'
d=json.loads((base/'evidence/official-photography.json').read_text())['files']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for v in d.values():assert sha(S/v['file'])==v['sha256']
raw=np.array(Image.open(S/d['Diffuse']['file']));arm=np.array(Image.open(S/d['arm']['file']));h=(np.asarray(Image.open(S/d['Displacement']['file']),float)-38363)*29.8770514824/65535.;normal=np.asarray(Image.open(S/d['nor_gl']['file']),float)
def linear(u):return np.where(u<=.04045,u/12.92,((u+.055)/1.055)**2.4)
def srgb(u):return np.where(u<=.0031308,12.92*u,1.055*np.maximum(u,0)**(1/2.4)-.055)
smooth=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1))
u=raw/255.;lin=linear(u);rough=arm[...,1]/255.;lf=gaussian_filter(lin,(14,14,0),mode='wrap');rf=gaussian_filter(rough,14,mode='wrap')
# Recipient real stain centered around pixel (1760,1034), within one physically traced ceramic tile. Donor is a comparably aged tile interior in same original row, two genuine adjoining periods left; no real grout boundary moved.
x,y,X,Y=1664,988,1824,1160;dx=-410;s=np.s_[y:Y,x:X];t=np.s_[y:Y,x+dx:X+dx]; yy,xx=np.mgrid[y:Y,x:X]
red_a=srgb(lf[s][...,0]);red_b=srgb(lf[t][...,0]);dark=(red_b-red_a)/np.maximum(.06,red_b)
fade=np.minimum.reduce([xx-x,X-1-xx,yy-y,Y-1-yy]).astype(float)
# Measured darkness controls the optical correction; the manually bounded tile interior and taper never touch physical grout.
mask=smooth((dark-.075)/.31)*smooth(fade/12.);alpha=np.rint(mask*255).astype('uint8');c=np.clip(lin[s]+lf[t]-lf[s],0,1);cn=np.rint(np.clip(srgb(c),0,1)*255).astype('uint8')
roughn=np.rint(np.clip(rough[s]+rf[t]-rf[s],0,1)*255).astype('uint8')
cp=P/'TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png';rp=P/'TEX_Bramridge_ActualScan_RoughnessRepairCrop.png';Image.fromarray(np.dstack([cn,alpha]),'RGBA').save(cp,compress_level=9);Image.fromarray(roughn,'L').save(rp,compress_level=9)
rgba=np.array(Image.open(cp));rel=np.array(Image.open(rp));a=rgba[...,3:4]/255.
outc=(1-a)*lin[s]+a*linear(rgba[...,0:3]/255.);outr=(1-a[...,0])*rough[s]+a[...,0]*rel/255.
assert all((alpha[0,:]==0)&(alpha[-1,:]==0)) and all((alpha[:,0]==0)&(alpha[:,-1]==0))
# Record actual photographic donor association and exact physically retained source; corrected RGB and R are derived optical variant and must not be called untouched photogrammetry.
pct=lambda v:np.percentile(v,[5,50,95]).tolist()
patch_core=(alpha>=220);assert patch_core.sum()>1000
pre_red=raw[s][...,0];post_red=np.rint(srgb(outc[...,0])*255);assert np.median(post_red[patch_core])-np.median(pre_red[patch_core])>12
meta={'asset':'K-CERAMIC_TILE-002 Bramridge R1.2, alternate cleaned optical patch, no new slot','scope':'Real same-scan donor low-frequency color and roughness, physical recipient unchanged. Source maps and all geometry remain exact. Derived local clean optical alternative, not direct unedited photograph in amended region. No generic random noise. Core dark stain has true roughness correlation, so preserve high-frequency recipient R plus measured donor RF; AO, normals and geometry retained.','orig_canonical_revision':'f8add0a0b05c96d55fa143bd2b17179ddfde173f','source_donor_crop_xyxy_top_left':[x+dx,y,X+dx,Y],'source_recipient_crop_xyxy_top_left':[x,y,X,Y],'source_full_image_px':2048,'source_period_m':2.26,'low_pass_sigma_px':14,'mask_taper_px':12,'mask_derived_red_darkness_thresholds':[.075,.385],'actual_patch_size_px':[X-x,Y-y],'nonzero_alpha_pixels':int((alpha>0).sum()),'percentage_source_area_affected':100*(alpha>0).sum()/2048**2,'core_alpha_ge220_pixels':int(patch_core.sum()),'core_red_before_after_code_p05_p50_p95':[pct(pre_red[patch_core]),pct(post_red[patch_core])],'core_source_and_variant_rough_p05_p50_p95':[pct(rough[s][patch_core]),pct(outr[patch_core])],'core_same_source_height_mm_p05_p50_p95':pct(h[s][patch_core]),'reduction_refs':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)}for p in [cp,rp]},'unchanged_original_stock':{v['file']:v['sha256']for v in d.values()},'unchanged_near_residual':{ 'TEX_Bramridge_TrueGeometryResidualNormalGL.png':sha(S/'TEX_Bramridge_TrueGeometryResidualNormalGL.png')},'deployment':'One intact period; neighboring selected periods use clean optical variation at identical geometry/UV. Editor chooses a placement. No automatic arbitrary UV shift or repeated world-space hash.'}
(E/'actual-stain-variant-donor-and-mask.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({k:meta[k]for k in ['nonzero_alpha_pixels','percentage_source_area_affected','core_alpha_ge220_pixels','core_red_before_after_code_p05_p50_p95','core_source_and_variant_rough_p05_p50_p95','reduction_refs']}))
