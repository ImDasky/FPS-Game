"""Independent source proof of both actually matched original mortar half-ports; exact R4 interior data retained, R5 paired only, old version mismatch negative."""
from pathlib import Path
import sys,json,hashlib,ast,math,struct,numpy as np,base64,itertools
r,stock,prior,g=map(lambda p:Path(p).resolve(),sys.argv[1:5]);sha=lambda b:hashlib.sha256(b).hexdigest();h=g/'tests/prove_glenwick_actual_source.py';assert sha(h.read_bytes())=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(h.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(h),'exec'))
reg=json.loads((r/'production/R5-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());N=0;falls=[];out={};S={};T4={};T5={};T5m={};T4m={};profiles={};tiers=['Near','Far']
def ck(ok,label,val=None):
 global N
 N+=1
 if not ok:falls.append([label,val])
def top_face(t,x,z):
 pts=t[:,:,[0,2]];a=pts[:,1]-pts[:,0];b=pts[:,2]-pts[:,0];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];mask=abs(d)>1e-12;t,pts,a,b,d=t[mask],pts[mask],a[mask],b[mask],d[mask]
 q=np.asarray([x,z])-pts[:,0];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/d;v=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/d;ok=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
 if not np.any(ok):return None,None
 h=t[:,0,1]+(t[:,1,1]-t[:,0,1])*u+(t[:,2,1]-t[:,0,1])*v;idx=np.flatnonzero(ok)[np.argmax(h[ok])];n=np.cross(t[idx,1]-t[idx,0],t[idx,2]-t[idx,0]);n=n/np.linalg.norm(n);return float(h[idx]),n
for tier in tiers:
 p=stock/('D-CURB-001-'+tier+'.glb');q=prior/'production'/('D-CURB-001-R4InteriorCandidate-'+tier+'.glb');z=r/'production'/('D-CURB-001-R5PairedCandidate-'+tier+'.glb');a=p.read_bytes();b4=q.read_bytes();b=z.read_bytes();j=reg['actual_native'][tier];assert sha(a)==j['original_stock_sha256'] and sha(b4)==j['exact_R4_input_sha256'] and sha(b)==j['R5_corrected_native_sha256']
 d=json.loads((r/'source'/('CurbLipR5-'+tier+'.from-R4.byte-delta.json')).read_text());tmp=bytearray(b4)
 for offset,enc in d['runs']:
  v=base64.b64decode(enc);tmp[offset:offset+len(v)]=v
 ck(bytes(tmp)==b,tier+' exact incremental R5 byte delta reconstitutes native')
 size=struct.unpack_from('<I',a,12)[0];J=json.loads(a[20:20+size]);hdr=size+28;pr=J['meshes'][0]['primitives'][1];allowed=set();ids=np.concatenate([np.asarray(x['isolated_actual_vertex_ids'],int)for x in j['new_paired_external_halves'].values()])
 for k in ['POSITION','NORMAL','TANGENT']:
  ak=J['accessors'][pr['attributes'][k]];bk=J['bufferViews'][ak['bufferView']];start=hdr+bk.get('byteOffset',0)+ak.get('byteOffset',0);stride={'VEC3':12,'VEC4':16}[ak['type']]
  for i in ids:allowed.update(range(start+int(i)*stride,start+(int(i)+1)*stride))
 dif=set(i for i,(x,y)in enumerate(zip(b4,b))if x!=y);ck(len(dif)==907 and dif<=allowed and a[:hdr]==b[:hdr],tier+' only 907 exact source bytes per R4 visual half-joint attributes, metadata/transform untouched')
 orig=list(read(p).values())[0];previous=list(read(q).values())[0];new=list(read(z).values())[0]
 for k in orig[0][0]:ck(np.array_equal(orig[0][0][k],new[0][0][k]),tier+' all original stone source data exact '+k)
 ck(np.array_equal(orig[0][1],new[0][1]),tier+' original stone topology exact')
 ov,oldf=orig[1];rv,rf=previous[1];nv,nf=new[1];v=nv['POSITION'];rest=np.setdiff1d(np.arange(len(v)),ids);ck(np.array_equal(nf,oldf)and np.array_equal(nf,rf),tier+' entire original mortar triangle indices exact')
 ck(np.array_equal(nv['TEXCOORD_0'],ov['TEXCOORD_0']),tier+' exact original UV0 retained in both mate halves and entire mortar')
 for k in nv:ck(np.array_equal(nv[k][rest],rv[k][rest]),tier+' all original and R4 interior attributes preserved '+k)
 S[tier]=tri(orig);T4[tier]=tri(previous);T5[tier]=tri(new);T5m[tier]=tri([new[1]]);T4m[tier]=tri([previous[1]]);o=top(S[tier]);r4=top(T4[tier]);n=top(T5[tier]);oldprofiles=[];newprofiles=[];per={}
 for zz,inside in [(0.,-.005),(-4.,-3.995)]:
  idx=np.flatnonzero(np.all(abs(v[nf][:,:,2]-zz)<.006,axis=1));ck(len(idx)==24,tier+' exact physical external original half-joint topology');ii=np.unique(nf[idx]);tv=v[nf[idx]].astype(float)
  A=np.linalg.norm(np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]),axis=1);ck(min(A)>1e-10,tier+' actual corrected half-joint triangles positive area')
  pp,wix=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);ff=wix[nf[idx]];E=np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[0,2]]]),axis=1);_,ct=np.unique(E,axis=0,return_counts=True);ck(np.all(ct==2)and len(np.unique(ff))==14,tier+' actual corrected closed half-joint manifold')
  no=nv['NORMAL'][ii];ta=nv['TANGENT'][ii];ck(np.isfinite(no).all() and np.isfinite(ta).all() and max(abs(np.linalg.norm(no,axis=1)-1))<2e-6 and max(abs((no*ta[:,:3]).sum(axis=1)))<2e-6,tier+' actual corrected port unit normals/tangent')
  v0=rv['POSITION'][ii];v1=nv['POSITION'][ii]
  op=sorted({tuple(q)for q in np.rint(v0[abs(v0[:,2]-zz)<1e-6,:2]*1e6).astype(np.int64)})
  np1=sorted({tuple(q)for q in np.rint(v1[abs(v1[:,2]-zz)<1e-6,:2]*1e6).astype(np.int64)})
  ck(len(op)==len(np1)==7,tier+' exact original and corrected terminal profile seven physical points');oldprofiles.append(op);newprofiles.append(np1)
  g0=[];g5=[];hits=[]
  for x in np.unique(np.concatenate([np.linspace(.0002,.029,33),np.linspace(.030,.1998,29),[.001,.006,.007,.015,.027]])):
   base=o((float(x),inside));ck(base is not None,tier+' exact surrounding original stone profile')
   for dz in [.0002,.0015,.0028]:
    z0=zz-dz if zz==0 else zz+dz;h0=r4((float(x),z0));h5=n((float(x),z0));ck(h0 is not None and h5 is not None,tier+' actual old and new port solid')
    if h0 is None or h5 is None:continue
    g0.append((base-h0)*1000);g5.append((base-h5)*1000);ck(.0055<=base-h5<=.0105,tier+' actual corrected recessed terminal profile',[zz,float(x),base,h5]);ck(h5>=h0-.000001,tier+' no visual undercut regression')
    hit=ray(tv,(float(x),.14,z0),(0,-1,0),.4);hits.append(len(hit));ck(len(hit)==2,tier+' actual corrected closed half-joint two hit ray')
  old0=r4((.0002,zz));new0=n((.0002,zz));ck(old0==0 and abs(new0-.061)<.00002,tier+' genuine old unilateral-front defect and corrected actual x lip',[zz,old0,new0])
  per[str(zz)]={'before_R4_lip_mm':old0*1000,'after_R5_lip_mm':new0*1000,'actual_before_recess_range_mm':[float(min(g0)),float(max(g0))],'actual_after_recess_range_mm':[float(min(g5)),float(max(g5))],'actual_component_ray_samples':len(hits),'actual_two_hit_count':hits.count(2),'exact_original_terminal_xy_points_um':op,'exact_corrected_terminal_xy_points_um':np1}
 ck(oldprofiles[0]==oldprofiles[1] and newprofiles[0]==newprofiles[1],tier+' exact original and exact corrected port partner profiles match pointwise')
 profiles[tier]=newprofiles
 # R4 already corrected interior actual top data are identical byte-for-byte; sample all three additionally.
 exact=0
 for zz in [-1.,-2.,-3.]:
  for dz in [-.0028,0,.0028]:
   for x in np.linspace(.0002,.1998,31):
    a0=r4((float(x),zz+dz));a1=n((float(x),zz+dz));ok=a0 is not None and a0==a1;ck(ok,tier+' exact actual unchanged R4 interior geometry')
    exact+=int(ok)
 out[tier]={'paired_half_joint_proofs':per,'R4_interior_exact_points':exact}
