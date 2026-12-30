"""Deterministic bounded game-art profile experiment. No real infrastructure design. Modify only the central original mortar visual fill, preserving original source and native collider. Original GLB JSON, triangle indices, UVs and every unrelated byte remain exact."""
from pathlib import Path
import sys,hashlib,json,struct,numpy as np,base64
stock,r=map(lambda p:Path(p).resolve(),sys.argv[1:3]);sha=lambda b:hashlib.sha256(b).hexdigest();ORIG={'Near':'90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d','Far':'6e24ed9f51ead7c26187c18f67013d031be60261a2c8a11cd4d1d2b490f0cd4a'}
# Explicit artistic cross-section following the original photographed stone bevel with a visible mortar recess. Only original middle joint, no changes to end/neighbor interfaces.
pairs=[((0.,0.),(0.,.059)),((.007,0.),(.001,.069)),((.007,.069),(.006,.080)),((.029,.093),(.027,.093))]
report={}
for tier,h in ORIG.items():
 p=stock/('D-CURB-001-'+tier+'.glb');raw=p.read_bytes();assert sha(raw)==h;js=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+js]);off=js+28;b=bytearray(raw)
 prim=j['meshes'][0]['primitives'][1];assert len(j['meshes'][0]['primitives'])==2
 def acc(i,body=raw):
  k=j['accessors'][i];v=j['bufferViews'][k['bufferView']];assert v.get('byteStride')is None and v['buffer']==0;dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[k['type']]
  start=off+v.get('byteOffset',0)+k.get('byteOffset',0);ar=np.frombuffer(body,{5126:'<f4',5123:'<u2',5125:'<u4'}[k['componentType']],k['count']*dim,start).reshape(-1,dim)
  return ar.copy(),start
 a={k:acc(v)for k,v in prim['attributes'].items()};pos=a['POSITION'][0].copy();f=acc(prim['indices'])[0].reshape(-1,3).astype(int);T=pos[f];ix=np.flatnonzero(np.all(abs(T[:,:,2]+2)<.006,axis=1));ids=np.unique(f[ix]);assert ix.tolist()==list(range(24,48)) and len(ids)==42 and set(ids).isdisjoint(set(np.delete(f,ix,axis=0).ravel()))
 mapped=[]
 for old,new in pairs:
  idx=ids[np.all(np.abs(pos[ids,:2]-np.asarray(old))<2e-7,axis=1)]
  assert len(idx)>0;pos[idx,:2]=new;mapped.append({'old_x_y':list(old),'new_x_y':list(new),'actual_vertex_copies':len(idx),'actual_indices':idx.tolist()})
 t=pos[f[ix]].astype(float);ed1=t[:,1]-t[:,0];ed2=t[:,2]-t[:,0];cross=np.cross(ed1,ed2);A=np.linalg.norm(cross,axis=1);assert min(A)>1e-10
 # Same actual central closed 24 triangle topology. No triangle changed outside this component.
 v=pos[ids];_,widx=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);dmap=dict(zip(ids.tolist(),widx.tolist()));w=np.asarray([[dmap[q]for q in k]for k in f[ix]]);assert len(np.unique(w))==14;e=np.sort(np.vstack([w[:,[0,1]],w[:,[1,2]],w[:,[0,2]]]),axis=1);_,c=np.unique(e,axis=0,return_counts=True);assert np.all(c==2)
 # Exact existing UV chart and indices are deliberately unchanged. Recompute weighted geometric normals and tangent handedness only on original central joint vertices.
 uv=a['TEXCOORD_0'][0][f[ix]].astype(float);x=uv[:,1]-uv[:,0];y=uv[:,2]-uv[:,0];det=x[:,0]*y[:,1]-x[:,1]*y[:,0];assert min(abs(det))>1e-10
 tangent=(ed1*y[:,1,None]-ed2*x[:,1,None])/det[:,None];bit=(ed2*x[:,0,None]-ed1*y[:,0,None])/det[:,None]
 N=np.zeros((len(pos),3),float);U=N.copy();V=N.copy()
 for k,tr in enumerate(f[ix]):
  for z in tr:N[z]+=cross[k];U[z]+=tangent[k]*A[k];V[z]+=bit[k]*A[k]
 no=a['NORMAL'][0].copy();ta=a['TANGENT'][0].copy()
 for i in ids:
  n=N[i]/np.linalg.norm(N[i]);u=U[i]-n*np.dot(U[i],n);u=u/np.linalg.norm(u);sign=-1. if np.dot(np.cross(n,u),V[i])<0 else 1.
  no[i]=n;ta[i,:3]=u;ta[i,3]=sign
 assert np.isfinite(no).all() and np.isfinite(ta).all();assert max(abs(np.linalg.norm(no[ids],axis=1)-1))<2e-6;assert max(abs((no[ids]*ta[ids,:3]).sum(axis=1)))<2e-6
 for key,vv in [('POSITION',pos),('NORMAL',no),('TANGENT',ta)]:
  old,start=a[key];other=np.setdiff1d(np.arange(len(pos)),ids);assert np.array_equal(vv[other],old[other]);b[start:start+old.nbytes]=vv.astype('<f4',copy=False).tobytes()
 result=bytes(b);diff=[i for i,(x,y)in enumerate(zip(raw,result))if x!=y];assert len(result)==len(raw) and len(diff)>0;assert raw[:off]==result[:off]
 # Exact small changed-byte runs independently reconstruct corrected full native from the authorized original; no full donor body included in delta.
 runs=[];start=diff[0];last=start
 for k in diff[1:]:
  if k==last+1:last=k
  else:runs.append([start,base64.b64encode(result[start:last+1]).decode()]);start=last=k
 runs.append([start,base64.b64encode(result[start:last+1]).decode()])
 patch={'original_sha256':h,'corrected_sha256':sha(result),'original_and_corrected_bytes':len(raw),'changed_byte_count':len(diff),'runs':runs}
 z=bytearray(raw)
 for start,data in runs:
  q=base64.b64decode(data);z[start:start+len(q)]=q
 assert bytes(z)==result
 (r/'source'/('CurbLipR3-'+tier+'.byte-delta.json')).write_text(json.dumps(patch,indent=2)+'\n')
 fpath=r/'production'/('D-CURB-001-R3Candidate-'+tier+'.glb');fpath.write_bytes(result)
 report[tier]={'original_sha256':h,'corrected_native_sha256':sha(result),'bytes':len(result),'original_json_and_other_buffers_exact':True,'modified_primitive':1,'modified_component_triangle_ids':ix.tolist(),'isolated_vertex_ids':ids.tolist(),'actually_mapped_visual_profiles':mapped,'changed_bytes':len(diff),'original_triangle_indices_all_exact':True,'original_uv0_all_exact':True,'central_actual_closed_welded_vertices':14,'central_actual_triangles':24,'minimum_double_triangle_area_m2':float(min(A)),'unit_normal_tangent_max_dot':float(max(abs((no[ids]*ta[ids,:3]).sum(axis=1))))}
 # Independent true corrected fragment editable source can be reconstructed from the exact resulting actual body.
 if tier=='Near':
  local={int(i):j for j,i in enumerate(ids)}
  frag={'native_coordinates':'Godot x,y,z','central_corrected_positions':pos[ids].tolist(),'actual_final_normals':no[ids].tolist(),'actual_uv0':a['TEXCOORD_0'][0][ids].tolist(),'actual_final_tangent':ta[ids].tolist(),'actual_triangles':[[local[int(i)]for i in q]for q in f[ix]],'scope':'Exact central editable isolated component only; rest of existing source referenced by byte delta.'}
  (r/'source/actual-central-editable-component.json').write_text(json.dumps(frag,indent=2)+'\n')
out={'asset_id':'D-CURB-001','candidate':'R3 central mortar lip study only','scope':'Original actual archived stock mesh remains untouched; only candidate visual profile of z=-2.003..-1.997 central joint changes. No real curb construction, no collider or route change, no outer interface/other joints change. Near/Far share exact closed component topology.','actual_native':report,'original_source_custody':'libfile_a74b42a8ce9c819182c1f110b5b732a4 (existing original archived native stock source, no duplication)'}
(r/'production/R3-physical-register.json').write_text(json.dumps(out,indent=2)+'\n');print([(k,p['changed_bytes'],p['corrected_native_sha256'])for k,p in report.items()],flush=True)
