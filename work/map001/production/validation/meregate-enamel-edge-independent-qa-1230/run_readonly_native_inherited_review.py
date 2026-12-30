"""Independent cold native role binding/triangle/UV/tangent check using source archive and actual candidate delta bytes, temporary host only."""
from pathlib import Path
import tempfile,os,subprocess,json,zipfile,hashlib,itertools
import numpy as np
from scipy.spatial import cKDTree
r=Path(__file__).resolve().parent;base=r.parent.parent/'props-recovery-2';archive=base/'meregate-readback/Map001-Meregate-Civic-Original-Unique-Source-Delta-R1.zip';candidate=base/'meregate-r11-edge-uv/production';original=json.loads((r/'original-exact-edge-margin-proof.json').read_text());proof=json.loads((r/'candidate-independent-role-and-uv-review.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(archive.read_bytes())==original['original_source_archive']['sha256']
with tempfile.TemporaryDirectory(prefix='meregate-independent-native-role-')as td,zipfile.ZipFile(archive)as z:
 root=Path(td);prefix='production/Map001/Props/B-STREET_SIGN-003/'
 for m in z.namelist():
  if not m.startswith(prefix):continue
  path=root/m.removeprefix('production/');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(z.read(m))
 stock=json.loads((base/'meregate/registered-stock.json').read_text());source_root=base/'brookmere/production'
 for q in stock.values():
  b=(source_root/q['godot_path']).read_bytes();assert sha(b)==q['sha256'];path=root/q['godot_path'];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
 # Exact actual candidate only, no original base overwritten; candidate source OBJ and inherited scene bytes retained in independent proof.
 delta='Map001/Props/B-STREET_SIGN-003/revisions/r1_1/'
 actual=[]
 for f in (candidate/delta).rglob('*'):
  if f.is_file()and f.suffix in ['.obj','.tscn','.import']:
   rel=str(f.relative_to(candidate));p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);b=f.read_bytes();p.write_bytes(b);actual.append({'path':rel,'sha256':sha(b),'bytes':len(b)})
 for t,q in proof['tiers'].items():
  assert any(v['path'].endswith('SM_Meregate_face_'+t+'_R1_1.obj')and v['sha256']==q['candidate_sha256']for v in actual)
 (root/'verify.gd').write_bytes((r/'verify_actual_native_inherited_role.gd').read_bytes());(root/'project.godot').write_text('[application]\nconfig/name="Meregate independent native role review"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
 def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=120)
 for _ in range(2):
  g=go(['--editor','--import','--quit']);log=g.stdout+g.stderr;assert g.returncode==0 and 'ERROR:'not in log,log[-2500:]
 g=go(['--quit-after','180','-s','res://verify.gd']);log=g.stdout+g.stderr;print(log,flush=True);(r/'native-role-review.log').write_text(log);assert g.returncode==0 and 'ERROR:'not in log and (root/'actual-native-role-proof.json').exists(),log[-2000:]
 data=json.loads((root/'actual-native-role-proof.json').read_text());data['exact_candidate_bytes']=actual
 for tier,q in data['face_tiers'].items():
  a=np.fromfile(root/('native-'+tier+'-original-faces.bin'),dtype='<f4').reshape(-1,3,3).astype('float64')
  b=np.fromfile(root/('native-'+tier+'-corrected-faces.bin'),dtype='<f4').reshape(-1,3,3).astype('float64')
  assert len(a)==len(b)
  c,ix=cKDTree(b.mean(1)).query(a.mean(1),k=1)
  # Quantify real vertex deviation independently of native importer ordering, allowing any face vertex permutation for measurement; orientation sign separately.
  assert len(set(ix))==len(a),(tier,'native centroid not one-to-one')
  near=b[ix];perms=list(itertools.permutations(range(3)));err=np.stack([np.max(np.linalg.norm(a-near[:,p,:],axis=2),axis=1)for p in perms]);best=np.argmin(err,axis=0);delta=err[best,np.arange(len(a))]
  aa=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bb=np.cross(near[:,1]-near[:,0],near[:,2]-near[:,0]);orient=np.sum(aa*bb,axis=1)>0
  bp=np.stack([near[i,perms[best[i]],:] for i in range(len(a))])
  diff=bp-a; iv=np.unravel_index(np.argmax(np.linalg.norm(diff,axis=2)),diff.shape[:2])
  srcname='production/Map001/Props/B-STREET_SIGN-003/meshes/SM_Meregate_face_'+tier+'.obj'
  sv=np.array([[float(x)for x in l.split()[1:]]for l in z.read(srcname).decode().splitlines()if l.startswith('v ')])
  kd=cKDTree(sv);d0,i0=kd.query(a.reshape(-1,3));d1,i1=kd.query(b.reshape(-1,3))
  origimp=root/'Map001/Props/B-STREET_SIGN-003/meshes'/('SM_Meregate_face_'+tier+'.obj.import')
  revimp=root/'Map001/Props/B-STREET_SIGN-003/revisions/r1_1/meshes'/('SM_Meregate_face_'+tier+'_R1_1.obj.import')
  def params(p):return dict(l.split('=',1)for l in p.read_text().split('[params]')[1].splitlines()if '='in l)
  pi,pr=params(origimp),params(revimp)
  q['actual_native_import_params']={'original':pi,'candidate':pr,'equal':pi==pr}
  q['independent_native_position_matching']={'matched_triangles':len(a),'maximum_vertex_delta_mm':float(delta.max()*1000),'p95_vertex_delta_mm':float(np.quantile(delta,.95)*1000),'maximum_centroid_delta_mm':float(c.max()*1000),'native_triangle_winding_agrees_fraction':float(orient.mean()),'original_native_faces_sha256':sha((root/('native-'+tier+'-original-faces.bin')).read_bytes()),'corrected_native_faces_sha256':sha((root/('native-'+tier+'-corrected-faces.bin')).read_bytes()),'actual_max_axis_abs_delta_xyz_mm':(np.max(abs(diff),axis=(0,1))*1000).tolist(),'largest_delta_original_xyz_m':a[iv].tolist(),'largest_delta_corrected_xyz_m':bp[iv].tolist(),'largest_pair_delta_xyz_mm':(diff[iv]*1000).tolist(),'original_import_max_nearest_exact_source_vertex_delta_mm':float(max(d0)*1000),'corrected_import_max_nearest_exact_source_vertex_delta_mm':float(max(d1)*1000),'original_import_max_nearest_source_axis_delta_mm':(np.max(abs(a.reshape(-1,3)-sv[i0]),axis=0)*1000).tolist(),'corrected_import_max_nearest_source_axis_delta_mm':(np.max(abs(b.reshape(-1,3)-sv[i1]),axis=0)*1000).tolist()}
  q['actual_native_face_bounds_m']={'original_min':a.reshape(-1,3).min(0).tolist(),'original_max':a.reshape(-1,3).max(0).tolist(),'corrected_min':b.reshape(-1,3).min(0).tolist(),'corrected_max':b.reshape(-1,3).max(0).tolist(),'minimum_delta_xyz_mm':((b.reshape(-1,3).min(0)-a.reshape(-1,3).min(0))*1000).tolist(),'maximum_delta_xyz_mm':((b.reshape(-1,3).max(0)-a.reshape(-1,3).max(0))*1000).tolist()}
  assert q['corrected']['zero_area_uv_faces']==0 and q['corrected']['triangles']==q['original']['triangles'] and q['corrected']['finite_tangent_values']==q['corrected']['tangent_array_values'] and q['corrected']['finite_tangent_values']>0
 data['scope']='Native imported original and inherited actual candidate role verification only; no rendering, full wall fit, target GPU or art claim.'
 (r/'actual-native-role-proof.json').write_text(json.dumps(data,indent=2)+'\n')
 print(data['face_tiers'])
