"""Independent actual original/R3/R4 GLB triangle and byte comparison, retaining exact external ports and original native collider reference."""
from pathlib import Path
import sys,json,hashlib,ast,math,struct,numpy as np,base64,itertools
r,stock,prior,g=map(lambda p:Path(p).resolve(),sys.argv[1:5]);sha=lambda b:hashlib.sha256(b).hexdigest();h=g/'tests/prove_glenwick_actual_source.py';assert sha(h.read_bytes())=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(h.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(h),'exec'))
reg=json.loads((r/'production/R4-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());N=0;fails=[];out={};S={};T3={};T4={};tiers=['Near','Far']
def ck(ok,label,val=None):
 global N
 N+=1
 if not ok:fails.append([label,val])
for tier in tiers:
 p=stock/('D-CURB-001-'+tier+'.glb');q=prior/'production'/('D-CURB-001-R3Candidate-'+tier+'.glb');z=r/'production'/('D-CURB-001-R4InteriorCandidate-'+tier+'.glb');a=p.read_bytes();b3=q.read_bytes();b=z.read_bytes();j=reg['actual_native'][tier];assert sha(a)==j['original_stock_sha256'] and sha(b3)==j['exact_R3_input_sha256'] and sha(b)==j['R4_corrected_native_sha256']
 d=json.loads((r/'source'/('CurbLipR4-'+tier+'.from-R3.byte-delta.json')).read_text());tmp=bytearray(b3)
 for offset,enc in d['runs']:
  v=base64.b64decode(enc);tmp[offset:offset+len(v)]=v
 ck(bytes(tmp)==b,tier+' exact incremental R4 byte delta reproduces actual native')
 size=struct.unpack_from('<I',a,12)[0];J=json.loads(a[20:20+size]);hdr=size+28;pr=J['meshes'][0]['primitives'][1];allowed=set();ids=np.concatenate([np.asarray(x['isolated_actual_vertex_ids'],int)for x in j['new_target_joints'].values()])
 for k in ['POSITION','NORMAL','TANGENT']:
  ak=J['accessors'][pr['attributes'][k]];bk=J['bufferViews'][ak['bufferView']];start=hdr+bk.get('byteOffset',0)+ak.get('byteOffset',0);stride={'VEC3':12,'VEC4':16}[ak['type']]
  for i in ids:allowed.update(range(start+int(i)*stride,start+(int(i)+1)*stride))
 dif=set(i for i,(x,y)in enumerate(zip(b3,b))if x!=y);ck(len(dif)==872 and dif<=allowed and a[:hdr]==b[:hdr],tier+' exactly 872 R4 incremental data bytes, no original metadata/transform change')
 orig=list(read(p).values())[0];previous=list(read(q).values())[0];new=list(read(z).values())[0]
 for k in orig[0][0]:ck(np.array_equal(orig[0][0][k],new[0][0][k]),tier+' original stone all native attributes byte equivalent '+k)
 ck(np.array_equal(orig[0][1],new[0][1]),tier+' original stone native topology exact')
 ov,oldf=orig[1];rv,rf=previous[1];nv,nf=new[1];v=nv['POSITION'];rest=np.setdiff1d(np.arange(len(v)),ids);ck(np.array_equal(nf,oldf)and np.array_equal(nf,rf),tier+' original entire mortar topology exact')
 ck(np.array_equal(nv['TEXCOORD_0'],ov['TEXCOORD_0']),tier+' original UV0 entire role exact')
 for k in nv:ck(np.array_equal(nv[k][rest],rv[k][rest]),tier+' preserved R3 central and external half joint every original attribute '+k)
 S[tier]=tri(orig);T3[tier]=tri(previous);T4[tier]=tri(new);o=top(S[tier]);r3=top(T3[tier]);n=top(T4[tier]);per={}
 for zz in [-1.,-2.,-3.]:
  idx=np.flatnonzero(np.all(abs(v[nf][:,:,2]-zz)<.006,axis=1));ck(len(idx)==24,tier+' original selected interior joint exact 24 triangles');tv=v[nf[idx]].astype(float);A=np.linalg.norm(np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]),axis=1);ck(min(A)>1e-10,tier+' actual corrected triangle area positive')
  _,wix=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);ff=wix[nf[idx]];E=np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[0,2]]]),axis=1);_,ct=np.unique(E,axis=0,return_counts=True);ck(np.all(ct==2),tier+' actual corrected closed welded manifold')
  ii=np.unique(nf[idx]);no=nv['NORMAL'][ii];ta=nv['TANGENT'][ii];ck(np.isfinite(no).all() and np.isfinite(ta).all() and max(abs(np.linalg.norm(no,axis=1)-1))<2e-6 and max(abs((no*ta[:,:3]).sum(axis=1)))<2e-6,tier+' actual corrected valid normals and tangent')
  g0=[];g3=[];g4=[];gain=[];hits=[]
  for x in np.unique(np.concatenate([np.linspace(.0002,.029,33),np.linspace(.03,.1998,29),[.001,.006,.007,.015,.027]])):
   base=o((float(x),zz-.005));ck(base is not None,tier+' actual surrounding original stone')
   for dz in [-.0028,-.0015,0.,.0015,.0028]:
    h0=o((float(x),zz+dz));h3=r3((float(x),zz+dz));h4=n((float(x),zz+dz));ck(all(v is not None for v in [h0,h3,h4]),tier+' actual original/R3/R4 projected solid support')
    if any(v is None for v in [h0,h3,h4]):continue
    g0.append((base-h0)*1000);g3.append((base-h3)*1000);g4.append((base-h4)*1000);gain.append((h4-h3)*1000)
    ck(.0055<=base-h4<=.0105,tier+' real corrected narrow mortar recess of existing exact stone profile',[zz,float(x),base,h4])
    ck(h4>=h3-.000001,tier+' no regression over retained R3')
    hh=ray(tv,(float(x),.14,zz+dz),(0,-1,0),.4);hits.append(len(hh));ck(len(hh)==2,tier+' real closed corrected interior component two hits')
  lip=(.0002,zz);base=o((.0002,zz-.005));h0=o(lip);h3=r3(lip);h4=n(lip)
  ck(abs(h4-.061)<.00002,tier+' actual corrected lip front profile',[zz,h4])
  if zz==-2.:ck(np.all(np.asarray(gain)==0),tier+' exact retained R3 center unchanged');ck(abs(h3-.061)<.00002,tier+' exact R3 already corrected negative control')
  else:ck(h0==h3==0 and h4>.060,tier+' genuine old original and R3 wrong source front lip zero vs new physical return')
  per[str(zz)]={'actual_direct_samples':len(g4),'old_original_recess_mm_minmax':[float(min(g0)),float(max(g0))],'previous_R3_recess_mm_minmax':[float(min(g3)),float(max(g3))],'R4_recess_mm_minmax':[float(min(g4)),float(max(g4))],'gain_vs_R3_mm_minmax':[float(min(gain)),float(max(gain))],'front_visual_top_mm_original_R3_R4':[h0*1000,h3*1000,h4*1000],'adjacent_original_stone_mm':base*1000,'direct_closed_two_hit_rays':hits.count(2)}
 # Original exact terminal half-joints stay entirely untouched. They contain genuine original recessed source, not open accidental gaps.
 port={}
 for zz,inside in [(0.,-.005),(-4.,-3.995)]:
  oldv=o((.0002,zz));newv=n((.0002,zz));base=o((.0002,inside));ck(oldv==newv==0,tier+' external half-joint source lip preserved exactly')
  pre=S[tier];rt=stock/('D-ROAD-001-'+tier+'.glb');wt=stock/('D-SIDEWALK-001-'+tier+'.glb')
  for p0 in [rt,wt]:assert sha(p0.read_bytes())==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][p0.name]['sha256']
  road=top(tri(list(read(rt).values())[0]));walk=top(tri(list(read(wt).values())[0]));n0=0
  for x in np.linspace(.0002,.1998,47):
   for dz in [0.,-.0002 if zz==0 else .0002,-.0014 if zz==0 else .0014]:
    h0=o((float(x),zz+dz));h3=r3((float(x),zz+dz));h4=n((float(x),zz+dz));ok=h0 is not None and h0==h3==h4;ck(ok,tier+' exact external port original source grade and nonmissing support',[zz,float(x),dz,h0,h3,h4]);n0+=int(ok)
  for dz in [0.,-.0002 if zz==0 else .0002,-.0014 if zz==0 else .0014]:
   q0=road((7.9998,zz+dz));q1=walk((.2002,zz+dz));face=ray(T4[tier],(-.02,q0,zz+dz),(1,0,0),.25);ck(q0 is not None and q1 is not None and len(face)>0,tier+' actual port side face preserved at exact original road/sidewalk receiver')
  port[str(zz)]={'old_and_new_visual_front_mm':float(newv*1000),'adjacent_original_stone_mm':float(base*1000),'unchanged_actual_port_support_samples':n0,'scope':'original external half joint intentionally unchanged; no correction without separately coordinated neighbor port revision'}
 out[tier]={'interior_joint_proofs':per,'external_port_diagnosis_and_preservation':port}
