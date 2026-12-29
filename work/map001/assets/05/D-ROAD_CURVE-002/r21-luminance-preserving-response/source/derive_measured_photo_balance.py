"""Source-based mean-luminance-preserving color balance. Actual original texture pixels only, no generated texture, no image bytes modified and provable no out-of-range corrected albedo channels."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from PIL import Image
a=argparse.ArgumentParser();a.add_argument('--initial-profile',type=Path,required=True);a.add_argument('--shared-photos',type=Path,required=True);a.add_argument('--r1',type=Path,required=True);a.add_argument('--out',type=Path,required=True);k=a.parse_args()
p=json.loads(k.initial_profile.read_text());deps=json.loads((k.r1/'source/shared-dependency-register.json').read_text())['shared_photographic_texture_bodies']
to_lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
to_srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
luma=np.array([.2126,.7152,.0722]);records={}
for role,fn,alpha in [('Limestone','TEX_URB_Curb_Limestone_001_Base.png',.78),('CastSlab','TEX_URB_Concrete_Cast_001_BaseColor.png',.70),('CurbJoint','TEX_URB_Concrete_Cast_001_BaseColor.png',.60),('WalkJoint','TEX_URB_Concrete_Cast_001_BaseColor.png',.60)]:
 f=k.shared_photos/fn;raw=f.read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==deps[fn]['sha256']
 pix=to_lin(np.array(Image.open(f).convert('RGB'),dtype=np.float64)/255.);old=to_lin(np.array(p['states']['R1'][role]['albedo_color'],dtype=float));mean_raw=pix.mean(axis=(0,1));mean=mean_raw*old;Y=mean@luma
 target=(1-alpha)*mean+alpha*Y;factor=target/mean_raw;col=to_srgb(factor);corrected=pix*factor
 before=float(mean@luma);after=float(corrected.mean(axis=(0,1))@luma);n=int(np.count_nonzero(corrected>1.));assert n==0 and abs(after-before)<1e-9
 p['states']['R2'][role]['albedo_color']=col.tolist()
 records[role]={'original_photo':fn,'exact_original_photo_sha256':h,'all_source_pixels':int(pix.shape[0]*pix.shape[1]),'chromatic_mean_neutralization_fraction':alpha,'original_native_linear_mean_RGB':mean.tolist(),'target_linear_mean_RGB':target.tolist(),'original_photo_mean_linear_luminance':before,'corrected_actual_photo_mean_linear_luminance':after,'max_corrected_linear_color_channel':float(corrected.max()),'actual_out_of_range_corrected_channels':n,'native_srgb_tint_multiplier':col.tolist(),'native_linear_tint_multiplier':factor.tolist(),'note':'Source color scalar may exceed sRGB 1.0 as a white-balance multiplier, actual corrected photographic albedo all channels remain <= 1.0. No pixel replacement or exposure clipping.'}
p['revision']='R2.1 measured luminance-preserving local material response, exact R1 geometry'
p['note']='Using measured existing photographic mean linear luminosity balance rather than rejected darkening R2. Each original photo mean linear luminosity conserved numerically; original images untouched; no corrected albedo channel clipping. Same higher original normal-scale and controlled dielectric response only. Optional receiver profile remains fixture-local.'
(k.out/'source/material-profile.json').write_text(json.dumps(p,indent=2)+'\n');(k.out/'evidence/actual-source-photo-luminance-balance.json').write_text(json.dumps({'all_original_pixels_measured':records,'no_original_photo_bytes_changed':True,'initial_dark_tint_REJECTED_for_lower_value_and_weak_curb_contrast':True},indent=2)+'\n')
print({n:({'tint':v['native_srgb_tint_multiplier'],'Y_before':v['original_photo_mean_linear_luminance'],'Y_after':v['corrected_actual_photo_mean_linear_luminance'],'max':v['max_corrected_linear_color_channel'],'clipped':v['actual_out_of_range_corrected_channels']})for n,v in records.items()})
