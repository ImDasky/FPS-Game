"""Same-ID R2 source art refinement comparison. Retained raw actual scene and exact original geometry,
same fixed native visual proxy, two actual original source camera angles. Artistic optical code only;
no actual destruction or material-process simulation, native GPU not claimed."""
from pathlib import Path
import json,sys,hashlib,math,numpy as np,bpy
from mathutils import Vector
r=Path(__file__).resolve().parents[1];r1=r.parent/'r1';r2=r.parent/'r2';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
refs=json.loads((r2/'source/receiver-custody-reference.json').read_text())['r1_exact_body_references']
study=json.loads((r/'source/study-exact-reference.json').read_text())
for item in study['r2_study_exact_files']:
 p=r2/item['r2_path'];assert p.stat().st_size==item['bytes']and sha(p)==item['sha256'],item['r2_path']
for name,rec in refs.items():
 p=r1/name;assert p.stat().st_size==rec['bytes']and sha(p)==rec['sha256'],name
# Reuse exact durable R1 optical reference authoring and projection. Its prefix only defines
# source data, source geometry from preserved stock references, rendering helpers and art math.
# No R1 source/evidence files are written.
orig_script=r1/'source/optical_actual_pavement.py';code=orig_script.read_text();prefix=code[:code.index("for name in ['street','side']:")]
old={'__file__':str(orig_script),'__name__':'retained_r1_source'}
exec(compile(prefix,str(orig_script),'exec'),old)
Iread=old['read'];wr=old['wr'];project=old['project'];r1transport=old['transport'];geom=old['geom'];smooth=old['smooth'];norm=old['norm'];tree=old['tree'];P=old['P'];C=old['C'];rad=old['rad'];m=old['m']
reg=json.loads((r/'source/registration.json').read_text());assert np.array_equal(P,np.asarray(reg['pivot_xyz_m']))and np.array_equal(C,np.asarray(reg['proxy_center_local_m']))and np.array_equal(rad,np.asarray(reg['proxy_size_m'])/2)
actual2=json.loads((r/'tests/native-proxy-primary.json').read_text());actual1=json.loads((r1/'tests/native-proxy-primary.json').read_text());assert actual2['actual_native_proxy_vertices']==actual1['actual_native_proxy_vertices']and actual2['actual_native_proxy_indices']==actual1['actual_native_proxy_indices']and actual2['actual_native_world_center']==actual1['actual_native_world_center']
def transport(o,V,end,t,numeric=False,disabled=False,pockets=True,accents=True):
 pos=np.zeros(len(V));cut=np.zeros(len(V));tint=np.zeros(len(V));t=float(np.clip(t,0,1))
 for f in reg['fields']:
  if not pockets and f['sign']<0:continue
  if not accents and f['role']=='connected-accent':continue
  a,v,w=geom(o,V,t,f)
  k=(v*v).sum(1);t0=-(v*a).sum(1)/k;c=1.-((a+v*t0[:,None])**2).sum(1);half=np.sqrt(np.maximum(0,c)/k);lo=np.maximum(-half,-t0);hi=np.minimum(half,end-t0)
  if numeric:
   width=np.maximum(0,hi-lo);u=(t0+lo)[:,None]+(np.arange(768)+.5)/768*width[:,None];q=a[None,None,:]+v[:,None,:]*u[:,:,None];den=np.maximum(0,1.-(q*q).sum(2))**2;mass=width*den.mean(1)*w
  else:
   F=lambda z:z*(c*c-2/3*c*k*z*z+.2*k*k*z**4)
   mass=np.where((c>0)&(hi>lo),np.maximum(0,F(hi)-F(lo))*w,0.)
  if f['sign']>0:pos+=mass;tint+=mass*np.clip(f['end'][1]/.50+(.24 if f['role']=='connected-accent' else 0.),0,1)
  else:cut+=mass
 amount=pos*(1-.68*(1-np.exp(-4.5*cut)));strength=0. if disabled else reg['visual_strength'];cap=reg['opacity_cap']
 A=cap*(1.-np.exp(-strength*amount/max(cap,.00001)))*(1.-smooth(*reg['fade_m'],np.linalg.norm(o-C)))
 fraction=np.clip(tint/np.maximum(pos,1e-12),0,1);J=np.asarray(reg['low_art_linear_rgb'])[None,:]+fraction[:,None]*(np.asarray(reg['pale_art_linear_rgb'])-np.asarray(reg['low_art_linear_rgb']))[None,:]
 return np.where(A>=1e-5,A,0.),J
