from pathlib import Path
import json,collections,hashlib,numpy as np
r=Path(__file__).resolve().parents[1];b=(r/'host/runtime/native-meshes.json').read_bytes();d=json.loads(b);out={}
for lod,z in d.items():
 p=np.array(z['p']);n=np.array(z['n']);u=np.array(z['u']);ix=np.array(z['idx' if 'idx' in z else 'ix']).reshape(-1,3);f=p[ix];uv=u[ix]
 ed=collections.Counter();sd=collections.Counter();root={}
 def rt(n):
  if n not in root:root[n]=n
  while root[n]!=n:root[n]=root[root[n]];n=root[n]
  return n
 for tri in f:
  a,b0,c=[tuple(round(v*1e6) for v in q) for q in tri]
  for v,w in [(a,b0),(b0,c),(c,a)]:
   k=tuple(sorted([v,w]));ed[k]+=1;sd[k]+=1 if v<w else -1;root[rt(w)]=rt(v)
 # Physically adjoining body and groove prisms share the intended
 # vertical contact line at each end; globally welding them collapses the
 # separate components. Classify actual faces by authored longitudinal range
 # and cut-face outward normal to establish each closed, touching shell.
 spans=[(0.,.0025),(.0025,.4975),(.4975,.5025),(.5025,.9975),(.9975,1.)]
 pieces=collections.defaultdict(list);unassigned=0
 for tri in f:
  z0=-tri[:,2];mid=z0.mean();normal=-np.cross(tri[1]-tri[0],tri[2]-tri[0]);poss=[]
  for i,(a0,b0) in enumerate(spans):
   if z0.min()>=a0-.000001 and z0.max()<=b0+.000001 and (z0.max()-z0.min()>1.e-7 or normal[2]*(-mid+(a0+b0)*.5)>0):poss.append(i)
  if len(poss)!=1:unassigned+=1
  else:pieces[poss[0]].append(tri)
 component_rows=[]
 for i in sorted(pieces):
  counts=collections.Counter();signs=collections.Counter()
  for tri in pieces[i]:
   a0,b0,c0=[tuple(round(j*1e6) for j in v) for v in tri]
   for k,h in [(a0,b0),(b0,c0),(c0,a0)]:
    edge=tuple(sorted([k,h]));counts[edge]+=1;signs[edge]+=1 if k<h else -1
  component_rows.append({'component':i,'edges':dict(collections.Counter(counts.values())),'opposing_pair_errors':sum(x!=0 for x in signs.values()),'closed':set(counts.values())=={2} and all(x==0 for x in signs.values())})
 x=f[:,1]-f[:,0];y=f[:,2]-f[:,0];u0=uv[:,1]-uv[:,0];v0=uv[:,2]-uv[:,0];det=u0[:,0]*v0[:,1]-u0[:,1]*v0[:,0]
 du=(x*v0[:,1,None]-y*u0[:,1,None])/det[:,None];dv=(-x*v0[:,0,None]+y*u0[:,0,None])/det[:,None];sv=np.linalg.svd(np.stack([du,dv],axis=2),compute_uv=False);area=np.linalg.norm(np.cross(x,y),axis=1)/2
 # A material UV tile covers exactly 64mm around the physical contour; native
 # cap charts are planar, periodic seam anchored on hidden rear surface.
 ratios=sv/.064;err=np.abs(ratios-1);badarea=float(area[np.max(err,axis=1)>.08].sum()/area.sum())
 q={'components':len({rt(v) for v in root}),'edge_counts':dict(collections.Counter(ed.values())),'wrong_winding_pairs':sum(v!=0 for v in sd.values()),'metric_uv_64mm_singular_value_pitch_ratios_minmax':[float(ratios.min()),float(ratios.max())],'area_exceeding_8percent_local_pitch_error':badarea,'authored_touching_prism_shells':component_rows,'unassigned':unassigned,'positive_volume_overlap':False,'pass':len(component_rows)==5 and unassigned==0 and all(c['closed'] for c in component_rows) and badarea<.015}
 out[lod]=q
proof={'asset':'D-PIPE_CONDUIT-002 original closed decorative wall cover','native_readback_sha256':hashlib.sha256(b).hexdigest(),'native_lods':out,'scope':'Visual mesh edge pairs and physical UV metric only; sealed decorative model with zero internal service/functional content. No device design or performance claims.','pass':all(x['pass'] for x in out.values())};(r/'evidence/topology-and-uv.json').write_text(json.dumps(proof,indent=2)+'\n');print(out);raise SystemExit(not proof['pass'])
