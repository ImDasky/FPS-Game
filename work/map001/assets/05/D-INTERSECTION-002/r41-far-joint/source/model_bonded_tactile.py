"""Source-geometry tactile inserts: 2 independent molded concrete half-panels per splayed corner. Actual source slab is the height receiver; no decal/deformed shader substitutes for the nearby tactile profile. No jurisdictional accessibility certification."""
import numpy as np
def molded_tactile(cast,corner,joint_cut,tier):
 verts,tri=cast;p=verts['POSITION'][tri];p2=p[:,:,[0,2]];A=p2[:,1]-p2[:,0];B=p2[:,2]-p2[:,0];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];keep=abs(det)>1.e-10;p,p2,A,B,det=p[keep],p2[keep],A[keep],B[keep],det[keep]
 def existing(xz):
  w=xz-p2[:,0];a=(w[:,0]*B[:,1]-w[:,1]*B[:,0])/det;b=(A[:,0]*w[:,1]-A[:,1]*w[:,0])/det;good=(a>=-1.e-7)&(b>=-1.e-7)&(a+b<=1.+1.e-7);assert good.any(),xz
  return max((p[:,0,1]+(p[:,1,1]-p[:,0,1])*a+(p[:,2,1]-p[:,0,1])*b)[good])
 mid=joint_cut[-1]/2;extents=[(mid-.56,mid-.004),(mid+.004,mid+.56)];assets=[];report=[]
 for left,right in extents:
  qedge=np.linspace(.25,.82,8 if tier=='Near' else 4);sedge=np.linspace(left,right,9 if tier=='Near'else 5);V=[];U=[];T=[];seen={};top_info=[];bb=[];bottom_tris=[]
  def vtx(q,s,rel):
   xz=corner(float(q),float(s));key=tuple(np.rint(np.r_[xz,rel]*1.e8).astype(np.int64))
   if key not in seen:
    h=existing(xz);seen[key]=len(V);V.append((xz[0],h+rel,xz[1]));U.append(tuple(xz/1.40))
   return seen[key]
  def quad(a,b,c,d):T.extend([(a,b,c),(a,c,d)])
  # A complete unified top mesh, exactly common edge positions. Ordered square perimeter, three subdivisions per side on the inspected nearby model.
  for iq,(qa,qb) in enumerate(zip(qedge,qedge[1:])):
   for ii,(sa,sb) in enumerate(zip(sedge,sedge[1:])):
    n=3 if tier=='Near' else 1;P=np.array([[qa,sa],[qb,sa],[qb,sb],[qa,sb]]);outer=np.concatenate([aa+(bb-aa)*np.arange(n)[:,None]/n for aa,bb in zip(P,np.roll(P,-1,axis=0))]);base=[vtx(*xy,.003)for xy in outer];prev=base;center=np.array([(qa+qb)/2,(sa+sb)/2])
    if tier=='Near':
     xz=corner(*center);D=np.asarray([corner(*(center+delta))-corner(*(center-delta))for delta in [(1.e-5,0),(0,1.e-5)]]).T/2.e-5;I=np.linalg.inv(D)
     worlds=np.asarray([corner(*p0)for p0 in outer])-xz;worlds/=np.linalg.norm(worlds,axis=1)[:,None];locs=worlds@I.T
     for radius,height in [(.014,.003),(.012,.0044),(.0095,.0083),(.0078,.0085)]:
      ring=[vtx(*(center+v*radius),height)for v in locs]
      for i in range(len(prev)):quad(prev[i],prev[(i+1)%len(prev)],ring[(i+1)%len(prev)],ring[i])
      prev=ring
     apex=vtx(*center,.0085);top_info.append((int(apex),existing(xz)))
    else:apex=vtx(*center,.003);top_info.append((int(apex),existing(corner(*center))))
    for j in range(len(prev)):T.append((prev[j],prev[(j+1)%len(prev)],apex))
    lower=[vtx(*xy,-.004) for xy in outer];lowc=vtx(*center,-.004);bottom_tris.extend([(lower[(j+1)%len(lower)],lower[j],lowc)for j in range(len(lower))])
  # Recover actual shared top boundary edges in authored order, build a single closed embedded base.
  from collections import Counter
  directed=[(int(a),int(b))for tr0 in T for a,b in zip(tr0,np.roll(tr0,-1))];counts=Counter(tuple(sorted(edge))for edge in directed);outside=[(a,b)for a,b in directed if counts[tuple(sorted((a,b)))]==1];order={a:b for a,b in outside};assert len(outside)==len(order)
  n0=next(iter(order));ring=[n0]
  while order[ring[-1]]!=n0:ring.append(order[ring[-1]])
  low=[]
  for vid in ring:
   x,y,z=V[vid];key=tuple(np.rint(np.array([x,z,-.004])*1.e8).astype(np.int64));low.append(seen[key])
  for i in range(len(ring)):
   j=(i+1)%len(ring);quad(ring[j],ring[i],low[i],low[j])
  T.extend(bottom_tris)
  C=Counter(tuple(sorted((a,b)))for tr0 in T for a,b in zip(tr0,np.roll(tr0,-1)));assert set(C.values())=={2},Counter(C.values())
  V=np.asarray(V);U=np.asarray(U);T=np.asarray(T);reported=[float(V[i,1]-ref)for i,ref in top_info];report.append({'tiles':1,'modeled_tactile_caps':len(top_info)if tier=='Near'else 0,'physical_shell_depth_m':.007,'caps_above_actual_source_m':[min(reported),max(reported)],'closed_oriented_shell_neighbours':len(C),'topological_nonmanifold_edges':0,'triangle_count':len(T),'pad_q_extent_m':[.25,.82],'pad_s_extent_m':[left,right]})
  assets.append((V,U,T))
 return assets,report
