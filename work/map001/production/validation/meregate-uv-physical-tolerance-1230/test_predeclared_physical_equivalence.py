"""Run frozen source-based physical-equivalence rule on current actual original+candidate native arrays. Pure numeric local control, no source/environment asset edit."""
from pathlib import Path
import hashlib,itertools,os,subprocess,tempfile,json,zipfile
import numpy as np
from scipy.spatial import cKDTree
r=Path(__file__).resolve().parent;a=r.parent;prior=a/'meregate-enamel-edge-independent-qa-1230';base=a.parent/'props-recovery-2'
rulefile=prior/'predeclared-physical-equivalence-rule.json';frozen=rulefile.read_bytes();assert hashlib.sha256(frozen).hexdigest()=='fe2de4ac1b20abdb0296e87b27e2176849903e22c262c0d2be940b12c2f3648a';rule=json.loads(frozen);lim=rule['predeclared_numeric_thresholds'];original=json.loads((prior/'original-exact-edge-margin-proof.json').read_text());exact=json.loads((prior/'candidate-independent-role-and-uv-review.json').read_text())
source_archive=base/'meregate-readback/Map001-Meregate-Civic-Original-Unique-Source-Delta-R1.zip';candidate_prod=base/'meregate-r11-edge-uv/production';source_root=base/'brookmere/production'
def sha(b):return hashlib.sha256(b).hexdigest()
def parse_source(buf):
 vs=[];uvs=[];ns=[];faces=[]
 for line in buf.decode().splitlines():
  q=line.split()
  if not q:continue
  if q[0]=='v':vs.append([float(x)for x in q[1:4]])
  if q[0]=='vt':uvs.append([float(x)for x in q[1:3]])
  if q[0]=='vn':ns.append([float(x)for x in q[1:4]])
  if q[0]=='f':faces.append([[int(y)-1 for y in x.split('/')]for x in q[1:]])
 f=np.array(faces);v=np.array(vs);u=np.array(uvs);n=np.array(ns);return v[f[:,:,0]],u[f[:,:,1]],n[f[:,:,2]]
def metric(v):
 return {'min':float(np.min(v)),'p95':float(np.quantile(v,.95)),'max':float(np.max(v))}
def norm(n):
 l=np.linalg.norm(n,axis=-1,keepdims=True);assert np.all(l>0);return n/l
def winding(v):
 return np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
perm=list(itertools.permutations(range(3)))
# Compute native source correspondence independently, all actual indexed triangles. Winding source mapping can have import convention; require old/new agrees.
def align(src,actual):
 p,uv,n=actual
 distance,idx=cKDTree(p.mean(1)).query(src.mean(1),k=2)
 unique=len(set(idx[:,0]))==len(src)==len(p)
 gap=float(np.min(distance[:,1]-distance[:,0])*1000)
 nearest=p[idx[:,0]];uu=uv[idx[:,0]];nn=n[idx[:,0]]
 errors=np.stack([np.max(np.linalg.norm(src-nearest[:,q,:],axis=2),axis=1)for q in perm])
 chosen=np.argmin(errors,axis=0);per=np.array([perm[i]for i in chosen]);row=np.arange(len(src))[:,None]
 return (nearest[row,per],uu[row,per],nn[row,per],{'source_triangles':len(src),'native_triangles':len(p),'unique_one_to_one':bool(unique),'minimum_centroid_correspondence_margin_mm':gap,'max_centroid_distance_mm':float(max(distance[:,0])*1000)})
def lattice_metrics(a):
 # Direct evidence that the actual old native output lies on this observed coordinate lattice, not an assumed application-specific rounding algorithm.
 s=a[:,:,:2]*1000/lim['declared_original_lateral_lattice_quantum_mm'];n=np.rint(s).astype('int64')
 residual=float(np.max(abs(s-n))*lim['declared_original_lateral_lattice_quantum_mm'])
 ds=np.concatenate([np.diff(np.unique(n[:,:,axis]))for axis in [0,1]]);gcd=int(np.gcd.reduce(ds))
 return {'original_xy_lattice_residual_mm':residual,'observed_integer_step_gcd':gcd,'observed_xy_lattice_mm':gcd*lim['declared_original_lateral_lattice_quantum_mm']}
def gate(name,passed,observed=None):
 return {'gate':name,'pass':bool(passed),'observed':observed}
