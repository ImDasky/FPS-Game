"""Separate R5 paired visual half-joint correction from exact preserved R4. Both external terminal halves receive identical profile, only paired candidate usage, no unilateral original port modification. Original interior and native collision remain untouched. No real infrastructure design."""
from pathlib import Path
import sys,hashlib,json,struct,numpy as np,base64
stock,r3,r4,r=map(lambda p:Path(p).resolve(),sys.argv[1:5]);sha=lambda b:hashlib.sha256(b).hexdigest()
R3REG='6159755906bce53f46cee04c690ef8da5289f7d6bb1f3e063a0cdbcdcdbcd9c2'
R3DELTA={'Near':'ce83a276846aa64db4e88d143cdab43afba72d60c7dc093ada5f6c193adea8b5','Far':'760080bc6914ff5a802a20e70c61dcc49b864e8bc6bdd8338a88371adfbf71c5'}
p=r3/'production/R3-physical-register.json';assert sha(p.read_bytes())==R3REG;reg=json.loads(p.read_text())
pairs=[((0.,0.),(0.,.059)),((.007,0.),(.001,.069)),((.007,.069),(.006,.080)),((.029,.093),(.027,.093))]
R4REG='ffa1b42ac4d4039180752350777ae837c3fa1d4f146b96c78244a75677e7c516';R4DELTA={'Near':'5b915144da04252bd7314aabec436c146b8b23a7bc02551da425531fe5611c9f','Far':'e73ed6af644d2aa49b9f30d136a12f09f382a2baa29b54c7ce23dc576870a4e5'}
p4=r4/'production/R4-physical-register.json';assert sha(p4.read_bytes())==R4REG;reg4=json.loads(p4.read_text())
TARG={0.:list(range(72,96)),-4.:list(range(96,120))}
reports={};frag={}
for tier in ['Near','Far']:
 # Existing exact R3 prior source reconstructed solely from authorized original stock + prior preserved small delta.
 old=stock/('D-CURB-001-'+tier+'.glb');orig=old.read_bytes();q=r3/'source'/('CurbLipR3-'+tier+'.byte-delta.json');assert sha(q.read_bytes())==R3DELTA[tier];d=json.loads(q.read_text());assert sha(orig)==d['original_sha256'];z=bytearray(orig)
 for off,enc in d['runs']:
  v=base64.b64decode(enc);z[off:off+len(v)]=v
 raw=bytes(z);assert sha(raw)==d['corrected_sha256']==reg['actual_native'][tier]['corrected_native_sha256'];p3=r3/'production'/('D-CURB-001-R3Candidate-'+tier+'.glb')
 if p3.exists():assert p3.read_bytes()==raw
 p4=r4/'source'/('CurbLipR4-'+tier+'.from-R3.byte-delta.json');assert sha(p4.read_bytes())==R4DELTA[tier];d4=json.loads(p4.read_text());assert sha(raw)==d4['exact_R3_input_sha256'];r4z=bytearray(raw)
 for off4,enc4 in d4['runs']:
  v4=base64.b64decode(enc4);r4z[off4:off4+len(v4)]=v4
 raw=bytes(r4z);assert sha(raw)==d4['R4_corrected_native_sha256']==reg4['actual_native'][tier]['R4_corrected_native_sha256'];f4=r4/'production'/('D-CURB-001-R4InteriorCandidate-'+tier+'.glb')
 if f4.exists():assert f4.read_bytes()==raw
 js=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+js]);off=js+28;b=bytearray(raw);prim=j['meshes'][0]['primitives'][1]
 def acc(i,body=raw):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert v.get('byteStride')is None and v['buffer']==0;dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  start=off+v.get('byteOffset',0)+a.get('byteOffset',0);ar=np.frombuffer(body,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*dim,start).reshape(-1,dim);return ar.copy(),start
 a={k:acc(v)for k,v in prim['attributes'].items()};pos=a['POSITION'][0].copy();f=acc(prim['indices'])[0].reshape(-1,3).astype(int);T=pos[f];no=a['NORMAL'][0].copy();ta=a['TANGENT'][0].copy();allids=[];jr={}
 for zz,expected in TARG.items():
  ix=np.flatnonzero(np.all(abs(T[:,:,2]-zz)<.006,axis=1));ids=np.unique(f[ix]);assert ix.tolist()==expected and len(ids)==(42 if zz==0. else 44) and set(ids).isdisjoint(set(np.delete(f,ix,axis=0).ravel()));allids.extend(ids.tolist())
  mapped=[]
  for old2,new2 in pairs:
   idx=ids[np.all(np.abs(pos[ids,:2]-np.asarray(old2))<2e-7,axis=1)];assert len(idx)>0;pos[idx,:2]=new2;mapped.append({'old_x_y':list(old2),'new_x_y':list(new2),'actual_vertex_copies':len(idx),'actual_indices':idx.tolist()})
  t=pos[f[ix]].astype(float);ed1=t[:,1]-t[:,0];ed2=t[:,2]-t[:,0];cross=np.cross(ed1,ed2);A=np.linalg.norm(cross,axis=1);assert min(A)>1e-10
  _,widx=np.unique(np.rint(pos[ids]*1e6).astype(np.int64),axis=0,return_inverse=True);dmap=dict(zip(ids.tolist(),widx.tolist()));w=np.asarray([[dmap[q]for q in k]for k in f[ix]]);assert len(np.unique(w))==14;e=np.sort(np.vstack([w[:,[0,1]],w[:,[1,2]],w[:,[0,2]]]),axis=1);_,cnt=np.unique(e,axis=0,return_counts=True);assert np.all(cnt==2)
  uv=a['TEXCOORD_0'][0][f[ix]].astype(float);x=uv[:,1]-uv[:,0];y=uv[:,2]-uv[:,0];det=x[:,0]*y[:,1]-x[:,1]*y[:,0];assert min(abs(det))>1e-10
  tangent=(ed1*y[:,1,None]-ed2*x[:,1,None])/det[:,None];bit=(ed2*x[:,0,None]-ed1*y[:,0,None])/det[:,None];N=np.zeros((len(pos),3),float);U=N.copy();V=N.copy()
  for k,tr in enumerate(f[ix]):
   for q in tr:N[q]+=cross[k];U[q]+=tangent[k]*A[k];V[q]+=bit[k]*A[k]
  for q in ids:
   n=N[q]/np.linalg.norm(N[q]);u=U[q]-n*np.dot(U[q],n);u=u/np.linalg.norm(u);sign=-1. if np.dot(np.cross(n,u),V[q])<0 else 1.;no[q]=n;ta[q,:3]=u;ta[q,3]=sign
  assert max(abs(np.linalg.norm(no[ids],axis=1)-1))<2e-6 and max(abs((no[ids]*ta[ids,:3]).sum(axis=1)))<2e-6
  jr[str(zz)]={'actual_triangle_ids':ix.tolist(),'isolated_actual_vertex_ids':ids.tolist(),'actual_mapped_profile':mapped,'central_closed_welded_verts':14,'triangles':24,'minimum_triangle_double_area':float(min(A))}
  if tier=='Near':
   local={int(i):j for j,i in enumerate(ids)};frag[str(zz)]={'native_coordinates':'Godot x,y,z','actual_positions':pos[ids].tolist(),'actual_final_normals':no[ids].tolist(),'actual_uv0':a['TEXCOORD_0'][0][ids].tolist(),'actual_final_tangent':ta[ids].tolist(),'actual_triangles':[[local[int(i)]for i in q]for q in f[ix]],'scope':'Exact isolated newly corrected external half-joint component only. Paired same profile required; all R4 interiors retained by original source/delta pins.'}
 ids=np.asarray(sorted(allids),int);assert len(ids)==86 and len(set(allids))==86
 for key,vv in [('POSITION',pos),('NORMAL',no),('TANGENT',ta)]:
  oldv,start=a[key];other=np.setdiff1d(np.arange(len(pos)),ids);assert np.array_equal(vv[other],oldv[other]);b[start:start+oldv.nbytes]=vv.astype('<f4',copy=False).tobytes()
 result=bytes(b);diff=[i for i,(x,y)in enumerate(zip(raw,result))if x!=y];assert len(result)==len(raw)and raw[:off]==result[:off]and len(diff)>0
 runs=[];start=diff[0];last=start
 for k in diff[1:]:
  if k==last+1:last=k
  else:runs.append([start,base64.b64encode(result[start:last+1]).decode()]);start=last=k
 runs.append([start,base64.b64encode(result[start:last+1]).decode()])
 patch={'original_stock_sha256':sha(orig),'exact_R4_input_sha256':sha(raw),'R4_existing_delta_file_sha256':R4DELTA[tier],'R5_corrected_native_sha256':sha(result),'original_and_corrected_bytes':len(raw),'changed_bytes_vs_R4':len(diff),'runs':runs}
 z=bytearray(raw)
 for start,data in runs:
  v=base64.b64decode(data);z[start:start+len(v)]=v
 assert bytes(z)==result
 (r/'source'/('CurbLipR5-'+tier+'.from-R4.byte-delta.json')).write_text(json.dumps(patch,indent=2)+'\n');(r/'production'/('D-CURB-001-R5PairedCandidate-'+tier+'.glb')).write_bytes(result)
 reports[tier]={'original_stock_sha256':sha(orig),'exact_R4_input_sha256':sha(raw),'R5_corrected_native_sha256':sha(result),'bytes':len(raw),'changed_bytes_vs_R4':len(diff),'changed_bytes_vs_original':sum(x!=y for x,y in zip(orig,result)),'new_paired_external_halves':jr,'all_R4_interior_and_nonport_original_bytes_exact':True,'all_original_indices_and_uv_exact':True}
(r/'source/actual-new-paired-port-editable-components.json').write_text(json.dumps(frag,indent=2)+'\n')
out={'asset_id':'D-CURB-001','candidate':'R5 paired external half-joint visual-only study; R4 interior preserved','original_source_custody':'libfile_a74b42a8ce9c819182c1f110b5b732a4','existing_R3_custody':'libfile_2177cf0152ec819196601f48cafbb38f','existing_R4_custody':'libfile_3b73d0d107d88191b6c99a16a8679626','existing_R3_register_sha256':R3REG,'existing_R3_exact_delta_sha256':R3DELTA,'existing_R4_register_sha256':R4REG,'existing_R4_exact_delta_sha256':R4DELTA,'actual_native':reports,'scope':'Both externally mated half-joint visual components corrected with identical profile, R4 interior unchanged. Paired version required; no unilateral original port replacement. Original collider/controller and placement unchanged; no real engineering.'}
(r/'production/R5-physical-register.json').write_text(json.dumps(out,indent=2)+'\n');print([(k,v['changed_bytes_vs_R4'],v['changed_bytes_vs_original'],v['R5_corrected_native_sha256'])for k,v in reports.items()],flush=True)
