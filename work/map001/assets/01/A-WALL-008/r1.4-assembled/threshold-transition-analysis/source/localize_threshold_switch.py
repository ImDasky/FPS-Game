"""Locate a silhouette outlier rather than smoothing all the original photographed stones. Real native
triangles and fixed physical 5m transition; walk the raster's subpixel phase and test independent
two-sided 3D ray intersections at the actual disputed sample. This is a math probe, not a render."""
from pathlib import Path
import json,sys,ctypes,math,collections,hashlib
import numpy as np
from scipy import ndimage
src,lib,out=map(Path,sys.argv[1:]);idx=json.loads((src/'LOD-native-index.json').read_text());files={r['tier']:r['file'] for r in idx if r['role']=='Threshold'};m={k:np.fromfile(src/v,np.float32).reshape(-1,3,3) for k,v in files.items()};ctr=(m['Near'].reshape(-1,3).min(0)+m['Near'].reshape(-1,3).max(0))*.5
eye=np.asarray([ctr[0],1.60,ctr[2]+math.sqrt(25.-(1.60-ctr[1])**2)]);norm=lambda a:a/np.linalg.norm(a);fw=norm(ctr-eye);right=norm(np.cross(fw,[0.,1.,0.]));up=norm(np.cross(right,fw));axes=np.ascontiguousarray([right,up,fw]);func=ctypes.CDLL(str(lib.resolve())).coverage;vp=ctypes.c_void_p;func.argtypes=[vp,ctypes.c_int,vp,vp,ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.c_double,vp];func.restype=None
def ray(p,ax,w,h,f,g):
 rel=((p[0]+.5)-w*.5)/f*ax[0]+(h*.5-(p[1]+.5))/f*ax[1]+ax[2];d=norm(rel);tri=g.astype(np.float64);v=tri[:,0];e1=tri[:,1]-v;e2=tri[:,2]-v;pv=np.cross(d,e2);det=(e1*pv).sum(1);safe=abs(det)>1.e-13;inv=np.zeros_like(det);inv[safe]=1./det[safe];s=eye-v;u=(s*pv).sum(1)*inv;q=np.cross(s,e1);v2=q@d*inv;t=(e2*q).sum(1)*inv;hits=np.where(safe&(u>=-.0000001)&(v2>=-.0000001)&(u+v2<=1.0000001)&(t>0.))[0]
 if not len(hits):return None
 k=hits[t[hits].argmin()];pos=eye+d*t[k];return {'ray_distance_m':round(float(t[k]),7),'native_point_m':[round(float(x),7) for x in pos],'triangle':int(k)}
def local_pair(S,panx,pany):
 w,h,fc=960*S,606*S,(960*S)*32./36.;dright=math.atan(panx*S/fc);dup=math.atan(pany*S/fc)
 ax=np.ascontiguousarray([norm(right-fw*math.tan(dright)),norm(up-fw*math.tan(dup)),norm(fw+right*math.tan(dright)+up*math.tan(dup))])
 imgs={};
 for tier,tri in m.items():
  im=np.zeros((h,w),np.uint8);func(tri.ctypes.data,len(tri),eye.ctypes.data,ax.ctypes.data,fc,w,h,0.,im.ctypes.data);imgs[tier]=im
 U=imgs['Near']|imgs['Far'];y,x=np.where(U);x0=int(x.min())-4;y0=int(y.min())-4;sl=np.s_[y0:int(y.max())+5,x0:int(x.max())+5];a=imgs['Near'][sl].astype(bool);b=imgs['Far'][sl].astype(bool);edges={t:s.astype(bool)^ndimage.binary_erosion(s.astype(bool)) for t,s in [('Near',a),('Far',b)]}
 best=None
 for ref,test in [('Near','Far'),('Far','Near')]:
  dd=ndimage.distance_transform_edt(~edges[test]);d=np.where(edges[ref],dd,-1);yy,xx=np.unravel_index(d.argmax(),d.shape);mx=float(d[yy,xx])/S
  if not best or best[0]<mx:best=(mx,ref,float(xx+x0),float(yy+y0),yy,xx)
 _,ref,px,py,yy,xx=best
 # Source of the discrepancy, not just whether a pixel was different.
 pix={}
 for t in ['Near','Far']:pix[t]=ray((px,py),ax,w,h,fc,m[t])
 aa=ndimage.binary_fill_holes(a);bb=ndimage.binary_fill_holes(b)
 return {'spp_grid':S,'cam_phase_px':[panx,pany],'edge_max_px':best[0],'farthest_edge_belongs_to':ref,'image_discrepancy_px_area':float((a^b).sum())/(S*S),'outer_flood_filled_difference_px_area':float((aa^bb).sum())/(S*S),'near_internal_hole_cells':int((aa^a).sum()),'far_internal_hole_cells':int((bb^b).sum()),'worst_sample_pixel':[px/S,py/S],'native_pointer_at_edge':pix}
rows=[local_pair(s,dx,dy) for s in [2,4] for dx,dy in [(0.,0.),(.2,0.),(-.2,0.),(0.,.2),(0.,-.2),(.25,.25),(-.25,-.25)]];out.write_text(json.dumps({'asset':'A-WALL-008','direct_native_triangles':{k:len(v) for k,v in m.items()},'eye_and_nominal_target_m':[list(eye),[float(v) for v in ctr]],'scope':'Threshold only: true native geometry, exact physical admission and multiple view phases, no fabricated visual. Camera 5m from AABB center; the source avatar is not moved. A zero-through physical seam is not assumed by silhouette coverage.','phase_controls':rows},indent=2)+'\n')
print([(v['spp_grid'],v['cam_phase_px'],round(v['edge_max_px'],2),v['near_internal_hole_cells'],v['far_internal_hole_cells']) for v in rows])
