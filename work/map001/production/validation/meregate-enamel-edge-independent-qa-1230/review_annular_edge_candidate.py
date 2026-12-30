"""Read exact original retained face mesh archive, independently compare candidate UV loops/triangle geometry/material/graphic and numeric margin. No edits to production or visual capture."""
from pathlib import Path
import json,numpy as np,hashlib,zipfile,sys
p=Path(__file__).resolve().parent;a=p.parent.parent/'props-recovery-2'
base=a/'meregate-readback/Map001-Meregate-Civic-Original-Unique-Source-Delta-R1.zip';original=json.loads((p/'original-exact-edge-margin-proof.json').read_text());assert hashlib.sha256(base.read_bytes()).hexdigest()==original['original_source_archive']['sha256']
candidate_dir=Path(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()
def parse_obj(buf):
 vs=[];uvs=[];ns=[];faces=[]
 for line in buf.decode().splitlines():
  q=line.split()
  if not q:continue
  if q[0]=='v':vs.append([float(x)for x in q[1:4]])
  if q[0]=='vt':uvs.append([float(x)for x in q[1:3]])
  if q[0]=='vn':ns.append([float(x)for x in q[1:4]])
  if q[0]=='f':faces.append([[int(y)-1 for y in x.split('/')]for x in q[1:]])
 return np.array(vs),np.array(uvs),np.array(ns),np.array(faces)
def stats(x):return {'min':float(np.min(x)),'median':float(np.median(x)),'max':float(np.max(x))}
def min_triangle_radius(w):
 # Triangle interior radial lower bound from every edge's closest point to center; center excluded by angular range.
 q=w-.5;d=np.roll(q,-1,axis=1)-q;t=np.clip(-np.sum(q*d,axis=-1)/np.sum(d*d,axis=-1),0,1);mins=np.min(np.linalg.norm(q+d*t[...,None],axis=-1),axis=1)
 if np.any(mins<.48):raise ValueError('UV triangle crossed safe annulus',mins.min())
 return mins
out={'role_original':'existing original dielectric MAT_Meregate_face, original graphic and enamel roughness retained','baseline_archive_sha256':original['original_source_archive']['sha256'],'source_review_scope':'candidate source-only UV loop diff and metric mapping. No graphical quality approval.','candidate_path':str(candidate_dir),'tiers':{},'unchanged_candidate_files_present_and_checked':[]}
with zipfile.ZipFile(base)as z:
 for t in ['Near','Far']:
  name='SM_Meregate_face_'+t+'.obj';member='production/Map001/Props/B-STREET_SIGN-003/meshes/'+name
  olds=z.read(member);matches=[f for f in candidate_dir.rglob('SM_Meregate_face_'+t+'_R1_1.obj')if f.is_file() and '.godot'not in f.parts] or [f for f in candidate_dir.rglob(name)if f.is_file() and '.godot'not in f.parts]
  if not matches:raise FileNotFoundError(name)
  # Multiple candidate materializations permitted only if bytes identical; choose shortest path.
  files={sha(f.read_bytes()):f for f in matches};assert len(files)==1,(name,'ambiguous candidate')
  f=next(iter(files.values()));news=f.read_bytes()
  ol=olds.splitlines(keepends=True);nl=news.splitlines(keepends=True);assert len(ol)==len(nl)
  rawdiff={i for i,(a,b)in enumerate(zip(ol,nl))if a!=b};assert len(rawdiff)==(480 if t=='Near'else 240)and all(ol[i].startswith(b'vt ')and nl[i].startswith(b'vt ')for i in rawdiff)
  ro=b''.join(a for i,a in enumerate(ol)if i not in rawdiff);rn=b''.join(a for i,a in enumerate(nl)if i not in rawdiff);assert ro==rn
  v,uv,n,idx=parse_obj(olds);v2,w2,n2,idx2=parse_obj(news)
  assert np.array_equal(v,v2)and np.array_equal(n,n2)and np.array_equal(idx,idx2),('original geometry/normal/face index drift',t)
  w=uv[idx[:,:,1]];wn=w2[idx2[:,:,1]];barrel=np.zeros(len(idx),dtype=bool);barrel[original['baseline'][t]['barrel_face_indices']]=True
  changed=np.any(w!=wn,axis=(1,2));assert np.array_equal(changed,barrel),(t,changed.sum(),barrel.sum())
  # Positive UV area per original triangle, no degenerate tangent-chart positions.
  ab=wn[:,1]-wn[:,0];ac=wn[:,2]-wn[:,0];areas=.5*abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]);assert np.min(areas)>1e-12
  wb=wn[barrel];rad=np.linalg.norm(wb-.5,axis=-1);mr=min_triangle_radius(wb)
  low,high=original['proposed_barrel_annulus_bounds'];assert np.min(rad)>low-3e-6 and np.max(rad)<high+3e-6
  # Metric deformation: for each true cylindrical face, represent original actual 3D triangle intrinsically in local 2D plane,
  # then map UV into meters at the unchanged face texture metric .434m per U/V.
  pts=v[idx[barrel,:,0]];A=pts[:,1]-pts[:,0];B=pts[:,2]-pts[:,0];l=np.linalg.norm(A,axis=-1);dot=np.sum(A*B,axis=-1)/l;h=np.linalg.norm(np.cross(A,B),axis=-1)/l
  X=np.zeros((len(A),2,2));X[:,0,0]=l;X[:,0,1]=dot;X[:,1,1]=h
  U=np.stack(((wb[:,1]-wb[:,0])*.434,(wb[:,2]-wb[:,0])*.434),axis=-1)
  sv=np.linalg.svd(U@np.linalg.inv(X),compute_uv=False)
  # Actual filled side UV chart has shared vertex continuity at all barrel loops.
  by={}
  for fidx,tex in zip(idx[barrel],wb):
   for i,j in zip(fidx[:,0],tex):
    if i in by:assert np.array_equal(by[i],j),('side vertex seam discontinuity',t)
    by[i]=j
  # Conservative margin to all known print support, including triangle chord interior; bilinear footprint.
  gap=(float(mr.min())-original['outermost_print_radius'])*1023-np.sqrt(2)
  assert gap>35
  out['tiers'][t]={'candidate_file':str(f),'original_sha256':sha(olds),'candidate_sha256':sha(news),'candidate_git_blob':gitsha(news),'unchanged_vertex_normal_face_indices':True,'unchanged_front_back_bevel_faces':int((~barrel).sum()),'actual_corrected_barrel_faces':int(changed.sum()),'all_face_uv_areas_nonzero':True,'barrel_uv_area':stats(areas[barrel]),'uv_radius_vertices':stats(rad),'uv_triangle_interior_minimum_radius':float(mr.min()),'conservative_bilinear_minimum_print_clearance_px':gap,'uv_metric_singular_value_low':stats(sv[:,1]),'uv_metric_singular_value_high':stats(sv[:,0]),'original_shared_vertex_side_uv_continuity':True,'actual_changed_uv_corner_count':int(np.count_nonzero(np.any(w!=wn,axis=-1))),'raw_only_changed_vt_rows_count':len(rawdiff),'raw_all_other_bytes_sha256':sha(ro),'raw_all_other_bytes_exact':True}
 # Check all candidate-local present nonface production artifact bytes against original archive where names match.
 # Candidates may include only two face mesh bodies and separate proof/author script delta; untouched roles inherited from original exact canonical source.
 for member in z.namelist():
  if not member.startswith('production/Map001/Props/B-STREET_SIGN-003/')or member.endswith('.import')or 'SM_Meregate_face_' in member:continue
  name=Path(member).name
  for f in candidate_dir.rglob(name):
   if f.is_file()and '.godot'not in f.parts:
    assert f.read_bytes()==z.read(member),('unrelated production artifact changed',name)
    out['unchanged_candidate_files_present_and_checked'].append({'relative_asset_member':member,'sha256':sha(z.read(member))})
(outpath:=p/'candidate-independent-role-and-uv-review.json').write_text(json.dumps(out,indent=2)+'\n')
print([(t,j['actual_corrected_barrel_faces'],j['unchanged_front_back_bevel_faces'],j['conservative_bilinear_minimum_print_clearance_px'],j['uv_metric_singular_value_low'],j['uv_metric_singular_value_high'])for t,j in out['tiers'].items()])
