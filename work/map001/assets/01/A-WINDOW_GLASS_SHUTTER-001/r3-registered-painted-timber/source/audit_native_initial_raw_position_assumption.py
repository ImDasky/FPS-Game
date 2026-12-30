from pathlib import Path
import sys,numpy as np,json,hashlib
D=Path(__file__).resolve().parents[1];A=Path(sys.argv[1]);old_arrays=Path(sys.argv[2]);new_arrays=Path(sys.argv[3])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=json.loads((D/'native/geometry.json').read_text())
def native(prefix):
 v=np.fromfile(A/(prefix+'.xyz'),'<f4').reshape(-1,3);i=np.fromfile(A/(prefix+'.idx'),'<i4').reshape(-1,3);n=np.fromfile(A/(prefix+'.norm'),'<f4').reshape(-1,3);u=np.fromfile(A/(prefix+'.uv'),'<f4').reshape(-1,2)
 return v,i,n,u
def tri_map(ar,oriented=True):
 v,i,n,u=ar;d={}
 for tri in i:
  raw=[v[x].tobytes() for x in tri]
  k=min(range(3),key=lambda q:raw[q])
  ix=np.roll(tri,-k) if oriented else tri[np.argsort(np.array(raw,dtype='S12'))]
  key=b''.join(v[t].tobytes() for t in ix)
  assert key not in d
  d[key]=(n[ix] if n is not None else None,u[ix],v[ix])
 return d
def source_obj(p,r):
 v=[];uv=[];f=[];ft=[]
 for line in p.read_text().splitlines():
  if line.startswith('v '):v.append([float(x)for x in line.split()[1:]])
  if line.startswith('vt '):uv.append([float(x)for x in line.split()[1:]])
  if line.startswith('f '):
   a=[list(map(int,x.split('/')))for x in line.split()[1:]]
   f.append([x[0]-1 for x in a]);ft.append([x[1]-1 for x in a])
 # Actual source UV in native importer top-origin convention.
 v=np.asarray(v,np.float32);uv=np.asarray(uv,np.float32);uv[:,1]=1-uv[:,1];f=np.array(f);ft=np.array(ft)
 actual={}
 off=0
 for c in r['components']:
  count=c['triangles'];member=c['name'].rsplit('_',2)[0]
  for a,b in zip(f[off:off+count],ft[off:off+count]):
   raw=[v[x].tobytes() for x in a];ix=sorted(range(3),key=lambda k:raw[k]);key=b''.join(v[a[t]].tobytes()for t in ix)
   assert key not in actual
   actual[key]=(uv[b[ix]],member)
  off+=count
 return actual
out={}
for tier,r in j['roles'].items():
 p=native(tier+'-old');q=native(tier)
 x=tri_map(p);y=tri_map(q);assert x.keys()==y.keys()
 aa=np.concatenate([x[k][0] for k in sorted(x)]);bb=np.concatenate([y[k][0] for k in sorted(x)])
 ang=np.rad2deg(np.arccos(np.clip(np.sum(aa.astype(float)*bb.astype(float),axis=1)/(np.linalg.norm(aa.astype(float),axis=1)*np.linalg.norm(bb.astype(float),axis=1)),-1,1)))
 source=source_obj(D/'native'/r['file'],r);actual={}
 v,idx,n,uv=q
 for tri in idx:
  raw=[v[x].tobytes() for x in tri];ix=sorted(range(3),key=lambda k:raw[k]);key=b''.join(v[tri[t]].tobytes()for t in ix);assert key not in actual
  actual[key]=uv[tri[ix]]
 assert source.keys()==actual.keys()
 uvmax=0.;min_seam=10000.;member_set=set()
 for k,(u,m) in source.items():
  v=actual[k];uvmax=max(uvmax,float(np.max(np.abs(v-u))))
  crop=j['crops'][m];b=crop['board'];xpix=v[:,0]*2048;member_set.add(m)
  min_seam=min(min_seam,float(np.min(xpix)-j['actual_detected_donor_board_seam_columns'][b]),float(j['actual_detected_donor_board_seam_columns'][b+1]-np.max(xpix)))
 assert uvmax<2e-7 and min_seam>18 and len(member_set)==44
 out[tier]={'oriented_native_triangle_positions_exact':True,'native_actual_corner_normal_byte_exact':bool(np.array_equal(aa,bb)),'corner_count':len(aa),'normals_byte_mismatched_count':int(np.count_nonzero(np.any(aa!=bb,axis=1))),'actual_normal_vector_delta_max':float(np.max(np.linalg.norm(aa.astype(float)-bb.astype(float),axis=1))),'actual_corner_normal_angle_deg_max':float(np.max(ang)),'angle_p99_deg':float(np.percentile(ang,99)),'actual_native_source_uv_triangle_corner_match_max':uvmax,'actual_native_uv_min_source_seam_distance_px':min_seam,'actual_native_members':len(member_set),'source_position_face_exact':r['source_positions_and_ordered_face_indices_exact'],'array_locks':{p.name:sha(p) for p in A.glob(tier+'*')}}
# Actual R2/R3 Eye exported mesh/camera records. Non-film arrays, material, placement unchanged.
lo=json.loads((old_arrays/'native-geometry-manifest.json').read_text());ln=json.loads((new_arrays/'native-geometry-manifest.json').read_text())
assert lo['cameras']==ln['cameras'];o={x['path']:x for x in lo['objects']};n={x['path']:x for x in ln['objects']};assert o.keys()==n.keys()
old_nonfilm=0;exact_pairs=set()
for p in o:
 a,b=o[p],n[p]
 assert a['world']==b['world'] and a['range_m_from_actual_street_eye']==b['range_m_from_actual_street_eye']
 if p.endswith('PaintFilm'):continue
 assert len(a['parts'])==len(b['parts']);old_nonfilm+=1
 for (i,m),(u,v) in zip(a['parts'],b['parts']):
  assert lo['materials'][m]==ln['materials'][v]
  for suf in ['.xyz','.uv','.norm','.idx']:
   assert sha(old_arrays/(i+suf))==sha(new_arrays/(u+suf));exact_pairs.add((i,u,suf))
receipt={'scope':'Source authored geometry exact; actual R2/R3 native oriented positions exact. Additional strict native corner-normal byte parity remains FAILED in both tiers; measured actual small angle differences quantified without replacing strict gate. Actual native UV points verified against authored crop and seam exclusion, all four material roles separately sampled.','tiers':out,'actual_nonfilm_placements_unchanged':old_nonfilm,'actual_unique_nonfilm_buffer_pairs_exact':len(exact_pairs),'actual_eye_old_new_camera_transforms_exact':True,'native_previous_array_manifest_sha256':sha(old_arrays/'native-geometry-manifest.json'),'candidate_array_manifest_sha256':sha(new_arrays/'native-geometry-manifest.json'),'candidate_loaded_array_hashes':{p.name:sha(p)for p in sorted(new_arrays.iterdir()) if p.is_file()},'strict_native_normal_gate':'FAILED_RETAINED_NEAR_AND_FAR; actual material UV tangents changed; cause not proven, no native normal identity claim.'}
(D/'checks/native-physical-uv-measurement.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:{x:y for x,y in v.items() if x!='array_locks'} for k,v in out.items()}))
