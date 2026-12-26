"""Compare the SAME linear source buffer under native-readback parameter pairs.
Threshold/rounding and precision are explicit. Not a Godot framebuffer emulator.
Outputs 2 native-size source comparisons, an actual 3-panel review card and a
machine-readable bracket. Source/denoising is not changed between comparisons.
"""
import argparse,json,hashlib
from pathlib import Path
import PIL.Image as I,PIL.ImageDraw as D,PIL.ImageFont as F
import numpy as np
r=Path(__file__).resolve().parents[1];pr=r/'previews';ev=r/'evidence';ap=argparse.ArgumentParser();ap.add_argument('--plate',type=Path,required=True);ap.add_argument('--out',type=Path);a=ap.parse_args();dst=a.out or pr;dst.mkdir(parents=True,exist_ok=True)
source=json.loads((a.plate/'source-plate-pins.json').read_text());record=json.loads((ev/'primary-native.json').read_text())
# Algebraically independent rewrite of the published Godot 4.8 normalized
# Filmic shoulder, using its rational curve coefficients. The original shader
# is incorporated by reference, not redistributed. It expects scene-linear input.
def film(x):return (x*(.850666666666667*x+.04))/(x*(.88*x+.6)+.06)
def gamma(linear):return np.maximum(1.055*np.power(np.maximum(linear,0),.416666667)-.055,0.)
def calc(x,pair):
 e,w=pair
 assert e>0 and w>=1
 unclipped=gamma(film(np.maximum(x*e,0))/film(w))
 return unclipped,np.clip(np.floor(unclipped*255+.5),0,255).astype('uint8')
def state_stats(fromrgb,torgb,un0,un1,raw):
 diff=torgb.astype(float)-fromrgb;lin=raw@np.array([.2126,.7152,.0722])
 m={}
 for lab,mask in [('dark_0.015_to_0.13',(lin>.015)&(lin<.13)),('medium_0.13_to_0.50',(lin>=.13)&(lin<.50)),('daylight_0.65_to_1',(lin>=.65)&(lin<1.0)),('above_1',(lin>=1.0))]:
  m[lab]={'pixels':int(mask.sum()),'mean_delta_codes':np.round(diff[mask].mean(axis=0),3).tolist() if mask.any() else None}
 return {'newly_over_white_channels':int(np.sum((un0<1-1e-7)&(un1>=1-1e-7))),'newly_rounded_255_channels':int(np.sum((fromrgb<255)&(torgb==255))),'old_rounded_255_channels':int((fromrgb==255).sum()),'new_rounded_255_channels_total':int((torgb==255).sum()),'max_abs_rgb8_delta':int(np.abs(diff).max()),'mean_abs_rgb8_delta':round(float(np.abs(diff).mean()),3),'luminance_masks':m}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=record['previous_exposure_white'];candidate=record['candidate_exposure_white'];wrong=[candidate[0],base[1]]
samples=np.linspace(0,1.2,8193);chart=[.001,.005,.01,.02,.04,.08,.18,.36,.7,.95,1.,1.05]
old,n0=calc(samples,base);new,n1=calc(samples,candidate);bad,nb=calc(samples,wrong)
assert np.all(np.diff(old)>=0) and np.all(np.diff(new)>=0) and np.all((old<1-1e-7)==(new<1-1e-7)) and np.sum((old<1-1e-7)&(bad>=1-1e-7))>1300
doc={'id':'O-EXPOSURE-002','scope':'Scene-linear Cycles CPU images of original R6 loggia and R3 mug; same buffer with actual native parameter values, CPU reference for Filmic SDR display transform per Godot 4.8 GLES3. Not a Godot framebuffer, native screenshot, final video grade, hardware proof, independently scored gate or game integration. Extra quantized 255 near threshold is reported separately from mathematical clipping.','actual_native_profile_frozen_SHA':sha(r/'production/EXP_URB_DimWorkshop_DaylightAnchor_002.tres'),'source_plate_inputs_sha256':sha(a.plate/'source-plate-pins.json'),'native_sample_count':record['checks'],'linear_ramp_sample_count':len(samples),'estimated_white_crossing_scene_inputs':{'original':base[1]/base[0],'candidate':candidate[1]/candidate[0],'wrong_bright_only':wrong[1]/wrong[0]},'ramp_newly_overwhite_channels':{'paired':int(np.sum((old<1-1e-7)&(new>=1-1e-7))),'wrong_bright_only':int(np.sum((old<1-1e-7)&(bad>=1-1e-7)))},'matched_neutral_chip_sRGB8':{str(v):[int(calc(np.array(v),x)[1])for x in [base,candidate,wrong]]for v in chart},'renderer_frames':{}}
pil={}
for label in ('threshold','parapet'):
 p=a.plate/(label+'-linear.npy');raw=np.load(p).astype(np.float64);assert raw.shape[-1]==3;un0,z0=calc(raw,base);un1,z1=calc(raw,candidate);un2,z2=calc(raw,wrong)
 doc['renderer_frames'][label]={'original_EXR_SHA256':sha(a.plate/(label+'-linear.exr')),'linear_buffer_digest':sha(p),'size':list(raw.shape[1::-1]),'paired':state_stats(z0,z1,un0,un1,raw),'wrong':state_stats(z0,z2,un0,un2,raw)}
 for name,v in [('source',z0),('paired',z1),('gain_only_control',z2)]:
  im=I.fromarray(v);pil[label,name]=im;out=dst/(label+'-'+name+'.webp');im.save(out,'WEBP',quality=91,method=6);doc['renderer_frames'][label][name+'_encoded']={'bytes':out.stat().st_size,'sha256':sha(out)}
fontroot=Path('/usr/share/fonts/truetype/dejavu');font=lambda sz,weight: F.truetype(str(fontroot/('DejaVuSans-Bold.ttf' if weight else 'DejaVuSans.ttf')),sz)
w=430;h=258;gap=5;margin=16
card=I.new('RGB',(margin*2+w*2+gap,671),(22,26,29));d=D.Draw(card);d.text((margin,10),'DAYLIGHT ANCHOR',font=font(22,1),fill=(241,239,231))
d.text((margin,40),'O-EXPOSURE-002   /   same source light and camera, all comparisons',font=font(14,0),fill=(183,192,195))
for i,(title,k) in enumerate([('01  Original Filmic  ·  1.0 / 1.0','source'),('02  Dim-room pair  ·  1.5 / 1.5','paired')]):
 x=margin+i*(w+gap);d.text((x,70),title,font=font(16,1),fill=(232,226,211))
 for j,l in enumerate(['threshold','parapet']):
  im=pil[l,k].resize((w,h),I.Resampling.LANCZOS);card.paste(im,(x,98+j*(h+gap)))
d.text((margin,630),'TOP  Room threshold     /     BOTTOM  Ceramic and cast crown',font=font(13,1),fill=(226,224,211))
d.text((margin,650),'Blender CPU linear source + analytical Godot Filmic response. Not an in-game screenshot.',font=font(12,0),fill=(166,180,183))
out=dst/'Daylight-Anchor-Matched-Actual.jpg';card.save(out,quality=87,optimize=True,subsampling=0);doc['contact']={'path':out.name,'sha256':sha(out),'bytes':out.stat().st_size}
(dst/'paired-source-study.json').write_text(json.dumps(doc,indent=2)+'\n');print(json.dumps({k:{'paired':v['paired']['luminance_masks'],'wrong_added_clips':v['wrong']['newly_over_white_channels'],'paired_added_clips':v['paired']['newly_over_white_channels']} for k,v in doc['renderer_frames'].items()},indent=1))
