"""Independent actual native deterministic source/vertex/UV correspondence, original closed physical raised letter cap mates and real source decorative body butt contact domains."""
from pathlib import Path
import os,json,hashlib,numpy as np,collections
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';cfg=json.load(open(D/'proof/authored-two-distinct-sign-source.json'));receipt=json.load(open(D/'proof/actual-native-merchant-sign-validation.json'));raw=Path(os.environ['SIGN_NATIVE_ARRAYS']).read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['native_arrays_sha256'];native=json.loads(raw);checks=[];reports={}
def rec(n,ok,obs):checks.append({'name':n,'pass':bool(ok),'observed':obs})
def intersects(tris,axis,pt):
 rem=[i for i in range(3)if i!=axis];q=tris[:,0,:];a=tris[:,1,:]-q;b=tris[:,2,:]-q
 au,av=a[:,rem[0]],a[:,rem[1]];bu,bv=b[:,rem[0]],b[:,rem[1]];du=pt[0]-q[:,rem[0]];dv=pt[1]-q[:,rem[1]];det=au*bv-bu*av;g=abs(det)>1e-14
 u=np.zeros(len(det));v=np.zeros(len(det));u[g]=(du[g]*bv[g]-bu[g]*dv[g])/det[g];v[g]=(au[g]*dv[g]-du[g]*av[g])/det[g]
 valid=g&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001);return (q[:,axis]+a[:,axis]*u+b[:,axis]*v)[valid]
def topo(points,f):
 edges=collections.defaultdict(list)
 for t in f:
  for a,b in zip(t,np.roll(t,-1)):edges[tuple(sorted((a,b)))].append(a<b)
 return len(edges),all(len(x)==2 and x[0]!=x[1]for x in edges.values()),len(points)-len(edges)+len(f)