def box_filter(arr,side=3):
 k=side//2;pad=np.pad(arr,k,mode='edge');s=np.zeros_like(arr)
 for y in range(side):
  for x in range(side):s+=pad[y:y+arr.shape[0],x:x+arr.shape[1]]
 return s/(side*side)
def min_filter(arr,side=3):
 k=side//2;pad=np.pad(arr,k,mode='edge');s=np.full_like(arr,np.inf)
 for y in range(side):
  for x in range(side):s=np.minimum(s,pad[y:y+arr.shape[0],x:x+arr.shape[1]])
 return s
for n in ['street','side']:
 I,o,V,d,y,x,box=project(n);samples=[];best=None;worst=0.
 for j in range(25):
  t=j/24.;A,J=transport(o,V,d,t)
  if j%3==0:
   ix=np.linspace(0,len(V)-1,241,dtype=int);N,_=transport(o,V[ix],d[ix],t,True)
   err=float(np.max(abs(N-A[ix])));worst=max(worst,err);assert err<1e-5
  q={'art_pose':t,'alpha_sum':float(A.sum()),'visible_pixels_alpha_gt_1_point':int((A>.01).sum()),'peak_alpha':float(A.max())};samples.append(q)
  if best is None or q['alpha_sum']>best['alpha_sum']:best=q
 def composite(A,J):
  im=I.copy();im[y,x]=I[y,x]*(1-A[:,None])+J*A[:,None];return im
 fixed=.625;A,J=transport(o,V,d,fixed);R,J1=r1transport(o,V,d,fixed);withoutP,_=transport(o,V,d,fixed,pockets=False);withoutF,_=transport(o,V,d,fixed,accents=False)
 old_e=json.loads((r1/'evidence'/(n+'-optical.json')).read_text())['selected_pose'];assert old_e['artist_pose']==fixed and abs(R.sum()-old_e['alpha_sum'])<1e-7 and abs(R.max()-old_e['peak_opacity'])<1e-7
 B,E=transport(o,V,d,fixed,disabled=True);Z,_=transport(o,V,d,0.);Q,_=transport(o,V,d,1.)
 assert np.array_equal(I,composite(B,E)) and not Z.any()and not Q.any()
 # Local original clear disabled proof is not duplicated in durable R2 archive; prior exact raw/display bodies are retained.
 off=composite(B,E);wr(r/'previews'/(n+'-disabled.png'),off)
 wr(r/'previews'/(n+'-active.png'),composite(A,J))
 x0,y0,x1,y1=box;shape=(y1-y0,x1-x0);ra=R.reshape(shape);aa=A.reshape(shape);rp=withoutP.reshape(shape);rf=withoutF.reshape(shape)
 studyalpha=np.load(r2/'evidence'/(n+'-actual-alpha-refinement.npz'));sa=studyalpha['r2'];sp=studyalpha['r2_without_pockets'];assert sa.shape==aa.shape and np.max(abs(studyalpha['r1']-ra))<1e-7
 common=(min_filter(ra,5)>.035)&(min_filter(aa,5)>.035)
 assert common.any()
 def local_structure(z):
  zf=box_filter(z,5);res=np.abs(z-zf)[common]
  return {'mean_absolute_local_alpha_residual':float(res.mean()),'normalized_by_mean_interior_alpha':float(res.mean()/max(1e-9,z[common].mean())),'common_interior_samples':int(common.sum())}
 metrics={'r1_peak_alpha':float(R.max()),'r2b_peak_alpha':float(A.max()),'r1_exact_hard_cap_pixels':int(np.isclose(R,.45,rtol=0,atol=1e-7).sum()),'r2b_at_soft_cap_pixels':int(np.isclose(A,reg['opacity_cap'],rtol=0,atol=1e-7).sum()),'r1_visible_source_pixels':int((R>.01).sum()),'r2b_visible_source_pixels':int((A>.01).sum()),'art_pocket_opacity_reduction_pixels_gt_2_points':int((withoutP-A>.02).sum()),'connected_accents_opacity_gain_pixels_gt_1_point':int((A-withoutF>.01).sum()),'r1_local_alpha_structure':local_structure(ra),'r2_local_alpha_structure':local_structure(aa)}
 def severe_cavity(a,p):
  mask=p>.06;ratio=a[mask]/p[mask];return {'actual_positive_source_pixels':int(mask.sum()),'severe_round_void_source_pixels_below_35pct_positive_only':int((ratio<.35).sum()),'minimum_coverage_ratio':float(ratio.min()),'p10_coverage_ratio':float(np.percentile(ratio,10))}
 metrics['r2_study_severe_pocket_diagnostic']=severe_cavity(sa,sp);metrics['r2b_actual_severe_pocket_diagnostic']=severe_cavity(aa,rp)
 metrics['r2_study_local_alpha_structure_on_same_r2b_mask']=local_structure(sa)
 metrics['r2b_actual_local_alpha_structure']=metrics.pop('r2_local_alpha_structure')
 metrics['r2b_bounded_pocket_opacity_max']=float((withoutP-A).max())
 np.savez_compressed(r/'evidence'/(n+'-actual-alpha-repair.npz'),r2b=aa.astype(np.float32),r2b_without_pockets=rp.astype(np.float32),r2b_without_accents=rf.astype(np.float32))
 (r/'evidence'/(n+'-optical.json')).write_text(json.dumps({'scope':'Actual original retained raw stock source frames, exact native visual proxy and actual original opaque mesh. Native GPU not verified; purely decorative hand-authored artistic source math. R1 actual original camera selected pose exactly reproduced. No original scene changes.','r1_actual_source_active_sha256':refs['previews/'+n+'-active.png']['sha256'],'r1_retained_clear_sha256':refs['previews/'+n+'-clear.png']['sha256'],'r2b_disabled_local_sha256':sha(r/'previews'/(n+'-disabled.png')),'r2b_native_proxy_actual_sha256':sha(r/'tests/native-proxy-primary.json'),'same_fixed_pose':fixed,'r2b_best_pose':best,'r2b_all_poses':samples,'roi_bottom_origin':box,'camera':m['cameras'][n],'r1_r2_study_r2b_comparison_metrics':metrics,'max_independent_midpoint_alpha_error':worst,'r2b_start_end_disabled_actual_reference_equal':True,'actual_alpha_numeric_witness_sha256':sha(r/'evidence'/(n+'-actual-alpha-repair.npz')),'r2_study_active_image_sha256':sha(r2/'previews'/(n+'-active.png')),'r2_study_alpha_sha256':sha(r2/'evidence'/(n+'-actual-alpha-refinement.npz'))},indent=2)+'\n')
 print(n,metrics,'numeric error',worst,flush=True)
 frames=r/'previews'/(n+'-frames');frames.mkdir(exist_ok=True)
 for k in range(45):
  a,b=transport(o,V,d,k/44.);wr(frames/(f'{k:03}.png'),composite(a,b))
