"""Shared native actual imported triangle membership and physical butt-face joint tests for both independent original tabletop storage-box candidates. Exact same native-coordinate and 0.1mm joint contact criterion from proven prior crate; no visual or integration claim."""
from pathlib import Path
import os,json,numpy as np,hashlib,collections
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';cfg0=json.load(open(P/'proof/authored-two-storage-box-source.json'));raw=Path(os.environ['BOX_ACTUAL_NATIVE_ARRAYS']).read_bytes();n0=json.loads(raw);receipt=json.load(open(P/'proof/actual-native-two-storage-boxes.json'));assert hashlib.sha256(raw).hexdigest()==receipt['actual_native_array_export_sha256']
def intersections(tri,axis,point):
 rem=[i for i in range(3)if i!=axis];q=tri[:,0,:];a=tri[:,1,:]-q;b=tri[:,2,:]-q
 au,av=a[:,rem[0]],a[:,rem[1]];bu,bv=b[:,rem[0]],b[:,rem[1]];du=point[0]-q[:,rem[0]];dv=point[1]-q[:,rem[1]]
 det=au*bv-bu*av;good=abs(det)>1e-14
 u=np.zeros(len(det));v=np.zeros(len(det));u[good]=(du[good]*bv[good]-bu[good]*dv[good])/det[good];v[good]=(au[good]*dv[good]-du[good]*av[good])/det[good]
 valid=good&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
 return (q[:,axis]+a[:,axis]*u+b[:,axis]*v)[valid]
all_results={}
for cfg in cfg0['assets']:
 asset_root=assets/'02'/cfg['asset_id']/'r1-storage-native-draft';native=n0[cfg['asset_id']]
 out={}
 for r in cfg['actual_source_meshes']:
  tier=r['lod'];p=asset_root/'production'/r['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  V=[];F=[];groups={};name=None
  for line in p.read_text().splitlines():
   if line.startswith('v '):V.append(list(map(float,line.split()[1:4])))
   elif line.startswith('# component: '):name=line[13:];groups[name]=[]
   elif line.startswith('f '):
    face=[int(x.split('/')[0])-1 for x in line.split()[1:]];F.append(face);groups[name].append(face)
  v=np.array(V);f=np.array(F);u,idx=np.unique(v,axis=0,return_inverse=True);nu=np.array(native[tier]['native_vertices']);nf=np.array(native[tier]['native_indices']);dist,nidx=cKDTree(u).query(nu);dback=cKDTree(nu).query(u)[0];assert dist.max()<.0000002 and dback.max()<.0000002
  signatures=collections.defaultdict(list)
  for j,face in enumerate(nidx[nf]):signatures[tuple(sorted(face))].append(j)
  membership0=collections.Counter(tuple(sorted(row))for row in idx[f]);membership1=collections.Counter(tuple(sorted(row))for row in nidx[nf]);assert membership0==membership1
  actual_groups={};group_reports={}
  for name,faces in groups.items():
   chosen=[]
   for face in faces:chosen.append(signatures[tuple(sorted(idx[np.array(face)]))].pop())
   tris=nu[nf[chosen]];actual_groups[name]=tris
   points=tris.reshape(-1,3);bmin,bmax=points.min(0),points.max(0);pred=np.array(r['actual_serialized_component_bounds'][name]);assert np.max(abs(np.array([bmin,bmax])-pred))<.0000002
   group_reports[name]={'actual_native_triangles':len(chosen),'actual_native_bounds_m':[bmin.tolist(),bmax.tolist()]}
  assert not any(signatures.values())
  join_rows=[];fails=[]
  for j in cfg['source_profile']['joins']:
   a,b=j['a'],j['b'];ax=int(j['expected_butt_axis']);rem=[q for q in range(3)if q!=ax]
   ta,tb=actual_groups[a],actual_groups[b];ba=np.array(group_reports[a]['actual_native_bounds_m']);bb=np.array(group_reports[b]['actual_native_bounds_m'])
   if ba[:,ax].mean()>bb[:,ax].mean():ta,tb=tb,ta;ba,bb=bb,ba;a,b=b,a
   low=np.maximum(ba[0,rem],bb[0,rem]);high=np.minimum(ba[1,rem],bb[1,rem]);extent=high-low;assert np.min(extent)>0,(tier,j,extent)
   local=[]
   for u0 in [.25,.5,.75]:
    for v0 in [.25,.5,.75]:
     pt=low+extent*np.array([u0,v0]);v0x=intersections(ta,ax,pt);v1x=intersections(tb,ax,pt)
     local.append({'fraction':[u0,v0],'actual_a_face':float(max(v0x))if len(v0x)else None,'actual_b_face':float(min(v1x))if len(v1x)else None,'actual_gap_mm':float((min(v1x)-max(v0x))*1000.)if len(v0x)and len(v1x)else None})
   actual=[r['actual_gap_mm']for r in local if r['actual_gap_mm']is not None];central=local[4]['actual_gap_mm'];valid=central is not None and abs(central)<=.1 and len(actual)>=5 and sum(abs(v)<=.1 for v in actual)>=5 and min(actual)>=-.1
   if not valid:fails.append(j)
   join_rows.append({'lower_axis_part':a,'upper_axis_part':b,'axis':ax,'actual_source_overlap_plane_span_m':extent.tolist(),'actual_native_samples':local,'actual_valid_contact_samples':sum(abs(v)<=.1 for v in actual),'actual_min_max_gap_mm':[min(actual),max(actual)]if actual else None,'center_gap_mm':central,'pass':bool(valid)})
  out[tier]={'source_triangles':len(f),'actual_native_triangles':len(nf),'exact_native_coordinate_triangle_multiset':membership0==membership1,'actual_native_to_serialized_source_max_vertex_distance_m':float(dist.max()),'actual_source_to_native_vertex_max_distance_m':float(dback.max()),'actual_native_component_groups':group_reports,'actual_component_group_count':len(group_reports),'actual_native_joint_count':len(join_rows),'actual_native_joint_failures':fails,'actual_native_butt_contacts':join_rows,'test_threshold_mm':.1,'required_joint_center_and_five_of_nine_actual_contact_samples':True}
 all_results[cfg['asset_id']]=out
report={'scope':'Two independent actual native source triangle memberships matched to exact serialized source boards and actual physical butt-face geometry contact tests; no whole visual/AAA/integration.','actual_native_array_export_sha256':hashlib.sha256(raw).hexdigest(),'assets':all_results}
(P/'proof/actual-native-board-joint-contacts.json').write_text(json.dumps(report,indent=2)+chr(10))
for a,data in all_results.items():print(a,[(t,x['actual_component_group_count'],x['actual_native_joint_count'],len(x['actual_native_joint_failures']),x['actual_native_to_serialized_source_max_vertex_distance_m'])for t,x in data.items()])