for q in cfg['assets']:
 aid=q['asset_id'];p=q['source_profile'];root=assets/'02'/aid/'r1-native-draft'/'production/Map001/Props'/aid/'meshes';res={}
 for lod,r in q['tiers'].items():
  f=root/r['mesh_file'];b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];V=[];UV=[];F=[];groups={};part=None
  for line in b.decode().splitlines():
   if line.startswith('v '):V.append(list(map(float,line.split()[1:])))
   elif line.startswith('vt '):UV.append(list(map(float,line.split()[1:])))
   elif line.startswith('# component: '):part=line[13:];groups[part]=[]
   elif line.startswith('f '):a=[[int(x)-1 for x in c.split('/')]for c in line.split()[1:]];groups[part].append(len(F));F.append(a)
  V=np.array(V);UV=np.array(UV);F=np.array(F);vf=F[:,:,0];uvf=F[:,:,1];u,ix=np.unique(V,axis=0,return_inverse=True);N=native[aid][lod];nv=np.array(N['native_vertices']);ni=np.array(N['native_indices']);nu=np.array(N['native_uv']);dist,nearest=cKDTree(u).query(nv);back=cKDTree(nv).query(u)[0];pref=aid+'/'+lod
  rec(pref+' exact actual native source position correspondence',dist.max()<2e-7 and back.max()<2e-7,[float(dist.max()),float(back.max())])
  sf=ix[vf];nf=nearest[ni];sig=collections.defaultdict(list)
  for i,t in enumerate(sf):sig[tuple(sorted(t))].append(i)
  rem=[];matched={};mx=0.;bad=0
  for i,t in enumerate(nf):
   k=tuple(sorted(t));opts=sig[k];valid=[]
   for j in opts:
    uv0=UV[uvf[j]].copy();uv0[:,1]=1.-uv0[:,1];mapping={int(v):uv0[h]for h,v in enumerate(sf[j])};dd=max(float(np.max(abs(nu[ni[i,h]]-mapping[int(v)])))for h,v in enumerate(t))
    if dd<2e-7:valid.append((dd,j))
   if not valid:bad+=1;continue
   d,j=min(valid);mx=max(mx,d);opts.remove(j);matched[j]=i
  rec(pref+' actual exact source coordinate triangle multiset and per-corner native original guarded UV',bad==0 and not any(sig.values())and len(matched)==len(F),[len(matched),len(F),bad,mx]);assert bad==0 and len(matched)==len(F)
  tris={};part_rows={}
  for name,inds in groups.items():
   tri=nv[ni[[matched[k]for k in inds]]];tris[name]=tri;src=u[sf[inds]];aa,si=np.unique(src.reshape(-1,3),axis=0,return_inverse=True);_,actualidx=cKDTree(aa).query(tri.reshape(-1,3));se,sc,sE=topo(aa,si.reshape(-1,3));ne,nc,nE=topo(aa,actualidx.reshape(-1,3))
   row={'actual_native_triangles':len(tri),'actual_native_closed_edges':ne,'actual_closed_oriented_edges':nc,'actual_Euler':nE,'actual_native_bounds_m':[tri.reshape(-1,3).min(0).tolist(),tri.reshape(-1,3).max(0).tolist()]};part_rows[name]=row
   rec(pref+' actual native original closed physical component '+name,len(tri)==len(inds) and sc and nc and se==ne and sE==nE,[len(tri),se,ne,sE,nE])
  # Per-joint physical domain: contact along exact constant mating-plane faces when present,
  # otherwise actual overlapping projected local span (rigid splayed rail-to-panel).
  joints=[];failed=[]
  for j in p['joins']:
   aa,bb,axis=j['a'],j['b'],int(j['axis']);rem=[i for i in range(3)if i!=axis];ta,tb=tris[aa],tris[bb];ba=np.asarray(part_rows[aa]['actual_native_bounds_m']);bb0=np.asarray(part_rows[bb]['actual_native_bounds_m'])
   # Actual source front/back declared from original sloped panel side. The
   # entire panel mean z is not the local mating face at a lower rail height.
   side_domain=False
   if aid=='B-STREET_SIGN-007' and axis==2 and 'SlopedOriginalBoard'in (aa+bb) and 'CrossRail'in (aa+bb):
    board=aa if aa.startswith('SlopedOriginalBoard')else bb
    desired_lower=board if board.endswith('B')else (bb if aa==board else aa)
    swap=aa!=desired_lower;side_domain=True
   else:swap=ba[:,axis].mean()>bb0[:,axis].mean()
   if swap:aa,bb=bb,aa;ta,tb=tb,ta;ba,bb0=bb0,ba
   top=ba[1,axis];low0=bb0[0,axis];at=ta[np.max(abs(ta[:,:,axis]-top),axis=1)<2e-7];bt=tb[np.max(abs(tb[:,:,axis]-low0),axis=1)<2e-7]
   if len(at)and len(bt)and abs(top-low0)<2e-7:
    ca=at.reshape(-1,3);cb=bt.reshape(-1,3);low=np.maximum(ca.min(0)[rem],cb.min(0)[rem]);high=np.minimum(ca.max(0)[rem],cb.max(0)[rem]);domain='actual indexed opposing common constant mating-plane cap projected overlap'
   else:low=np.maximum(ba[0,rem],bb0[0,rem]);high=np.minimum(ba[1,rem],bb0[1,rem]);domain='actual declared source B/F local slope-side opposing mate face at sampled height (initial whole-board mean failure preserved)'if side_domain else 'actual source splayed local face projection, direct indexed ray intersection, no planar shortcut'
   ext=high-low;vals=[];neg=[]
   for x in [.25,.5,.75]:
    for y in [.25,.5,.75]:
     pt=low+ext*np.array([x,y]);h1=intersects(ta,axis,pt);h2=intersects(tb,axis,pt);moved=tb.copy();moved[:,:,axis]+=.003;w=intersects(moved,axis,pt)
     vals.append(float((h2.min()-h1.max())*1000)if len(h1)and len(h2)else None);neg.append(float((w.min()-h1.max())*1000)if len(h1)and len(w)else None)
   good=vals[4]is not None and abs(vals[4])<=.1 and sum(x is not None and abs(x)<=.1 for x in vals)>=5 and all(x is None or x>=-.1 for x in vals);wrong=neg[4]is not None and neg[4]>2.9
   if not good or not wrong:failed.append(j)
   rec(pref+' actual decorative structural mate '+aa+' / '+bb,good and wrong,{'actual_samples_mm':vals,'actual_shifted_negative_mm':neg,'actual_physical_domain':domain,'actual_span_m':ext.tolist()})
   joints.append({'parts':[aa,bb],'axis':axis,'actual_contact_domain':domain,'actual_samples_mm':vals,'actual_shifted_negative_mm':neg,'pass':good and wrong})
  # Actual original raised physical letters attach at independent glyph back caps.
  letters=[]
  for c in r['components']:
   if c.get('part')!='physical_word':continue
   name=c['component'];side=1 if name.endswith('SidePositive')else -1;axis=0 if p['mode']=='wall'else 2;rem=[i for i in range(3)if i!=axis]
   board=('IndependentEnamelFace'+('P'if side==1 else'N'))if p['mode']=='wall'else 'SlopedOriginalBoard'+('F'if side==1 else'B')
   source=tris[name];receiver=tris[board];rows=[];bad0=0
   for x in c['actual_glyph_back_cap_mating_samples_m']:
    pt=np.asarray(x)[rem];h=intersects(source,axis,pt);f0=intersects(receiver,axis,pt);moved=source.copy();moved[:,:,axis]+=side*.003;w=intersects(moved,axis,pt)
    if len(h)and len(f0)and len(w):
     lo=h.min()if side==1 else h.max();fe=f0.max()if side==1 else f0.min();wh=w.min()if side==1 else w.max();gap=side*(lo-fe)*1000;wrong=side*(wh-fe)*1000;ok=abs(gap)<=.1 and wrong>2.9
    else:gap=None;wrong=None;ok=False
    if not ok:bad0+=1
    rows.append({'source_back_cap_sample_m':x,'actual_native_mate_gap_mm':gap,'actual_wrong_away_gap_mm':wrong,'pass':ok})
   rec(pref+' actual independent physical glyph rear cap mates '+name,bad0==0 and len(rows)==c['actual_glyph_component_count'],[bad0,len(rows)]);letters.append({'source_word':name,'physical_source_board':board,'actual_source_glyph_count':c['actual_glyph_component_count'],'actual_native_mate_samples':rows,'pass':bad0==0})
  res[lod]={'source_native_position_max_m':float(max(dist.max(),back.max())),'source_native_uv_max_error':float(mx),'actual_native_component_count':len(part_rows),'actual_components':part_rows,'actual_structural_joint_results':joints,'actual_structural_joint_failures':failed,'actual_physical_letter_mates':letters}
 reports[aid]=res
out={'scope':'Actual native original source component geometry/UV identity, real decorative structural source mates and actual raised text rear-cap contacts with actual independent shifted source negatives. No traffic installation/engineering, optical/game/AAA claim.','actual_native_arrays_sha256':hashlib.sha256(raw).hexdigest(),'checks_total':len(checks),'checks_failed':sum(not x['pass']for x in checks),'checks':checks,'assets':reports}
(D/'proof/actual-independent-native-sign-mates.json').write_text(json.dumps(out,indent=2,default=lambda x:x.item() if isinstance(x,np.generic)else str(x))+'\n');print('independent actual',out['checks_total'],out['checks_failed'],[(a,[(t,len(v['actual_structural_joint_failures']),sum(not x['pass']for x in v['actual_physical_letter_mates']))for t,v in r.items()])for a,r in reports.items()])