# Exactly same physical corrected cross-section both terminal halves and all tiers. Direct actual mixed LOD paired use across either orientation. Old-to-R5 is deliberately rejected: actual source mismatch proves it is NOT compatible as a unilateral visual change.
pair=[]
for t,u in itertools.product(tiers,repeat=2):
 ck(profiles[t][0]==profiles[u][1],t+'/'+u+' actual physical terminal seven points exact')
 A=top(T5[t]);B=top(T5[u]);O=top(T4[u]);errs=[];cross=[];norms=[];negative=[];side_face_count=0;null=0
 for near,far in [(0.,-4.),(-4.,0.)]:
  for x in np.unique(np.concatenate([np.linspace(.0002,.1998,81),[.001,.006,.007,.015,.027]])):
   a,b=A((float(x),near)),B((float(x),far));ok=a is not None and b is not None;ck(ok,'actual paired mixed LOD both exact terminal planes');null+=int(not ok)
   if not ok:continue
   errs.append(abs(a-b)*1000);ck(abs(a-b)<.00003,'actual matched port profile no new discontinuity',[t,u,near,float(x),a,b])
   # In both neighboring half joints top contact one epsilon inside the 3mm half.
   za=near-.0002 if near==0 else near+.0002;zb=far-.0002 if far==0 else far+.0002
   ha,na=top_face(T5m[t],float(x),za);hb,nb=top_face(T5m[u],float(x),zb);ck(ha is not None and hb is not None,'actual paired near-terminal physical top faces')
   if ha is not None and hb is not None:
    cross.append(abs(ha-hb)*1000);norms.append(float(1-np.dot(na,nb)));ck(abs(ha-hb)<.00003,'actual paired source contact inside both halves');ck(1-float(np.dot(na,nb))<.00001,'actual paired mortar geometric shading normals match')
   old=O((float(x),far));ck(old is not None,'actual previous uncorrected neighbor negative source');negative.append(abs(a-old)*1000)
  for dz in [0.,.0002,.0014]:
   z0=near-dz if near==0 else near+dz;hits=ray(T5[t],(-.02,0,z0),(1,0,0),.25);ck(len(hits)>0,'actual paired original road-height front face present');side_face_count+=int(len(hits)>0)
 # Actual mismatched-version at exact front point: reject old partner paired with new R5 correction, not a claim backward-compatible.
 old=O((.0002,-4.));new=A((.0002,0.));ck(old==0 and new>.060 and abs(new-old)>.060,'actual unilateral old-R4 vs corrected R5 port negative rejects')
 pair.append({'candidate_tier':t,'paired_candidate_neighbor_tier':u,'actual_exact_port_pairs':len(errs),'missing':null,'exact_terminal_delta_mm_max':float(max(errs)),'actual_near_terminal_pairs':len(cross),'actual_near_terminal_delta_mm_max':float(max(cross)),'max_one_minus_actual_paired_normal_dot':float(max(norms)),'physical_front_road_face_rays':side_face_count,'wrong_unilateral_R4_partner_profile_delta_mm_max':float(max(negative)),'wrong_unilateral_front_at_x0002_mm':float(abs(new-old)*1000)})
