"""Quantify the observable improvement in genuine fixed-camera renders and the measured source donor mask. Pixel differences refer to final JPEG presentation, not native GPU or independent certification."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
r=Path(__file__).resolve().parents[1];b=r.parent/'terracotta-r1';p=r/'previews/actual';j=json.loads((b/'evidence/true-physical-material.json').read_text());a=np.asarray(Image.open(r/'production/TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png'));yy,xx=np.where(a[...,3]>0);alpha=a[yy,xx,3];x=(xx+1664+.5)*2260/2048.;z=(yy+988+.5)*2260/2048.;stations=(np.arange(0,2048,8)+.5)*2260/2048.;m={}
for axis,pt,along in [('x',x,z),('z',z,x)]:
 ar=np.min(np.stack([abs(pt-(row['center_mm']+np.interp(along,stations,row['deviation_mm'],period=2260)))for row in j['actual_source_trace_mm'][axis]]),0)
 m[axis]={'min_distance_mm_nonzero':float(ar.min()),'min_distance_mm_alpha_ge128':float(ar[alpha>=128].min()),'min_distance_mm_alpha_ge220':float(ar[alpha>=220].min()),'nonzero_in_12mm_center_band_count':int((ar<12).sum()),'max_alpha_in_12mm_center_band':int(alpha[ar<12].max())if np.any(ar<12)else 0}
# Actual baseline/candidate overhead cameras share the same 43mm lens and 6.4m elevation. Square frame with default 36mm sensor, no shifts; metric projection repeat centers.
A=np.asarray(Image.open(b/'previews/registered-source/06-actual-2x2-neutral-tiling.jpg'),float);B=np.asarray(Image.open(p/'02-actual-2x2-neutral-tiling-clean-variant.jpg'),float);y,x=np.mgrid[0:630,0:630];rows=[]
for iz in range(2):
 for ix in range(2):
  x0=315+630*43/(36*6.4)*(2.26*ix+1760.5/2048*2.26-2.26);y0=315+630*43/(36*6.4)*(2.26*iz+1034.5/2048*2.26-2.26)
  mask=(x-x0)**2+(y-y0)**2<8**2;rows.append({'period':[ix,iz],'observed_sample_center_px':[x0,y0],'selected_alternate_period':ix+iz>0,'pixel_count':int(mask.sum()),'source_original_render_mean_red':float(A[mask,0].mean()),'variant_render_mean_red':float(B[mask,0].mean()),'matched_core_rgb_difference_max':float(abs(A[mask]-B[mask]).mean(1).max())})
assert rows[0]['matched_core_rgb_difference_max']==0 and all(q['variant_render_mean_red']-q['source_original_render_mean_red']>8 for q in rows[1:])
diff=abs(A-B).mean(2)
out={'scope':'Actual source geometry, actual original/variant optical PBR CPU captures (final JPEG). Camera exact captured baseline. No whole-asset or GPU performance claim. Strong mask remains inside tile, original geometry and source channels unchanged. 101 extremely faint alpha texels are within measured 12mm shoulder band in X, at most 7/255; no strong patch on joint.','mask_joint_clearance':m,'actual_locked_overhead_rcore_pixels':rows,'image_difference_mean_rgb_code_units':float(diff.mean()),'image_difference_fraction_ge4':float((diff>=4).mean()),'image_difference_max_rgb_average':float(diff.max()),'local_visual_review':'Near zoom reveals a real shoe-tread print inside the stained tile. Low-frequency optical correction suppresses broad dark mass but leaves authentic tread detail and some halo. Do not claim recurrence eliminated or a different physical material.'}
(r/'evidence/actual-matched-recurrence-metrics.json').write_text(json.dumps(out,indent=2)+'\n');print(out['actual_locked_overhead_rcore_pixels'])
