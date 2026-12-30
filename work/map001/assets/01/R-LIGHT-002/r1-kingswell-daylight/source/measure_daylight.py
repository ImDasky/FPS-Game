"""Display-referred comparison of actual fixed-camera rendered JPEGs and actual native-source ray mask.
Same geometry pixel coordinates across both rigs. Near-contact pair uses nearest visible-direct point on same native node, incidence within .08 and 32 px. Short physically blocked shadow points only; not a normal-map/AO surrogate. The displayed luma proxy is digital R'G'B'709, not lux or scene-referred linear radiance.
"""
from pathlib import Path
import sys,json,hashlib
from scipy.spatial import cKDTree
import numpy as np
from PIL import Image
p=Path(sys.argv[1]); out=Path(sys.argv[2]); report={'method':__doc__.strip(),'fixture':'Kingswell R2 actual 19 placements/12 surfaces/6 original material roles; study not production geometry approval','measurements':{}}
for cam in ('WholeEye','BondEye'):
 src=json.loads((p/(cam+'-physical-samples.json')).read_text()); rows=src['records']; xy=np.asarray([q[:2] for q in rows]); names=np.asarray([q[2] for q in rows]); cos=np.asarray([q[3] for q in rows]); dist=np.asarray([q[4] if q[4] is not None else np.inf for q in rows]); lit=(cos>=.32)&np.isinf(dist); contacts=(cos>=.32)&(dist>=.001)&(dist<=.05); directfar=(cos>=.32)&(dist>.05)&np.isfinite(dist); tiny=(cos>=.32)&(dist<.001); pairs=[]
 for name in sorted(set(names)):
  L=np.flatnonzero(lit&(names==name)); C=np.flatnonzero(contacts&(names==name))
  if len(L)==0:continue
  tree=cKDTree(xy[L])
  for idx in C:
   cand=L[tree.query_ball_point(xy[idx],32.)]; cand=cand[np.abs(cos[cand]-cos[idx])<=.08]
   if len(cand)==0:continue
   near=cand[np.argmin(np.linalg.norm(xy[cand]-xy[idx],axis=1)+.001*np.abs(cos[cand]-cos[idx]))];pairs.append((int(idx),int(near)))
 entries={}; q=lambda a:dict(zip(['p01','p05','p50','p95','p99'],[round(float(v),3) for v in np.percentile(a,[1,5,50,95,99])]))
 debug={'geometry_samples':len(rows),'direct_visible_facing':int(np.sum(lit)),'real_near_occlusion_1_to_50mm':int(np.sum(contacts)),'far_architectural_shadow':int(np.sum(directfar)),'self_hit_under_1mm_excluded':int(np.sum(tiny)),'away_from_sun_excluded':int(np.sum(cos<.32)),'local_same_node_incidence_matched_pairs':len(pairs),'unique_lit_anchors':len(set(q[1] for q in pairs))}
 arr=np.array(pairs); vals={}; meta={}
 for mode in ('beauty','clay'):
  for rig in ('overcast','directional'):
   name=cam+'-'+rig+'-'+mode; f=p/(name+'.jpg'); rec=json.loads((p/(name+'.json')).read_text()); assert hashlib.sha256(f.read_bytes()).hexdigest()==rec['jpeg_sha256'];img=np.asarray(Image.open(f).convert('RGB'),dtype=float); assert list(img.shape)==[455,720,3]; Y=img@np.array([.2126,.7152,.0722]); sample=Y[xy[:,1],xy[:,0]];vals[rig,mode]=sample; stats=q(sample); stats.update({'geometry_fraction_below_5':round(float(np.mean(sample<5)),6),'geometry_fraction_above_250':round(float(np.mean(sample>250)),6),'bounded_readability_gate_pass':stats['p05']>=18 and stats['p99']<=245,'mean':round(float(np.mean(sample)),3),'sha256':rec['jpeg_sha256']}); entries[(rig+'_'+mode)]=stats;meta[(rig,mode)]=rec
   if len(arr):
    local=sample[arr[:,1]]-sample[arr[:,0]]; entries[(rig+'_'+mode)]['matched_contact_lit_minus_shadow_luma']=q(local);entries[(rig+'_'+mode)]['matched_contact_median_percent_of_lit']=round(float(np.median(local/np.maximum(sample[arr[:,1]],1)))*100,3)
 for mode in ('beauty','clay'):
  a,b=meta['overcast',mode],meta['directional',mode];assert a['camera']==b['camera'] and a['common']==b['common'] and a['native_geometry_manifest_sha256']==b['native_geometry_manifest_sha256'] and a['drawn_surface_placements']==b['drawn_surface_placements']
  if len(arr):
   diff=[]
   for r in ('overcast','directional'):
    sample=vals[r,mode];diff.append(sample[arr[:,1]]-sample[arr[:,0]])
   entries[mode+'_directional_minus_overcast_contact_contrast']=q(diff[1]-diff[0])
 report['measurements'][cam]={'sample_scope':'actual Corner/Visual first-hit samples only; no sky, windows, or other fixture objects counted','counts':debug,'view_results':entries,'all_fixed_camera_and_common_setting_identity_checks_pass':True}
report['limitations']=['JPEG 95-quality, sRGB display-referred luma not photometric lux','Actual source fixture lacks floor/full surrounding world; no player route, interior, sky atmosphere or performance claim','A-CORNER-005 geometry/material whole art remains held; study is comparison only','Contact pairs are sampled, not all surface points. Ray first hit is angled single directional source; real disc/sky path tracing softens shadow. No fabricated AO.','No player readability, human vision, Godot Forward+ renderer, or global map exposure equivalence claim.']
out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
