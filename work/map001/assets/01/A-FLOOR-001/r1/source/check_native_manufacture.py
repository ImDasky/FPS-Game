"""Independent actual Godot runtime-array manufacturing audit: reconstruct closed components by matched world
positions, not authored IDs; check native UV/geometry and seating. Input comes from the cold native instance.
Also test visual 4.5m LOD accuracy at 391x25 physical matched source positions and a deliberately levitated floor."""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
r,root,report=map(Path,sys.argv[1:4]);auth=json.loads((r/'native/rowan_authored_fingers.json').read_text());boards=auth['staves'];result={};fields={}
for tier in ('Near','Far'):
 get=lambda nm,typ,dim:np.fromfile(root/(tier+'.'+nm),typ).reshape((-1,dim))
 v=get('xyz','<f4',3).astype('f8');t=get('indices','<i4',3);n=get('norm','<f4',3);uv=get('uv0','<f4',2);uv2=get('uv2','<f4',2)
 # Godot clockwise face winding; convert to outward by swapping its last two corners.
 arr=v[t];cross=np.cross(arr[:,2]-arr[:,0],arr[:,1]-arr[:,0]);lens=np.linalg.norm(cross,axis=1);unit=cross/np.maximum(lens[:,None],1e-15);tri_avg=arr.mean(axis=1)
 iq,inv=np.unique(np.rint(v*1e7).astype(np.int64),axis=0,return_inverse=True);ix=inv[t];E=np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]);E.sort(axis=1)
 unique,c=np.unique(E,axis=0,return_counts=True);parents=list(range(len(iq)))
 def rootidx(x):
  while x!=parents[x]:parents[x]=parents[parents[x]];x=parents[x]
  return x
 for a,b in unique:
  i=rootidx(a);j=rootidx(b)
  if i!=j:parents[i]=j
 groups=np.array([rootidx(k) for k in range(len(iq))]);comp=groups[ix[:,0]];ids=np.unique(comp);centers={};measure=[];hashes={}
 for k in ('xyz','norm','indices','uv0','uv2'):hashes[k]=hashlib.sha256((root/(tier+'.'+k)).read_bytes()).hexdigest()
 for id in ids:
  allowed=np.where(comp==id)[0];part=arr[allowed];vmin=part.min((0,1));vmax=part.max((0,1));vv=float(np.sum(np.einsum('ij,ij->i',part[:,0]-part[0,0],cross[allowed]))/6.)
  measure.append([*vmin,*vmax,vv]);centers[(round(.5*(vmin[0]+vmax[0]),4),round(.5*(vmin[2]+vmax[2]),4))]=allowed
 M=np.array(measure);up=(unit[:,1]>.82);down=(unit[:,1]<-.95)
 # Query true interior surface from triangle barycentrics, for lined uniform contact and exact comparison across both LODs.
 vals=[];xy={};pctl=np.percentile(M[:,6],[0,50,100])
 for b in boards:
  box=np.array(b['sawn_bounds_mm'])*.001;c0=np.array(b['square_xz_mm'])*.001;cx=.5*(box[0]+box[1]);cz=.5*(box[2]+box[3])
  transform=lambda s,t:c0+(np.array([.5-t,s]) if b['clockwise_quarter_turn'] else np.array([s,t]))
  field=transform(cx,cz);key=tuple(np.round(field,4));g=centers.get(key)
  if g is None:
   ls=list(centers);key=min(ls,key=lambda k:sum((np.array(k)-field)**2));assert np.linalg.norm(np.array(key)-field)<.00011;g=centers[key]
  g=g[up[g]];tri=arr[g];A=tri[:,0][:,[0,2]];B=tri[:,1][:,[0,2]];C=tri[:,2][:,[0,2]]
  d1=B-A;d2=C-A;det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]
  for iz in (.08,.25,.5,.75,.92):
   for ix0 in (.15,.35,.5,.65,.85):
    pt=transform((1-ix0)*box[0]+ix0*box[1],(1-iz)*box[2]+iz*box[3]);D=pt-A
    w=(D[:,0]*d2[:,1]-D[:,1]*d2[:,0])/det;q=(d1[:,0]*D[:,1]-d1[:,1]*D[:,0])/det;on=np.where((w>=-1e-6)&(q>=-1e-6)&(w+q<=1.000001))[0]
    assert len(on)>0,(tier,b['id'],ix0,iz);s0=on[0];h=(1-w[s0]-q[s0])*tri[s0,0,1]+w[s0]*tri[s0,1,1]+q[s0]*tri[s0,2,1];vals.append(h)
 a=np.array(vals);fields[tier]=a
 uarea=np.abs((uv[t][:,1,0]-uv[t][:,0,0])*(uv[t][:,2,1]-uv[t][:,0,1])-(uv[t][:,1,1]-uv[t][:,0,1])*(uv[t][:,2,0]-uv[t][:,0,0]));larea=np.abs((uv2[t][:,1,0]-uv2[t][:,0,0])*(uv2[t][:,2,1]-uv2[t][:,0,1])-(uv2[t][:,1,1]-uv2[t][:,0,1])*(uv2[t][:,2,0]-uv2[t][:,0,0]))
 result[tier]={'actual_runtime_hashes':hashes,'triangles':len(t),'positive_closed_physical_components':len(ids),'source_expected_individuals':len(boards),'unpaired_or_overused_position_edges':int((c!=2).sum()),'true_bearing_surface_all_minimums_mm':[float(M[:,1].min()*1000),float(M[:,1].max()*1000)],'material_volume_m3_total_minimum_part_m3':[float(M[:,6].sum()),float(M[:,6].min())],'component_volume_m3_percentiles':pctl.tolist(),'final_compiled_smallest_geometry_mm2':float(lens.min()*5e5),'primary_uvw_positive_areas':int((uarea>1e-12).sum()),'secondary_uvw_positive_areas':int((larea>1e-11).sum()),'registered_top_footprint_probes':len(a),'actual_top_vs_smooth_proxy_mm_P0_1_50_99_100':(np.percentile(a,[0,1,50,99,100])*1000).tolist(),'detached_6mm_wrong_float_probes_outside_one_mm':int((np.abs(a+.006)>.001).sum()),'clear_native_exterior_half_joint_range_mm':(np.array([M[:,0].min(),2-M[:,3].max(),M[:,2].min(),2-M[:,5].max()])*1000).tolist(),'pass':len(ids)==len(boards) and (c==2).all() and np.all(M[:,6]>0) and np.max(abs(M[:,1]+.014))<1e-7 and len(vals)==len(boards)*25 and np.max(abs(a))<.001 and np.all(a+.006>.001) and np.all(uarea>1e-12) and np.all(larea>1e-11)}
d=(fields['Near']-fields['Far'])*1000;ok=bool(all(q['pass'] for q in result.values()) and abs(d).max()<=1.2)
report.write_text(json.dumps({'asset':'A-FLOOR-001 Rowan R1','source':'actual emitted native physical arrays; no screen or GPU/performance assertion','tiers':result,'corresponding_LOD_height_error_mm_P50_95_99_max':np.percentile(abs(d),[50,95,99,100]).tolist(),'pass':ok},default=lambda x:x.item(),indent=2)+'\n');print('ROWAN source actual',[(tier,q['positive_closed_physical_components'],q['unpaired_or_overused_position_edges'],q['registered_top_footprint_probes'],q['triangles']) for tier,q in result.items()],ok)
