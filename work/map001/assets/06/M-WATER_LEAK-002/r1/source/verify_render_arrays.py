"""Verify the actual Godot native drawn OBJ triangles/UVs with double-precision independent rays, not author_surface's chart; no BVH proxy assumptions."""
from pathlib import Path
import numpy as np, json,sys
r=Path(__file__).resolve().parents[1];raw=json.loads(Path(sys.argv[1]).read_text());j=json.loads((r/'source/registered-surface.json').read_text());V=np.array(j['verts']);F=np.array(j['indices']).reshape(-1,3);S=np.array([t[1:] for t in raw]);faces=np.array([t[0]for t in raw]);T=S[:,:,:3];Tuv=S[:,:,3:5];A=T[:,0];E1=T[:,1]-A;E2=T[:,2]-A;N=np.cross(E1,E2);N/=np.linalg.norm(N,axis=1)[:,None]
orig=np.array(j['origin']);pt=V[F,:3].mean(axis=1)+orig;norm=V[F,3:6].mean(axis=1);norm/=np.linalg.norm(norm,axis=1)[:,None];us=V[F,6:8].mean(axis=1)
f,q=V[:,8:10].T;cx=.13*np.sin(5.3*f-.4);cw=.21+.09*np.exp(-((f-.6)/.12)**2);H=.00008+.00011*(1-q*q)**2+.00021*np.maximum(0,1-((q-cx)/cw)**2)**1.55
gaps=[];de=[];ue=[];wrong=[];hit=[];neg=[];worst=[]
for i,(p,n,u) in enumerate(zip(pt,norm,us)):
 den=N@n;s=np.divide(np.einsum('ij,ij->i',N,A-p),den,out=np.ones(len(den))*1e6,where=np.abs(den)>.01);pp=p[None,:]+s[:,None]*n
 z=pp-A;flat=np.einsum('ij,ij->i',np.cross(E1,E2),N)
 bu=np.einsum('ij,ij->i',np.cross(z,E2),N)/flat;bv=np.einsum('ij,ij->i',np.cross(E1,z),N)/flat;bw=1-bu-bv
 mask=(bu>=-2e-6)&(bv>=-2e-6)&(bw>=-2e-6)&(abs(s)<.00025)&(den<-.7)
 jj=np.flatnonzero(mask)
 if not len(jj):wrong.append(i);continue
 z0=jj[np.argmin(abs(s[jj]))]; dx=abs(s[z0]);uv=bw[z0]*Tuv[z0,0]+bu[z0]*Tuv[z0,1]+bv[z0]*Tuv[z0,2];du=np.linalg.norm(uv-u)
 # At true shared boundary positions either adjacent face can own one pixel sample. Count ambiguity; never substitute a noncontaining UV face.
 if du>.0001 and len(jj)>1:
  mm=[]
  for k in jj:
   ov=bw[k]*Tuv[k,0]+bu[k]*Tuv[k,1]+bv[k]*Tuv[k,2];mm.append(np.linalg.norm(ov-u))
  if min(mm)<du:du=min(mm);z0=jj[np.argmin(mm)];dx=abs(s[z0])
 gh=H[F[i]].mean()-s[z0];gaps.append(gh);de.append(dx);ue.append(du);hit.append(int(faces[z0]));neg.append(gh+.002>.0005 and gh-.002<0)
 if du>.0001 or dx>.00001:worst.append([int(i),int(faces[z0]),dx,du])
out={'asset':'M-WATER_LEAK-002 R1','method':'Compare 2784 native surface receiver contacts: unquantized ray/triangle tests on the vertex/UV arrays Godot actually draws after importing original OBJ. Independent from the authoring chart and from its simplified picking proxy.','all_source_film_triangles':len(F),'native_faces_tested':len(faces),'native_faces_hit':len(set(hit)),'resolved_native_contacts':len(de),'missing':[*map(int,wrong)],'native_render_max_fit_error_m':max(de,default=0),'native_render_max_uv_error':max(ue,default=0),'native_render_centroid_film_gap_m':[min(gaps,default=0),max(gaps,default=0)],'native_render_max_uv_l2_in_texels_at_2048':max(ue,default=0)*2048,'registered_cases_both_2mm_negative_controls_rejected':int(np.sum(neg)),'largest_outliers':worst[:12],'remarks':'Imported actually drawn mesh, not a native GPU frame. The stress control with default compression is separate from this test of the shipping receiver .obj.import settings.'}
out['gate_pass']=bool(not wrong and len(de)==len(F) and max(de)<.000008 and max(ue)<.00012 and min(gaps)>.00007 and max(gaps)<.00043 and all(neg))
(r/'evidence/exact-receiver-render-array.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));sys.exit(0 if out['gate_pass'] else 2)
