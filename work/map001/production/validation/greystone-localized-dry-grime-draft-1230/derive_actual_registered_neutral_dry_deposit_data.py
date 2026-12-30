# Original exact photo low-frequency luminance and roughness differential; neutral adaptation.
from pathlib import Path
import json,hashlib,numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
p=Path(__file__).resolve().parent
r=p.parents[4];assets=r/'work/map001/assets/03'
src=assets/'K-CERAMIC_TILE-002/r1/production'
old=assets/'K-CERAMIC_TILE-002/r12/production/TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png'
raw=np.array(Image.open(src/'dirty_tiles_diff_2k.jpg')).astype(float)/255.
rough=np.array(Image.open(src/'dirty_tiles_arm_2k.jpg'))[:,:,1].astype(float)/255.
lin=lambda u:np.where(u<=.04045,u/12.92,((u+.055)/1.055)**2.4)
lf=gaussian_filter(lin(raw),(14,14,0),mode='wrap')
rf=gaussian_filter(rough,14,mode='wrap')
s=np.s_[988:1160,1664:1824];t=np.s_[988:1160,1254:1414]
orig=np.array(Image.open(old))
alpha_code=orig[:,:,3];alpha=alpha_code.astype(float)/255.
m=alpha>0;core=alpha_code>=220
# Source neighboring tile hues confound per-channel color ratios. Use exact linear Rec709
# luminance deficit as physically neutral optical absorption, not color extraction or chemistry.
w=np.array([.2126,.7152,.0722])
ratio=(lf[s]@w)/(lf[t]@w)
raw_rgb_ratio=lf[s]/np.maximum(lf[t],1e-6)
diff=rf[s]-rf[t]
assert np.all(ratio[m]<=1) and np.all(ratio[m]>=0) and diff[m].min()>=-.08 and diff[m].max()<=.08
# Preweight contributions by actual alpha BEFORE data quantization; mip filtering therefore
# aggregates physical coverage effects instead of double applying spatial opacity.
trans=1-alpha*(1-ratio)
delta=alpha*diff
R=np.rint(np.clip(trans,0,1)*255).astype(np.uint8)
G=np.rint(128+delta/.08*127).astype(np.uint8)
B=np.zeros_like(R)
result=np.dstack([R,G,B,alpha_code])
dst=assets/'L-DIRT_STAIN-002/draft01/native/TEX_URB_RegisteredNeutralDryDepositData_002.png'
Image.fromarray(result,'RGBA').save(dst,optimize=True)
read=np.array(Image.open(dst));dR=read[:,:,0]/255;dG=(read[:,:,1].astype(float)-128)/127*.08
gates={'exact_prior_actual_source_alpha':np.array_equal(read[:,:,3],alpha_code) and int(m.sum())==14247 and int(core.sum())==4626,'source_neutral_luminance_darker_every_nonzero_shape_pixel':np.all(ratio[m]<=1) and np.all(ratio[m]>=0),'explicit_no_rgb_tint_transfer':int(np.any(raw_rgb_ratio[m]>1,axis=1).sum())==12110,'roughness_original_signed_difference_within_encoding_range':diff[m].min()>=-.08 and diff[m].max()<=.08,'exact_neutral_inactive_data_codes':np.all(read[:,:,0][~m]==255) and np.all(read[:,:,1][~m]==128) and np.all(read[:,:,2]==0),'linear_transmittance_quantization_error_within_half_code':float(np.max(abs(dR-trans)))<=.5/255+1e-12,'signed_roughness_delta_quantization_error_within_half_code':float(np.max(abs(dG-delta)))<=.5*.08/127+1e-12}
metrics={'scope':'Real original licensed tile scan registered lowfrequency source difference, neutral attenuation adaptation to dry broad floor grime-like deposit. Unknown chemical/material identity, not photo-extracted oil/wetness. Explicit RGBA DATA (R preweighted linear transmission, G signed preweighted roughness, B reserved zero, A actual prior photo-derived mask). Do not reapply alpha. No generic noise/stock replacement.','actual_source_sha256':hashlib.sha256((src/'dirty_tiles_diff_2k.jpg').read_bytes()).hexdigest(),'actual_prior_alpha_texture_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'source_scan_size_m':2.26,'source_recipient_crop_xyxy':[1664,988,1824,1160],'matching_clean_crop_xyxy':[1254,988,1414,1160],'size_px':[160,172],'metric_extent_m':[160*2.26/2048,172*2.26/2048],'actual_mask_nonzero':int(m.sum()),'actual_mask_core_ge220':int(core.sum()),'active_raw_rgb_brightening_count_rejected':int(np.any(raw_rgb_ratio[m]>1,axis=1).sum()),'active_neutral_luminance_ratio_range':[float(ratio[m].min()),float(ratio[m].max())],'core_neutral_luminance_ratio_median':float(np.median(ratio[core])),'active_source_dry_roughness_delta_range':[float(diff[m].min()),float(diff[m].max())],'core_roughness_delta_median':float(np.median(diff[core])),'actual_preweighted_trans_quantization_error':float(np.max(abs(dR-trans))),'actual_preweighted_delta_quantization_error':float(np.max(abs(dG-delta))),'actual_data_texture_bytes':dst.stat().st_size,'actual_data_texture_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'gates':{k:bool(v) for k,v in gates.items()}}
(p/'actual-source-neutral-deposit-data-receipt.json').write_text(json.dumps(metrics,indent=2)+'\n')
print('ACTUAL PHOTO NEUTRAL GRIME DATA',sum(gates.values()),'/',len(gates),metrics['actual_data_texture_bytes'])
raise SystemExit(0 if all(gates.values()) else 1)
