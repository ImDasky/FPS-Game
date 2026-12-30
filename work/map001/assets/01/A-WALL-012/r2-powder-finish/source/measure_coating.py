"""Actual same-camera source-render display analysis, no artistic score. Fixed StreetEye 12 panel ROIs inset from physical seams. For each interior, subtract fitted affine luminance trend after sigma2.4px Gaussian lowpass; residual RMS characterizes coarse cloud mottling, not exact lux or isolated BRDF. No changes to original images. Clay control verifies same shape without materials."""
from pathlib import Path
import sys,json,hashlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
r1,r2,out=map(Path,sys.argv[1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); luma=lambda a:a[...,:3]@np.array([.2126,.7152,.0722]);stat=lambda a:[round(float(v),4) for v in np.percentile(a,[1,5,50,95,99])]
receipt={'scope':__doc__.strip(),'matches':{},'panels':[],'original_R1_previews_reused_not_duplicated':{}}
for key in ['StreetEye-beauty','JointEye-beauty','JointEye-clay']:
 a=r1/(key+'.png');b=r2/(key+'.png');i=json.loads(a.with_suffix('.json').read_text());j=json.loads(b.with_suffix('.json').read_text());assert i['camera']==j['camera'] and i['samples_max']==j['samples_max'] and i['actual_drawn_surface_placements']==j['actual_drawn_surface_placements'] and i['world_space_visible_triangles_at_street_lod']==j['world_space_visible_triangles_at_street_lod'];assert i['rendered_png_sha256']==sha(a) and j['rendered_png_sha256']==sha(b)
 A=np.asarray(Image.open(a).convert('RGB'),dtype=float);B=np.asarray(Image.open(b).convert('RGB'),dtype=float);assert A.shape==B.shape==(455,720,3); diff=np.abs(B-A);receipt['matches'][key]={'original_render_sha256':sha(a),'new_render_sha256':sha(b),'same_camera_sample_count_placement_triangle_count':True,'mean_abs_channel_difference_0_255':round(float(diff.mean()),5),'max_abs_channel_diff':float(diff.max()),'same_image_bytes':a.read_bytes()==b.read_bytes()};receipt['original_R1_previews_reused_not_duplicated'][key]=i['rendered_png_sha256']
 if key!='StreetEye-beauty':continue
 L=luma(A);M=luma(B)
 # 12 full panel sections: left x177,268,359,449,539; vertical y97,177,257,339. Insets exclude seam and edges.
 xx=[177,269,360,450,539]; yy=[97,178,258,339];res=[]
 for row in range(3):
  for col in range(4):
   y0,y1=yy[row]+9,yy[row+1]-9;x0,x1=xx[col]+9,xx[col+1]-9
   vals=[]
   for l in (L,M):
    crop=l[y0:y1,x0:x1];sm=gaussian_filter(crop,2.4,mode='reflect');cy,cx=np.mgrid[:crop.shape[0],:crop.shape[1]];X=np.column_stack((cx.ravel(),cy.ravel(),np.ones(cx.size)));fit=X@np.linalg.lstsq(X,sm.ravel(),rcond=None)[0];err=sm.ravel()-fit;vals.append({'percentiles_1_5_50_95_99':stat(crop),'lowpass_detrended_rms':round(float(np.sqrt(np.mean(err**2))),4),'fraction_below_18':round(float(np.mean(crop<18)),6),'fraction_above_245':round(float(np.mean(crop>245)),6)})
   receipt['panels'].append({'row':row+1,'column':col+1,'pixel_region':[x0,y0,x1,y1],'zinc_R1':vals[0],'powder_R2':vals[1]});res.append([vals[0]['lowpass_detrended_rms'],vals[1]['lowpass_detrended_rms']])
 t=np.array(res);receipt['aggregate']={'median_panel_lowpass_cloud_residual_rms_zinc_R1_powder_R2':np.median(t,axis=0).tolist(),'median_panel_interior_display_luma_zinc_R1_powder_R2':[float(np.median([p[k]['percentiles_1_5_50_95_99'][2] for p in receipt['panels']])) for k in ['zinc_R1','powder_R2']],'reduced_cloud_residual_all_12':bool(np.all(t[:,1]<t[:,0])),'note':'Dielectric opaque green-grey intact factory powder changes both average color and reflected sky response, NOT a same-material photometric correction. Near-uniform panels may remain art held; no score or photogrammetry claim.'}
out.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['aggregate'],indent=2));print('Clay',receipt['matches']['JointEye-clay'])
