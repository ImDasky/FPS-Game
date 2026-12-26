"""Original deterministic Delaunay-and-analytic construction; OBJ source stays editable. Three separate
closed outputs: full relief, reduced, deliberate filled-pore control (without changing casting design)."""
from pathlib import Path
import numpy as np,sys,json,hashlib
from scipy.spatial import Delaunay,ConvexHull
from collections import Counter
import cast_profile as g
d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True);h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def build(tier,filled):
 near=tier=='near'
 def ring(off,unused_step):
  # Common source parametrization preserves each corner, line and both sides of every narrow bead.
  # Using nearest polar advance on offset square corners can invert faces when the small inner fillet
  # passes the outgoing straight, even though the two individual loops are valid.
  rr=max(.18,g.R-off);centers=[(g.W-off-rr,g.H-off-rr),(off+rr,g.H-off-rr),(off+rr,off+rr),(g.W-off-rr,off+rr)];arcs=[]
  for j,(cx,cy) in enumerate(centers):
   a=np.linspace(j*np.pi/2,(j+1)*np.pi/2,8 if near else 5);arcs.append(np.c_[cx+rr*np.cos(a),cy+rr*np.sin(a)])
  out=[]
  for j in range(4):
   ar=arcs[j];out.extend(ar);ns=(44 if near else 25) if j%2==0 else (30 if near else 17)
   for frac in np.linspace(0,1,ns+1)[1:-1]:out.append((1-frac)*ar[-1]+frac*arcs[(j+1)%4][0])
  return np.asarray(out).round(6)
 outer=ring(0.,2.4 if near else 4.55);layers=[outer];ripple=np.random.default_rng(4060 if near else 4061)
 for s in ([.8,2.5,3.7,4.8,5.6,6.15,6.75,7.4,8.,8.75,9.43,10.,10.55,11.37,12.20,13.,14.3] if near else [2.55,4.75,5.86,6.76,7.8,9.33,10.,11.25,12.21,13.6]):
  layers.append(ring(s,(3.75 if near else 7.25)))
 band_count=15 if near else 9
 # Hard constraints stop beyond the groove but before any registered gas-pit samples. The remaining
 # inner ogee loops are free interior samples, preventing sliver interpolants in the offset pinhole.
 spacing=1.9 if near else 5.;X,Y=np.meshgrid(np.arange(0,g.W,spacing),np.arange(0,g.H,spacing));u=X+ripple.uniform(-.25,.25,X.shape)*spacing;v=Y+ripple.uniform(-.25,.25,Y.shape)*spacing;sel=g.inner(u,v)>14.9
 for cx,cy,a,b,ang,dep,phi in g.pits:
  dist=np.hypot((u-cx)/a,(v-cy)/b);sel &= dist>1.6
 layers.append(np.column_stack([u[sel],v[sel]]))
 for cx,cy,a,b,ang,dep,phi in g.pits:
  layers.append(np.array([[cx,cy]]))
  ct,st=np.cos(ang),np.sin(ang)
  for rad in ([.25,.53,.83,1.,1.19,1.47] if near else [.65,1.13]):
   t=np.linspace(0,g.tau,13 if near else 8,endpoint=False);ra=rad/(1.+.07*np.sin(3*t+phi)+.029*np.cos(5*t-phi));u=ra*a*np.cos(t);v=ra*b*np.sin(t);layers.append(np.column_stack([cx+ct*u-st*v,cy+st*u+ct*v]))
 xy=np.unique(np.round(np.vstack(layers),6),axis=0);v=np.stack((xy[:,0],xy[:,1],g.front(xy[:,0],xy[:,1],filled)),axis=1);lookup={tuple(p):i for i,p in enumerate(xy)}
 # Genuinely shared indices on perimeter; no independent submaterial quantization.
 hull_idx=np.array([lookup[tuple(p)] for p in np.round(outer,6)])
 bands=[np.array([lookup[tuple(p)] for p in np.round(poly,6)]) for poly in layers[:band_count]]
 # Only the interior field is Delaunay. The stepped molding must not skip from the outer slope to
 # the higher inner shoulder across the recessed toe: both 6.75mm crest and 10mm toe are hard constraints.
 extra=np.unique(np.concatenate([np.array([lookup[tuple(p)] for p in np.round(q,6)]) for q in layers[band_count:]]));hull_eq=ConvexHull(xy[bands[-1]]).equations;inc=np.max(xy[extra]@hull_eq[:,:2].T+hull_eq[:,2],axis=1)<1e-7;inside_pts=np.unique(np.r_[bands[-1],extra[inc]]);in_band=extra[~inc];interior=inside_pts[Delaunay(xy[inside_pts]).simplices];triids=list(map(tuple,interior))
 for outside,inside in zip(bands[:-1],bands[1:]):
  assert len(outside)==len(inside)
  for j,k in enumerate(np.r_[np.arange(1,len(outside)),0]):
   o0,o1,i0,i1=outside[j],outside[k],inside[j],inside[k];triids.extend([(o0,o1,i0),(o1,i1,i0)])
 # A real local gas pit lands partly on the inner molding foot. Preserve its exact measured/UV
 # coordinates: insert its samples INSIDE the constrained band, never extend the interior hull over the toe.
 assert len(in_band)==0,('registered pit outside medial constraint',len(in_band))
 for inserted in in_band:
  j=int(inserted);T=np.asarray(triids);pts=xy[T];aa=pts[:,0];bb=pts[:,1]-aa;cc=pts[:,2]-aa;dx,dy=(xy[j]-aa).T;den=bb[:,0]*cc[:,1]-bb[:,1]*cc[:,0];beta=(dx*cc[:,1]-dy*cc[:,0])/den;gamma=(bb[:,0]*dy-bb[:,1]*dx)/den
  target=np.where((beta>=-1.e-9)&(gamma>=-1.e-9)&(beta+gamma<=1.000000001))[0];assert len(target) in (1,2),(tier,j,len(target))
  keep=np.ones(len(T),bool);keep[target]=False;more=[]
  for i in target:
   tri=T[i]
   for q in range(3):
    k,l=tri[q],tri[(q+1)%3];e=xy[l]-xy[k];f=xy[j]-xy[k];area=e[0]*f[1]-e[1]*f[0]
    if area>1e-9:more.append((k,l,j))
  triids=list(map(tuple,T[keep]))+more
 simp=np.asarray(triids);e1=xy[simp[:,1]]-xy[simp[:,0]];e2=xy[simp[:,2]]-xy[simp[:,0]];area2=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];assert min(area2)>0,(min(area2),int(np.sum(area2<=0.)));
 # Surface shading is analytic (finer than triangulation). Native artist review verifies no over-smoothing.
 e=.012;xx,yy=xy.T;zx=(g.front(xx+e,yy,filled)-g.front(xx-e,yy,filled))/(2*e);zy=(g.front(xx,yy+e,filled)-g.front(xx,yy-e,filled))/(2*e);nv=np.stack((-zx,-zy,np.ones_like(xx)),axis=1);nv/=np.linalg.norm(nv,axis=1)[:,None];uv=xy/np.array([g.W,g.H]);V=list(v);N=list(nv);UV=list(uv)
 T=[tuple(q) for q in simp];roles=['AccessibleFace']*len(T);uu=[tuple(q) for q in simp];nn=[tuple(q) for q in simp];rings=[hull_idx]
 for offset,zz in [(0.,1.48),(.30,-3.37),(.93,-4.05)]:
  ix=[]
  for i in hull_idx:
   p=xy[i].copy();n=np.array([g.inner(p[0]+e,p[1])-g.inner(p[0]-e,p[1]),g.inner(p[0],p[1]+e)-g.inner(p[0],p[1]-e)]);p+=n/(np.linalg.norm(n)+1e-12)*offset;ix.append(len(V));V.append(np.array([p[0],p[1],zz]))
  rings.append(np.array(ix))
 for a,b in zip(rings[:-1],rings[1:]):
  for j,k in enumerate(np.r_[np.arange(1,len(a)),0]):
   for face in [(a[j],b[j],b[k]),(a[j],b[k],a[k])]:
    pp=np.array([V[x] for x in face]);normal=np.cross(pp[1]-pp[0],pp[2]-pp[0]);normal/=np.linalg.norm(normal);ni=len(N);N.append(normal);uu0=[]
    # Cross-section uses local arc length XY and depth. Correct signed UV even on axis-aligned returns.
    tangent=np.array([-normal[1],normal[0]]);tangent/=max(np.linalg.norm(tangent),1e-7)
    for pos in pp:
     uu0.append(len(UV));UV.append(np.array([np.dot(pos[:2],tangent)/128.,pos[2]/128.]))
    T.append(face);roles.append('ProtectedReturn');uu.append(uu0);nn.append([ni]*3)
 center=len(V);V.append(np.array([g.W/2,g.H/2,-4.05]));ni=len(N);N.append([0,0,-1]);inside=rings[-1]
 for j,k in enumerate(np.r_[np.arange(1,len(inside)),0]):
  tri=(center,inside[k],inside[j]);T.append(tri);roles.append('ProtectedReturn');ii=[]
  for v0 in tri:ii.append(len(UV));UV.append(np.array(V[v0][:2])/[g.W,g.H])
  uu.append(ii);nn.append([ni]*3)
 pairs=Counter(tuple(sorted(e)) for f in T for e in zip(f,(f[1],f[2],f[0])));assert set(pairs.values())=={2},Counter(pairs.values())
 D=np.array(V);fmt='%.9f';name='filled_control' if filled else tier;out=d/('SM_URB_MerrowCasting_'+name+'.obj')
 with out.open('w') as w:
  w.write('# Original Merrow cast edging witness; metres, Y up, +Z exposed. Nonfunctional.\nmtllib Merrow.mtl\no Merrow\n')
  for vv in D/1000.:w.write('v %.9f %.9f %.9f\n'%tuple(vv))
  for uvv in UV:w.write('vt %.8f %.8f\n'%tuple(uvv))
  for ny in N:w.write('vn %.8f %.8f %.8f\n'%tuple(ny))
  prior=None
  for f,r,u,nor in zip(T,roles,uu,nn):
   if prior!=r:w.write('usemtl '+r+'\n');prior=r
   w.write('f '+' '.join(f'{int(i)+1}/{int(q)+1}/{int(k)+1}' for i,q,k in zip(f,u,nor))+'\n')
 return {'name':name,'triangles':len(T),'points':len(V),'two_neighbour_edges':len(pairs),'body_mm_bounds':[D.min(0).tolist(),D.max(0).tolist()],'uncompressed_bytes':out.stat().st_size,'sha256':h(out)}
all_=[build('near',False),build('far',False),build('near',True)]
(d/'Merrow.mtl').write_text('newmtl AccessibleFace\nKd .13 .14 .15\n\nnewmtl ProtectedReturn\nKd .11 .12 .13\n')
(d.parent/'evidence/body-source.json').write_text(json.dumps({'id':'K-METAL-005','scope':'Original shaped cast molding article, editable OBJ and construction source. Correct closed cast body, twin rolled lands, sheltered toe, 19 local original pinhole depressions (no claim of historical scan or fabrication).','outputs':all_,'pits':g.pits},indent=2)+'\n');print(all_)
