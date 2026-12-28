"""Choose a rest pose supported by the actual closed near asset rather than merely lowering an arbitrary pose.
Convex support faces are from the original authored shell; the decorative game object remains inert and has no runtime body.
"""
import math,numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
def center_mass(v,f):
 f=np.asarray(f);a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];w=np.einsum('ij,ij->i',a,np.cross(b,c));return (((a+b+c)/4)*w[:,None]).sum(0)/w.sum()
def seat(v,f):
 center=center_mass(v,f);h=ConvexHull(v);down=np.array([0.,-1.,0.]);best=None
 for ki,(ind,eq) in enumerate(zip(h.simplices,h.equations)):
  n=eq[:3];d=eq[3];cos=float(np.dot(n,down))
  if cos<-.99999:continue
  pt=center-(n@center+d)*n;a,b,c=v[ind];basis=np.column_stack((b-a,c-a));uv=np.linalg.lstsq(basis,pt-a,rcond=None)[0];bary=np.array([1-uv.sum(),*uv])
  if np.min(bary)<-1e-7:continue
  surf=v[np.abs(v@n+d)<.000035];t1=(b-a)/np.linalg.norm(b-a);t2=np.cross(n,t1);uv2=(surf-pt)@np.column_stack((t1,t2));hh=ConvexHull(uv2);edge_dist=-np.max(hh.equations[:,2]);key=cos+.09*min(.004,edge_dist)/.004
  if best is None or key>best[0]:best=key,n.copy(),cos,edge_dist
 if best is None:raise ValueError('No verified gravitationally stable orientation for this shell')
 _,n,cos,clear=best;c=np.cross(n,down);s=np.linalg.norm(c);rot=Rotation.from_rotvec(c/s*math.acos(np.clip(cos,-1,1))).as_matrix() if s>1e-12 else np.eye(3)
 A=(v-center)@rot.T+center;A[:,1]-=A[:,1].min();contact=A[A[:,1]<.00012][:,[0,2]];hh=ConvexHull(contact);com=center_mass(A,f);margin=-np.max(hh.equations[:,:2]@com[[0,2]]+hh.equations[:,2]);return rot,center,{'tilt_correction_deg':math.degrees(math.acos(cos)),'exact_support_face_projected_COM_margin_mm':clear*1000,'near_0p12mm_contact_area_COM_margin_mm':margin*1000,'near_visible_support_vertices':len(contact),'near_bottom_xz_m':contact.tolist()}
