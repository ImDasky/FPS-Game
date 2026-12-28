"""Apply measured authored bulk absorption only where R5 predicts a long within-glass path. Keep thin faces and all other materials unchanged, do not add tint/grunge, new geometry, shadow cards or texture sampling. Evaluate registered direct transmission vs the *calibrated* source volume on independent camera rays — no claim of accurate final lighting or game graphics."""
from pathlib import Path
import os,json,hashlib
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
p=Path(__file__).resolve().parents[1];r5=Path(os.environ.get('COMBER_R5',p.parent/'r5')).resolve();bench=json.loads((p/'proof/measured-authored-volume.json').read_text());M=p/'production/materials';M.mkdir(exist_ok=True,parents=True)
s=(r5/'production/materials/Comber_EscapePath.gdshader').read_text().replace('uniform vec3 absorption_per_m;', 'uniform vec3 absorption_per_m;\nuniform vec3 measured_bulk_absorption_per_m;')
assert s.count('vec3 attenuation=exp(-absorption_per_m*absorption_travel);')==1
s=s.replace('vec3 attenuation=exp(-absorption_per_m*absorption_travel);','''// Preserve the R5 thin face exactly. At 10 mm and up use the measured extinction of the authored volume reference, not a uniform saturation shift.
 float bulk_fraction=smoothstep(0.004,0.010,absorption_travel);
 vec3 spectral_absorption=mix(absorption_per_m,measured_bulk_absorption_per_m,bulk_fraction);
 vec3 attenuation=exp(-spectral_absorption*absorption_travel);''');(M/'Comber_MeasuredBulk.gdshader').write_text(s)
review={}
for name,key in [('AmberHeel','Amber'),('OliveShoulder','Olive')]:
 coeff=np.round(bench['results'][key]['fitted_absorption_per_m'],4);orig=np.asarray(bench['results'][key]['r4_counterpart_absorption_per_m']);mat=(r5/f'production/materials/{name}_EscapePath.tres').read_text().replace('Comber_EscapePath.gdshader','Comber_MeasuredBulk.gdshader').replace('path="../maps/', 'path="../../../r5/production/maps/').replace('_near_mesh_path_absorption','_near_measured_bulk_absorption')
 (M/(name+'_Bulk.tres')).write_text(mat+'shader_parameter/measured_bulk_absorption_per_m = Vector3('+', '.join(str(c)for c in coeff)+')\n')
 proj=np.load(r5/f'proof/work/{name}-paths.npz')['rows'].astype('float64');proj=proj[proj[:,0]!=0];uv=proj[:,2:4];nv=proj[:,4];old=proj[:,5]*.001;actual=proj[:,6]*.001;lut=np.asarray(Image.open(r5/f'production/maps/{name}_OpticalPath.png').convert('RGB'),dtype=float)/255
 tex=np.stack([map_coordinates(lut[:,:,i],[(1-uv[:,1])*24-.5,uv[:,0]*24-.5],order=1,mode='nearest',prefilter=False)for i in range(3)],axis=1)
 r=np.where(nv<=.51,tex[:,0]+(tex[:,1]-tex[:,0])*np.clip((nv-.14)/.37,0,1),tex[:,1]+(tex[:,2]-tex[:,1])*np.clip((nv-.51)/.38,0,1));path=old*np.exp2(-1.25+3.25*r);mix=np.clip((path-.004)/.006,0,1);mix=mix*mix*(3-2*mix);clipped=np.exp(-path[:,None]*(orig+mix[:,None]*(coeff-orig)));prior=np.exp(-path[:,None]*orig);ref=np.exp(-actual[:,None]*coeff)
 def measure(ids):
  if not np.any(ids):return {'rays':0}
  a=abs(prior-ref)[ids];b=abs(clipped-ref)[ids];return {'rays':int(ids.sum()),'r5_mean_abs_rgb':np.mean(a,0).round(6).tolist(),'r6_mean_abs_rgb':np.mean(b,0).round(6).tolist(),'r5_average_abs':round(float(np.mean(a)),7),'r6_average_abs':round(float(np.mean(b)),7),'decrease_percent':round(float(100*(1-np.mean(b)/np.mean(a))),3)}
 groups={n:measure(m)for n,m in [('all_withheld',np.ones(len(path),dtype=bool)),('thin_face_frozen',mix==0),('mixed',((mix>0)&(mix<1))),('long_path',mix==1)]+[(f'camera_{k}',proj[:,1]==k)for k in range(20,29)]}
 thin_exact=np.array_equal(clipped[mix==0],prior[mix==0]);maxerr=float(np.max(np.abs(np.exp(-path[:,None]*coeff)[mix==1]-clipped[mix==1])))
 status={'measured_coefficients_per_m':coeff.tolist(),'old_coefficients_per_m':orig.tolist(),'source_pdf':'Original source volume material isolated in neutral metric Cycles CPU measurement, held-out 3/12/24 mm, not physical spectrophotometry.','scope':'Only escaped held-out rays; same R5 lookup not refitted. True target is measured authored homogeneous medium on real physical path. Thin faces deliberately kept on R5 to protect the earlier read; statistics reflect this mismatch rather than hide it.','predefined_blend_m':[.004,.010],'accepted_escaped_rays':len(proj),'percent_within_14_surface_trace_scope':None,'zero_difference_all_thin_predicted_samples':bool(thin_exact),'maximum_abs_error_long_path_versus_measured_coefficients':maxerr,'groups':groups}
 assert thin_exact and maxerr<1e-6 and groups['all_withheld']['decrease_percent']>10 and groups['long_path']['decrease_percent']>20
 review[name]=status
(p/'proof/transfer-on-heldout-actual-OBJ.json').write_text(json.dumps(review,indent=2)+'\n');print([(n,v['groups']['all_withheld'],v['groups']['long_path'],v['groups']['thin_face_frozen']['rays'])for n,v in review.items()])
base=(r5/'production/F-GLASS_PILE-002.tscn').read_text().replace('../../r4/production/','../../r5/production/').replace('AmberHeel_EscapePath.tres','AmberHeel_Bulk.tres').replace('OliveShoulder_EscapePath.tres','OliveShoulder_Bulk.tres').replace('Fitted escape-path attenuation on two close fragments only; screen displacement, far fallback, collision, other materials and all geometry inherit R4. Native GPU pixels pending.','Only the dense paths on two held fragments use the authored volume coefficient recovered under a metered neutral source. Thin faces, angled path maps, screen shift and all other features inherit R5. No native GPU proof.')
(p/'production/F-GLASS_PILE-002.tscn').write_text(base)