# Actual paired stock module external interface, every mixed LOD pairing. Existing exact placements meet; unresolved lip mismatch still present on both sides and not hidden.
pairs=[]
for t,u in itertools.product(tiers,repeat=2):
 n=top(T4[t]);old=top(S[u]);err=[];missing=0
 for x in np.linspace(.0002,.1998,81):
  # z=0 current terminal mates adjacent original z=-4, and z=-4 current mates adjacent original z=0.
  for nearz,neighborz in [(0.,-4.),(-4.,0.)]:
   a,b=n((float(x),nearz)),old((float(x),neighborz));ok=a is not None and b is not None;ck(ok,'actual external candidate/original mixed LOD exact terminal plane');missing+=int(not ok)
   if ok:
    err.append(abs(a-b)*1000);ck(abs(a-b)<.00003,'actual external candidate/original no new grade discontinuity',[t,u,nearz,float(x),a,b])
 pairs.append({'candidate':t,'original_neighbor':u,'matched_exact_terminal_points':len(err),'missing':missing,'max_profile_difference_mm':float(max(err))})
# Independent R4 candidate Near/Far same profile at all newly corrected and preserved center + ports.
cross=0
for zz in [-3.0028,-3.,-2.9972,-2.,-1.0028,-1.,-.9972,0.,-4.]:
 n=top(T4['Near']);f=top(T4['Far'])
 for x in np.linspace(.0002,.1998,53):
  a,b=n((float(x),zz)),f((float(x),zz));ck(a is not None and b is not None and abs(a-b)<.00003,'actual mixed LOD corrected/retained profile');cross=max(cross,abs(a-b)*1000)
report={'status':'PASS'if not fails else'REVISION_REQUIRED','actual_checks':N,'actual_tiers':out,'actual_external_original_mixed_tier_pairing':pairs,'actual_cross_lod_max_mm':cross,'failures':fails,'scope':'Independent exact existing original/R3 and R4 physical source. New interior -1/-3 only, R3 center and both original external half-joint ports retained unchanged. Visual/collider discrepancy at external ports remains documented. No game GPU/performance or real infrastructure design.'}
(r/'evidence/actual-r4-source-proof.json').write_text(json.dumps(report,indent=2)+'\n');print('DIRECT',N,'failures',len(fails),fails[:8],flush=True);print(out,pairs,cross,flush=True);sys.exit(bool(fails))