neg=[]
for mode in ['below-original-pavement','behind-original-facade']:
 if mode=='below-original-pavement':
  eye=np.array([.65,-.42,.98]);T=np.array([[x,.29,z]for x in np.linspace(.29,1.,41)for z in np.linspace(.70,1.22,37)])
 else:
  eye=np.array([.40,.32,-.56]);T=np.array([[x,y,1.]for x in np.linspace(.20,1.10,43)for y in np.linspace(.12,.57,31)])
 V=norm(T-eye);D=np.array([(lambda h:h if h is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3])for v in V]);A,_=transport(eye-P,V,D,.45);U,_=transport(eye-P,V,np.repeat(140.,len(V)),.45)
 vv=np.where(abs(V)>1e-12,V,1e-12);a=(P+C-rad-eye)/vv;b=(P+C+rad-eye)/vv;entry=np.max(np.minimum(a,b),axis=1);exit=np.min(np.maximum(a,b),axis=1);eligible=(U>.01)&(entry<=exit)&(D<entry);reject=eligible&(A<1e-5)
 assert int(eligible.sum())==int(reject.sum())and eligible.sum()>0,(mode,int(eligible.sum()),int(reject.sum()))
 neg.append({'mode':mode,'candidate_rays':len(V),'positive_without_cutoff':int((U>.01).sum()),'eligible_original_opaque_before_native_proxy':int(eligible.sum()),'actual_rejected':int(reject.sum())})
(r/'evidence/actual-original-opaque-negative.json').write_text(json.dumps({'scope':'Actual original retained opaque source depth, true original opposite-side geometry. Artistic source-only check, not GPU raster.','cases':neg,'all_eligible_rejected':sum(x['actual_rejected']for x in neg)},indent=2)+'\n');print('actual R2b opaque source controls',neg,flush=True)
