"""Preauthor exact visual ground-contact poses on the retained original Henshaw source mesh.
This is entirely offline decorative curve registration; no wind model or runtime physics."""
from pathlib import Path
import hashlib,json,sys,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve()
B=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(B['verts'].tolist(),B['faces'].tolist(),all_triangles=True)
S=json.loads((r/'production/scrap_source_geometry.json').read_text());V=np.asarray(S['vertices_m']);F=np.asarray(S['closed_faces']);samples=np.concatenate([V,V[F].mean(1)],0)
def ground(x,z):
 p,no,i,d=tree.ray_cast(Vector([float(x),1.0,float(z)]),Vector([0,-1,0]),2.)
 assert p is not None,(x,z)
 return float(p.y)
def norm(v):return v/np.linalg.norm(v)
def pose(t):
 e=t*t*(3-2*t)
 x=4.68+.70*e;z=-5.98+.10*e+.025*np.sin(2*np.pi*t)*np.sin(np.pi*t)
 # Local ground alignment from the actual original physical source surface, not a dynamic model.
 d=.065;gx=np.mean([ground(x+d,z+s)-ground(x-d,z+s)for s in [-.025,0,.025]])/(2*d);gz=np.mean([ground(x+s,z+d)-ground(x+s,z-d)for s in [-.025,0,.025]])/(2*d)
 n=norm(np.array([-np.clip(gx,-.30,.30),1.,-np.clip(gz,-.30,.30)]))
 yaw=-.37+.68*e+.23*np.sin(2*np.pi*t)*np.sin(np.pi*t);right=np.array([np.cos(yaw),0.,np.sin(yaw)]);right=norm(right-n*np.dot(right,n));forward=norm(np.cross(right,n));basis=np.stack([right,n,forward],1)
 # Small artist-authored flap/roll over pre-registered source, not simulation.
 R=np.array(Matrix.Rotation(.035*np.sin(4*np.pi*t),3,'X')@Matrix.Rotation(.028*np.sin(3*np.pi*t+.3),3,'Z'))
 basis=basis@R
 p=samples@basis.T;h=np.asarray([ground(x+a,z+c) for a,b,c in p])
 y=float(np.max(h-p[:,1]));lift=.0032+.0060*(np.sin(3*np.pi*t)**2)*np.sin(np.pi*t)
 return {'phase':t,'xz':[float(x),float(z)],'basis_columns':basis.T.tolist(),'actual_visual_bound_y_m':y,'visual_ground_y_minmax_m':[float(h.min()),float(h.max())],'actual_visual_support_samples':len(h),'authored_clearance_m':float(lift)}
poses=[pose(i/64.)for i in range(65)]
out={'asset':'M-WINDBLOWN_LITTER-002','scope':'Offline visual-only art pose registration against actual retained original Henshaw world-space geometry. Source visual mesh ray heights and real local triangulated sheet footprint; native physical floor registration follows. No physical wind model or runtime collider.','actual_original_source_opaque_sha256':hashlib.sha256((inp/'actual-opaque-ray-mesh.npz').read_bytes()).hexdigest(),'actual_original_source_geometry_path':'retained Quaymere Henshaw actual opaque source','pose_count':len(poses),'actual_visual_ground_samples':sum(a['actual_visual_support_samples']for a in poses),'poses':poses}
(r/'source/visual_pose_seeds.json').write_text(json.dumps(out,separators=(',',':'))+'\n');print('actual visual registration',len(poses),out['actual_visual_ground_samples'],min(a['actual_visual_bound_y_m']for a in poses),max(a['actual_visual_bound_y_m']for a in poses))
