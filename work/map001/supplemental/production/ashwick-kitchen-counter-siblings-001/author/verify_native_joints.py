"""Independent actual native serialized triangle membership and butt joints across two original material roles, both LODs; same existing 0.1mm joint test, no optical/AAA claim."""
from pathlib import Path
import os,json,numpy as np,hashlib,collections
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';configs=json.load(open(P/'proof/authored-two-source-siblings.json'))['assets'];receipt=json.load(open(P/'proof/actual-native-counter-family-validation.json'));raw=Path(os.environ['COUNTER_ARRAYS']).read_bytes();native_all=json.loads(raw);assert hashlib.sha256(raw).hexdigest()==receipt['native_arrays_sha256']
def intersections(tri,axis,point):
 rem=[i for i in range(3)if i!=axis];q=tri[:,0,:];a=tri[:,1,:]-q;b=tri[:,2,:]-q
 au,av=a[:,rem[0]],a[:,rem[1]];bu,bv=b[:,rem[0]],b[:,rem[1]];du=point[0]-q[:,rem[0]];dv=point[1]-q[:,rem[1]]
 det=au*bv-bu*av;good=abs(det)>1e-14
 u=np.zeros(len(det));v=np.zeros(len(det));u[good]=(du[good]*bv[good]-bu[good]*dv[good])/det[good];v[good]=(au[good]*dv[good]-du[good]*av[good])/det[good]
 valid=good&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
 return (q[:,axis]+a[:,axis]*u+b[:,axis]*v)[valid]
all_results={}
for cfg in configs:
 aid=cfg['asset_id'];native=native_all[aid];asset_root=assets/'02'/aid/'r1-counter-native-draft'
 out={}
 for tier in ['Near','Far']:
  actual_groups={};group_reports={};sources=[]
  for r in cfg['actual_source_meshes']:
   if r['lod']!=tier:continue
   role=r['role'];p=asset_root/'production'/r['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
   V=[];F=[];groups={};name=None
   for line in p.read_text().splitlines():
    if line.startswith('v '):V.append(list(map(float,line.split()[1:4])))
    elif line.startswith('# component: '):name=line[13:];groups[name]=[]
    elif line.startswith('f '):f=[int(x.split('/')[0])-1 for x in line.split()[1:]];F.append(f);groups[name].append(f)
   v=np.array(V);f=np.array(F);u,idx=np.unique(v,axis=0,return_inverse=True);nu=np.array(native[tier][role]['native_vertices']);nf=np.array(native[tier][role]['native_indices']);dist,nidx=cKDTree(u).query(nu);dback=cKDTree(nu).query(u)[0];assert dist.max()<.0000002 and dback.max()<.0000002
   signatures=collections.defaultdict(list)
   for i,t in enumerate(nidx[nf]):signatures[tuple(sorted(t))].append(i)
   c0=collections.Counter(tuple(sorted(row))for row in idx[f]);c1=collections.Counter(tuple(sorted(row))for row in nidx[nf]);assert c0==c1
   for name,faces in groups.items():
    chosen=[]
    for face in faces:chosen.append(signatures[tuple(sorted(idx[np.array(face)]))].pop())
    tris=nu[nf[chosen]];actual_groups[name]=tris;pts=tris.reshape(-1,3);bounds=np.array([pts.min(0),pts.max(0)])
    assert name not in group_reports and np.max(abs(bounds-np.array(r['actual_serialized_component_bounds'][name])))<.0000002
    group_reports[name]={'role':role,'actual_native_triangles':len(chosen),'actual_native_bounds_m':bounds.tolist()}
   assert not any(signatures.values());sources.append({'role':role,'source_triangles':len(f),'native_triangles':len(nf),'exact_native_triangle_multiset':True,'native_to_source_max_m':float(dist.max()),'source_to_native_max_m':float(dback.max())})
  joint_rows=[];fails=[];negative=[]
  for j in cfg['source_profile']['joins']:
   a,b,axis=j['a'],j['b'],int(j['expected_butt_axis']);rem=[q for q in range(3)if q!=axis];ta,tb=actual_groups[a],actual_groups[b];ba=np.array(group_reports[a]['actual_native_bounds_m']);bb=np.array(group_reports[b]['actual_native_bounds_m'])
   if ba[:,axis].mean()>bb[:,axis].mean():ta,tb=tb,ta;ba,bb=bb,ba;a,b=b,a
   low=np.maximum(ba[0,rem],bb[0,rem]);high=np.minimum(ba[1,rem],bb[1,rem]);extent=high-low;assert np.min(extent)>0,(tier,j,extent)
   vals=[];wrong=[]
   for f0 in [.25,.5,.75]:
    for f1 in [.25,.5,.75]:
     pt=low+extent*np.array([f0,f1]);v0=intersections(ta,axis,pt);v1=intersections(tb,axis,pt);vv=None if len(v0)==0 or len(v1)==0 else float((min(v1)-max(v0))*1000);vals.append(vv)
     moved=tb.copy();moved[:,:,axis]+=.003;wr=intersections(moved,axis,pt);wrong.append(float((min(wr)-max(v0))*1000)if len(wr)and len(v0)else None)
   actual=[q for q in vals if q is not None];center=vals[4];valid=center is not None and abs(center)<=.1 and len(actual)>=5 and sum(abs(v)<=.1 for v in actual)>=5 and min(actual)>=-.1
   control_ok=wrong[4]is not None and wrong[4]>2.9
   if not valid or not control_ok:fails.append(j)
   joint_rows.append({'parts':[a,b],'axis':axis,'actual_contact_samples_mm':vals,'actual_overlap_span_m':extent.tolist(),'actual_center_gap_mm':center,'pass':bool(valid),'actual_shifted_positive_gap_wrong_samples_mm':wrong,'negative_control_pass':control_ok})
  out[tier]={'sources':sources,'actual_component_count':len(group_reports),'actual_component_groups':group_reports,'joint_count':len(joint_rows),'joint_failures':fails,'actual_joint_rows':joint_rows,'threshold_mm':.1}
 all_results[aid]=out
report={'scope':'Actual imported native triangle membership/physical butt joints across two independent original static counter siblings, both source material roles and LODs. No optical, performance, game or integration claim.','native_arrays_sha256':hashlib.sha256(raw).hexdigest(),'assets':all_results}
(P/'proof/actual-native-counter-family-joints.json').write_text(json.dumps(report,indent=2)+'\n')
for aid,tier_rows in all_results.items():print(aid,[(t,r['actual_component_count'],r['joint_count'],r['joint_failures'])for t,r in tier_rows.items()])
