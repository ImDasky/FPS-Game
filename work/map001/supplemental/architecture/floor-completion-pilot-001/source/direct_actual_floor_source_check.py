from pathlib import Path
import numpy as np,json,sys
P=Path(sys.argv[1]);d=json.loads(P.read_text());e=json.loads(Path(sys.argv[2]).read_text());out={};failed=[]
def intersect(tris,x,z):
 a=np.asarray(tris,float);orig=np.array([x,.03,z]);direction=np.array([0,-.05,0]);ev=a[:,1]-a[:,0];ew=a[:,2]-a[:,0];c=np.cross(np.broadcast_to(direction,ev.shape),ew);det=np.einsum('ij,ij->i',ev,c);valid=np.abs(det)>1e-13;inv=np.divide(1.,det,out=np.zeros_like(det),where=valid);p=orig-a[:,0];u=np.einsum('ij,ij->i',p,c)*inv;q=np.cross(p,ev);v=np.einsum('j,ij->i',direction,q)*inv;t=np.einsum('ij,ij->i',ew,q)*inv;valid&=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>=0)&(t<=1)
 return float(orig[1]+direction[1]*min(t[valid]))if valid.any()else None
for q in d['actual_selected_tread_triangle_queries']:
 k=f"{q['x']},{q['z']}";r={}
 for kind in ['actual_indexed_native_triangles_at_point_aabb','actual_native_mesh_get_faces_triangles_at_point_aabb']:
  tris=q[kind];h=intersect(tris,q['x'],q['z'])if tris else None
  r[kind]={'actual_direct_y':h,'actual_triangle_count':len(tris),'pass':h is not None and abs(h-.0018)<.0001}
  if not r[kind]['pass']:failed.append(k+kind)
 out[k]=r
# Source boundary mesh chain compare native indexed actual geometry; original 18 mesh bodies unchanged. <=0.01mm native indexed coincidence.
def xyz(k):return np.array([q['position']for q in e[k]],float)
edge={}
for k in ['Near','Far']:
 old=xyz(k);new=xyz('Collar');# Compare original selected perimeter position to new collar exact inner top. No extrapolation.
 err=np.linalg.norm(old[:,None,:]-new[None,:,:],axis=2).min(1)
 edge[k]={'samples':len(old),'max_error_m':float(err.max()),'p95_m':float(np.percentile(err,95)),'pass':bool(err.max()<1e-5)}
 if not edge[k]['pass']:failed.append(k+' source inner edge')
# Only top triangles, excluding vertical closed sides; actual decoded Godot source flips original OBJ V, phase U=X/2.26,V=Z/2.26.
phase=d['actual_distant_tile_top_native_indexed_vertices_and_uv'];pos=np.array([q['position']for q in phase]);uv=np.array([q['uv']for q in phase]);target=(pos[:,[0,2]]-.1525)/2.26;err=float(np.max(abs(uv-target)));phase_result={'actual_top_vertex_samples':len(pos),'max_native_uv_error':err,'pass':err<2e-5}
if not phase_result['pass']:failed.append('distant phase')
# Distant actual seam top four corners match shared distant collar actual decoded indexed positions, independently compare.
tile=xyz('DistantTile');collar=xyz('DistantCollar');q=np.linalg.norm(tile[:,None,:]-collar[None,:,:],axis=2).min(1);distant={'actual_samples':len(tile),'max_distance_m':float(q.max()),'pass':bool(q.max()<.00008)}
if not distant['pass']:failed.append('distant actual geometry seam')
Path(sys.argv[3]).write_text(json.dumps({'scope':'Separate actual decoded indexed source and Mesh.get_faces direct float64 geometry rays at original failed microtread sample points, exact real registered near/far border chains and distant actual UV/geometry phase. Does not supersede actual physics proxy miss or native tangent hold.','tread':out,'edge_chain':edge,'distant_source_phase':phase_result,'distant_source_seam':distant,'failed':failed},indent=2)+'\n');print('direct failed',len(failed),failed[:8],'edge',edge,'phase',phase_result,'distant',distant);sys.exit(bool(failed))