# Verify exact original mortar shared world-coordinate material (actual engine reference) so the matched geometry uses same material coordinates at a seam; native resource check separate.
mat=stock/'MAT_URB_Curb_Joint.tres';mp=dep['actual_exact_stock_native_resource_pins'][mat.name];assert sha(mat.read_bytes())==mp['sha256'];s=mat.read_text();ck('uv1_triplanar = true'in s and 'uv1_world_triplanar = true'in s and 'uv1_scale = Vector3(0.7142857,0.7142857,0.7142857)'in s,'actual unchanged original shared mortar world-coordinate material')
report={'status':'PASS'if not falls else'REVISION_REQUIRED','actual_checks':N,'actual_tiers':out,'actual_paired_external_modes':pair,'exact_existing_material_resource_sha256':sha(mat.read_bytes()),'scope':'Both original identical half-joint profiles corrected in matched pair only; old R4 wrong partner explicitly rejected. Exact original and R4 interior, stock materials/world coordinates, collision/scene placement unchanged. No real infrastructure or GPU/perf claim.','failures':falls}
(r/'evidence/actual-r5-paired-source-proof.json').write_text(json.dumps(report,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x)+'\n');print('DIRECT',N,'failures',len(falls),falls[:8],flush=True);print(pair,out,flush=True);sys.exit(bool(falls))
