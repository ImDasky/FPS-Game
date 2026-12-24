"""Independently read serialized native OBJs. Verify formed part all-edge incidence, orientation,
UV area, signed winding, and nonadjacent self-intersections. Between designed joints may overlap."""
from pathlib import Path
from collections import defaultdict
from mathutils.bvhtree import BVHTree
import numpy as np,json,hashlib
base=Path(__file__).resolve().parents[1];report={};lod={};allok=True
for p in sorted((base/'project/Map001/Props/C-BOOK_MAGAZINE-001/meshes').glob('*.obj')):
 vs=[];uv=[];ns=[];groups={};group=None
 for l in p.read_text().splitlines():
  if l.startswith('v '):vs.append(list(map(float,l.split()[1:])))
  elif l.startswith('vt '):uv.append(list(map(float,l.split()[1:])))
  elif l.startswith('vn '):ns.append(list(map(float,l.split()[1:])))
  elif l.startswith('# part '):group=l[7:];groups[group]=[]
  elif l.startswith('f '):groups[group].append([tuple(int(n)-1 for n in s.split('/')) for s in l.split()[1:]])
 v=np.asarray(vs)*1000.;uv=np.asarray(uv);ns=np.asarray(ns);cases={};L=[];trees={}
 for name,corners in groups.items():
  inds=np.asarray(corners);f,tu,ti=inds[:,:,0],inds[:,:,1],inds[:,:,2];L.extend(f.tolist());e=defaultdict(list)
  for i,face in enumerate(f):
   for a,b in zip(face,np.roll(face,-1)):e[min(a,b),max(a,b)].append((i,a<b))
  bad_edges=sum(1 for use in e.values() if len(use)!=2 or use[0][1]==use[1][1])
  cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(cross,axis=1);solid=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
  fn=cross/area[:,None];dot=np.einsum('ij,ikj->ik',fn,ns[ti])
  at=uv[tu[:,1]]-uv[tu[:,0]];bt=uv[tu[:,2]]-uv[tu[:,0]];ua=abs(at[:,0]*bt[:,1]-at[:,1]*bt[:,0])
  tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  trees[name]=tree
  pairs={(min(i,j),max(i,j)) for i,j in tree.overlap(tree) if i!=j and set(f[i]).isdisjoint(f[j])}
  status=bad_edges==0 and not pairs and area.min()>1e-5 and ua.min()>1e-13 and solid>0 and np.min(dot)>.7
  allok=allok and status;cases[name]={'triangles':len(f),'bad_edges':bad_edges,'nonadjacent_self_intersections':len(pairs),'min_face_area_mm2':float(area.min()/2),'min_uv_double_area':float(ua.min()),'min_shading_normal_dot':float(dot.min()),'positive_solid_volume_cc':float(solid/1000),'test':bool(status)}
 pairs={k:len(trees['sewn_marker_tape'].overlap(tr)) for k,tr in trees.items() if k!='sewn_marker_tape'}
 allok=allok and not any(pairs.values())
 report[p.stem]={'tape_contact_triangle_crossings':pairs,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'closed_parts':sum(c['bad_edges']==0 for c in cases.values()),'total_parts':len(cases),'cases':cases}
 combined=BVHTree.FromPolygons(v.tolist(),L,all_triangles=True);lod[p.stem.split('_')[-1]]=(v,np.asarray(L),combined)
dist={}
for fr,to in [('Near','Far'),('Far','Near')]:
 v,f,t=lod[fr];target=lod[to][2];points=np.vstack([v,v[f].mean(axis=1)]);d=np.array([target.find_nearest(tuple(s))[3] for s in points]);dist[fr+'_to_'+to]={'samples':len(d),'median_mm':float(np.median(d)),'p95_mm':float(np.percentile(d,95)),'max_sample_mm':float(d.max())}
report['all_tests_pass']=bool(allok);report['LOD_pair_sampled_same_envelope']=dist;report['scope']='Distinct designed component joints may intersect; no self-crossing within any formed solid. Vertex and triangle-centre sampled LOD distances are not a global mathematical bound.'
p=base/'proof/reopened-geometry.json';p.write_text(json.dumps(report,indent=2)+'\n');print('all_tests_pass',allok,'failed',[(n,t) for n,a in report.items() if isinstance(a,dict) and 'cases' in a for t,res in a['cases'].items() if not res['test']],dist)