with tempfile.TemporaryDirectory(prefix='meregate-frozen-equivalence-')as td,zipfile.ZipFile(source_archive)as z:
 root=Path(td);assert sha(source_archive.read_bytes())==original['original_source_archive']['sha256']and z.testzip()is None
 prefix='production/Map001/Props/B-STREET_SIGN-003/'
 for mem in z.namelist():
  if mem.startswith(prefix):
   p=root/mem.removeprefix('production/');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(mem))
 stock=json.loads((base/'meregate/registered-stock.json').read_text())
 for q in stock.values():
  payload=(source_root/q['godot_path']).read_bytes();assert sha(payload)==q['sha256'];p=root/q['godot_path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(payload)
 delta='Map001/Props/B-STREET_SIGN-003/revisions/r1_1/';candidate_receipts=[]
 for f in (candidate_prod/delta).rglob('*'):
  if f.is_file()and f.suffix in ['.obj','.tscn','.import']:
   rel=str(f.relative_to(candidate_prod));p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);payload=f.read_bytes();p.write_bytes(payload);candidate_receipts.append({'path':rel,'sha256':sha(payload),'bytes':len(payload)})
 for t,q in exact['tiers'].items():
  assert any(v['path'].endswith('SM_Meregate_face_'+t+'_R1_1.obj')and v['sha256']==q['candidate_sha256']for v in candidate_receipts)
 (root/'verify.gd').write_bytes((r/'export_native_corner_attributes.gd').read_bytes());(root/'project.godot').write_text('[application]\nconfig/name="Meregate frozen physical tolerance independent QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
 def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=120)
 for _ in range(2):
  g=go(['--editor','--import','--quit']);log=g.stdout+g.stderr;assert g.returncode==0 and 'ERROR:'not in log,log[-2500:]
 g=go(['--quit-after','180','-s','res://verify.gd']);log=g.stdout+g.stderr;print(log,flush=True);(r/'native-exact-corner-export.log').write_text(log);assert g.returncode==0 and 'ERROR:'not in log and (root/'native-corner-review.json').exists(),log
 native=json.loads((root/'native-corner-review.json').read_text());report={'rule_sha256':sha(frozen),'rule_file':str(rulefile),'source_native_pinned_prior_strict_failure_preserved':True,'actual_native_material_and_collision':native,'candidate_exact_bytes':candidate_receipts,'tiers':{}}
 global_gates=[gate('source exact UV-only proof and original front/back/bevel bytes exact',all(q['raw_all_other_bytes_exact']and q['unchanged_vertex_normal_face_indices']for q in exact['tiers'].values())),gate('actual 8 other mesh role resources and 8 collision resources equal',native['actual_unchanged_mesh_roles']==8 and native['actual_unchanged_collision_shapes']==8),gate('exact original inherited face material unchanged',all(q['actual_same_material'].endswith('MAT_Meregate_face.tres')and q['actual_same_transform_and_lod']for q in native['tiers'].values()))]
 for tier in ['Near','Far']:
  orig_mem='production/Map001/Props/B-STREET_SIGN-003/meshes/SM_Meregate_face_'+tier+'.obj';src,srcu,srcn=parse_source(z.read(orig_mem))
  barrel=np.zeros(len(src),dtype=bool);barrel[original['baseline'][tier]['barrel_face_indices']]=True
  def load(kind):
   p=np.fromfile(root/(tier+'-'+kind+'-p.bin'),dtype='<f4').reshape(-1,3,3).astype('float64');u=np.fromfile(root/(tier+'-'+kind+'-uv.bin'),dtype='<f4').reshape(-1,3,2).astype('float64');n=np.fromfile(root/(tier+'-'+kind+'-n.bin'),dtype='<f4').reshape(-1,3,3).astype('float64');assert p.shape==n.shape and u.shape[:2]==p.shape[:2];return p,u,n
  old=load('original');new=load('candidate')
  o,ou,on,om=align(src,old);c,cu,cn,cm=align(src,new)
  eps=lim['source_float_guard_mm'];gates=[]
  lattice=lattice_metrics(o);gates.append(gate('observed old native .1mm XY lattice precondition',lattice['original_xy_lattice_residual_mm']<=lim['original_lattice_max_residual_mm'] and lattice['observed_integer_step_gcd']==1,lattice))
  gates.append(gate('one-to-one unambiguous exact authored source triangle correspondence',om['unique_one_to_one'] and cm['unique_one_to_one'] and min(om['minimum_centroid_correspondence_margin_mm'],cm['minimum_centroid_correspondence_margin_mm'])>lim['source_position_envelope_mm'],{'original':om,'candidate':cm}))
  origerr=np.linalg.norm(o-src,axis=2)*1000;newerr=np.linalg.norm(c-src,axis=2)*1000;pairerr=np.linalg.norm(c-o,axis=2)*1000
  for name,x in [('original native to exact source',origerr),('candidate native to exact source',newerr)]:gates.append(gate(name+' envelope',float(x.max())<=lim['source_position_envelope_mm'],metric(x)))
  gates.append(gate('native pair physical envelope',float(pairerr.max())<=lim['native_pair_position_envelope_mm'],metric(pairerr)))
  depth=float(np.max(abs(c[:,:,2]-o[:,:,2]))*1000);bounds=float(np.max(abs(np.array([c.reshape(-1,3).min(0),c.reshape(-1,3).max(0)])-np.array([o.reshape(-1,3).min(0),o.reshape(-1,3).max(0)])))*1000)
  sign=np.sum(winding(o)*winding(c),axis=1)>0
  gates.append(gate('native depth fixed',depth<=lim['native_depth_delta_mm'],depth));gates.append(gate('native bounds exact within precision',bounds<=lim['native_aabb_min_max_axis_delta_mm'],bounds));gates.append(gate('native source-corresponded winding 100%',np.all(sign),float(np.mean(sign))))
  ud=np.linalg.norm(cu[~barrel]-ou[~barrel],axis=2);nd=np.linalg.norm(norm(cn)-norm(on),axis=2)
  gates.append(gate('untargeted actual native UV vectors unchanged within project seam tolerance',float(ud.max())<=lim['untargeted_native_corner_uv_vector_delta'],metric(ud)));gates.append(gate('all actual native normal unit vectors unchanged within project seam tolerance',float(nd.max())<=lim['all_native_corner_normal_unit_vector_delta'],metric(nd)))
  # Candidate native UV areas, targeted original ink margin already tested against exact source actual UV polygon; preserve both proof sets.
  u=cu
  ab=u[:,1]-u[:,0];ac=u[:,2]-u[:,0];area=abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]);tan=native['tiers'][tier]['candidate']
  gates.append(gate('native corrected UV nondegenerate and finite tangent + source print guard',np.all(area>1e-12)and tan['tangent_values']==tan['finite_tangent_values']and tan['finite_tangent_values']>0 and exact['tiers'][tier]['conservative_bilinear_minimum_print_clearance_px']>=lim['intended_side_min_bilinear_print_clearance_pixels'],{'minimum_uv_area2':float(area.min()),'source_print_guard_px':exact['tiers'][tier]['conservative_bilinear_minimum_print_clearance_px'],'finite_tangent_values':tan['finite_tangent_values']}))
  # Negative control deliberately move a single inner (non-bounds-extreme) barrel corner laterally +0.300 mm; no source/host changes.
  low=c.reshape(-1,3).min(0);high=c.reshape(-1,3).max(0);mask=barrel[:,None]&(c[:,:,0]>low[0]+.001)&(c[:,:,0]<high[0]-.001)
  cidx=tuple(np.argwhere(mask)[0]);bad=c.copy();bad[cidx+(0,)]+=.0003
  badsource=float(np.max(np.linalg.norm(bad-src,axis=2))*1000);badpair=float(np.max(np.linalg.norm(bad-o,axis=2))*1000)
  badbound=float(np.max(abs(np.array([bad.reshape(-1,3).min(0),bad.reshape(-1,3).max(0)])-np.array([low,high])))*1000)
  negative={'deliberate_local_lateral_shift_mm':.3,'source_triangle_and_corner':list(map(int,cidx)),'source_file_unchanged':True,'numeric_control_max_source_error_mm':badsource,'numeric_control_max_native_pair_error_mm':badpair,'numeric_control_bounds_delta_mm':badbound,'source_envelope_rejects':badsource>lim['source_position_envelope_mm'],'native_pair_envelope_rejects':badpair>lim['native_pair_position_envelope_mm']}
  gates.append(gate('deliberately worse local numeric shifted control rejected without AABB shift',negative['source_envelope_rejects']and negative['native_pair_envelope_rejects']and badbound<=lim['native_aabb_min_max_axis_delta_mm'],negative))
  report['tiers'][tier]={'frozen_gates':gates,'passed':sum(q['pass']for q in gates),'total':len(gates),'prior_strict_native_signature':'FAILED (separate, not relabeled)','max_native_pair_position_mm':float(pairerr.max()),'untargeted_native_uv_delta':metric(ud),'native_corner_normal_delta':metric(nd),'negative_control':negative}
 report['global_gates']=global_gates;report['scoped_physical_equivalence_eligible']=all(q['pass']for q in global_gates)and all(q['passed']==q['total']for q in report['tiers'].values());report['decision']='SCOPED NUMERIC ELIGIBLE, STRICT SIGNATURE FAIL RETAINED, WHOLE ASSET HELD'if report['scoped_physical_equivalence_eligible']else'HOLD: ONE OR MORE PREDECLARED GATES FAILED; DO NOT ALTER THRESHOLDS OR SOURCE'
 report['no_visual_or_whole_approval']=True
 (r/'actual-predeclared-rule-test.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report['decision'])
 for tier,q in report['tiers'].items():print(tier,q['passed'],q['total'],'failed',[(x['gate'],x['observed'])for x in q['frozen_gates']if not x['pass']])
