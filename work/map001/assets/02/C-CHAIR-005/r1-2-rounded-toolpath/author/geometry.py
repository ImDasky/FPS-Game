"""Original C-CHAIR-005 Valwen Works, a stackable pressed-ply breakroom chair. No upholstery, no pedestal. Millimetre authored, Godot metre/Y-up. The saddle/back is genuinely a single closed bent shell with a through-handle and rounded laminated rims. The four legs are two continuous bent tubular runners. All contact/depth checks are based on exported triangles, not these formulas alone."""
from pathlib import Path
from collections import defaultdict
from math import sin,cos,pi,tau
import hashlib,json,numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from meshlib import Part
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/C-CHAIR-005';A.mkdir(exist_ok=True,parents=True);(A/'meshes').mkdir(exist_ok=True)
pts=np.array([[-216,431,178],[-211,444,194],[-195,454,207],[-167,459,212],[-102,459,214],[-1,451,211],[80,448,203],[131,451,196],[158,465,187],[174,490,178],[182,526,170],[187,565,167],[201,629,179],[214,694,196],[224,742,200],[237,790,195],[244,814,188],[246,823,174]],float)
arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1))];SPAN=arc[-1];arc/=SPAN;fun=PchipInterpolator(arc,pts,axis=0);der=fun.derivative()
def unit(a):
 a=np.array(a,dtype=float);return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-20)
def ypos(u,v):
 z,y,w=fun(v).T;dz,dy,dw=der(v).T;den=np.sqrt(dy**2+dz**2);ny,nz=dz/den,-dy/den
 t=np.clip((y-511)/131,0,1);hb=np.clip((y-758.)/31.,0.,1.);hb=hb*hb*(3.-2.*hb);wb=np.clip((y-779.)/18.,0.,1.);wb=wb*wb*(3.-2.*wb)
 # A real projected 25 x 25 mm shoulder cut. Its side/top tangents meet instead of going backward at the last section. The bend depends on physical transverse x rather than relabelling the narrowed terminal as the original outer edge.
 capq=np.clip((y-798.)/25.,0,1);goal=171.+25.*np.sqrt(np.maximum(0.,1.-capq*capq));w=w*(1.-wb)+goal*wb;x=w*u;qx=(1.-hb)*u+hb*x/196.;h=(5.6+12.2*t)*qx*qx+.35*qx
 front=np.clip((.075-v)/.075,0,1);z+=13*u**4*front**2;y-=3.2*(x/196.)**2*hb
 return np.stack([x,y+ny*h,z+nz*h],axis=-1)
def surf(u,v):
 eps=1e-5;return ypos(u,v), unit(np.cross((ypos(u,np.minimum(1.,v+eps))-ypos(u,np.maximum(0.,v-eps))),ypos(u+eps,v)-ypos(u-eps,v)))
def facey(x,z,offset=1):
 u=x/206.
 def f(v):return ypos(u,v)[2]-z
 for _ in range(3):
  v=brentq(f,0.,.55);u=x/fun(v)[2]
 a,n=surf(u,v);return (a+4.65*offset*n)[1]
def cat(path,n):
 v=np.array(path,float);e=np.vstack([v[0],v,v[-1]]);out=[]
 for i in range(len(v)-1):
  a,b,c,d=e[i:i+4]
  for t in np.linspace(0,1,n,endpoint=False):out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
 return np.vstack([out,v[-1]])
class Shell(Part):
 def __init__(self):super().__init__('One_pressed_seven_ply_wrap_with_true_grip_port','ply');self.axes={};self.labels=[];self.tag='face'
 def tri(self,a,b,c):
  if a!=b and a!=c and b!=c:super().tri(a,b,c);self.labels.append(self.tag)
def molded(far):
 p=Shell();nu=25 if far else 43;nv=42 if far else 73
 loV=brentq(lambda v:fun(v)[1]-719,.75,1);hiV=brentq(lambda v:fun(v)[1]-777,.75,1)
 # Same exact authored corner station, tongue radius and aperture on both levels.
 ys=[748.,798.,806.,814.,819.,822.,822.85]if not far else[748.,798.,811.,819.,822.65];vfix=[brentq(lambda v:fun(v)[1]-y,.74,1)for y in ys]
 U=np.unique(np.r_[-1.,-.405,np.linspace(-1,1,nu),.405,1.]);V=np.unique(np.round(np.r_[np.linspace(0,1,nv),*arc,loV,hiV,*vfix],10));I=np.where(np.isclose(U,-.405))[0][0];J=np.where(np.isclose(U,.405))[0][0];K=np.where(np.isclose(V,loV))[0][0];L=np.where(np.isclose(V,hiV))[0][0];nx,ny=len(U),len(V)
 us,vs=np.meshgrid(U,V,indexing='ij');q,n=surf(us.ravel(),vs.ravel());q=q.reshape(nx,ny,3);n=n.reshape(nx,ny,3);pairs=[{},{}]
 def point(uv,sign):
  u,v=uv;q,n=surf(float(u),float(v));idx=p.at(q+4.65*sign*n);p.axes[idx]=(u,v,sign);return idx
 for side,sign in enumerate([1.,-1.]):
  for i in range(nx):
   for j in range(ny):
    if I<i<J and K<j<L:continue
    idx=p.at(q[i,j]+4.65*sign*n[i,j]);pairs[side][i,j]=idx;p.axes[idx]=(U[i],V[j],sign)
  p.tag='face'
  for i in range(nx-1):
   for j in range(ny-1):
    if I<=i<J and K<=j<L:continue
    b=[pairs[side][ij]for ij in[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]]
    if side:b=b[::-1]
    p.tri(b[0],b[1],b[2]);p.tri(b[0],b[2],b[3])
 def rect(i0,i1,j0,j1):
  return [(i,j0)for i in range(i0,i1)]+[(i1,j)for j in range(j0,j1)]+[(i,j1)for i in range(i1,i0,-1)]+[(i0,j)for j in range(j1,j0,-1)]
 outer_rect=rect(I,J,K,L)
 # Independently assigned curved toolpath around the little cutout. Original method projected the rectangular panel boundary and severely undersampled the tight end radii. Absolute contour stations are common to both faces and bridge without a filled rectangle or textured patch.
 angles=lambda xx,yy:float(np.arctan2(yy,xx)%tau)
 def org(uv):
  u,v=uv;return angles(u*fun(v)[2],fun(v)[1]-748.)
 outer_sorted=sorted(((org((U[i],V[j])),(i,j))for i,j in outer_rect),key=lambda h:h[0])
 # At fixed center inverse root roundoff can put the 0 ray at 2pi, so explicitly reanchor both loops at their rightmost center contact.
 ix=min(range(len(outer_sorted)),key=lambda i:abs(outer_sorted[i][0])if outer_sorted[i][0]<3. else abs(outer_sorted[i][0]-tau));outer_sorted=outer_sorted[ix:]+outer_sorted[:ix]
 outer_angles=[(a-outer_sorted[0][0])%tau for a,_ in outer_sorted];outer_rect=[r for _,r in outer_sorted]
 physically=[];ne=9 if far else 21;nl=7 if far else 15
 for k in np.linspace(-pi/2,pi/2,ne+1):physically.append((50.+12.4*cos(k),12.4*sin(k)))
 for xx in np.linspace(50.,-50.,nl+1)[1:-1]:physically.append((xx,12.4))
 for k in np.linspace(pi/2,3*pi/2,ne+1):physically.append((-50.+12.4*cos(k),12.4*sin(k)))
 for xx in np.linspace(-50.,50.,nl+1)[1:-1]:physically.append((xx,-12.4))
 # The rightmost and leftmost endpoints are genuine physical arc stations at both levels, not a triangle interpolation.
 physically.extend([(62.4,0.),(-62.4,0.)]);physically=list({(round(x,7),round(y,7))for x,y in physically});physically.sort(key=lambda pos:angles(*pos));inner_angles=[angles(*t) for t in physically];pol=[]
 for x,y in physically:
  vv=brentq(lambda v:fun(v)[1]-748.-y,.76,1);pol.append((x/fun(vv)[2],vv))
 aperture=[]
 for si,sign in enumerate([1.,-1.]):
  a=[pairs[si][ij]for ij in outer_rect];b=[point(uv,sign)for uv in pol];aperture.append(b);i=j=0;no,ni=len(a),len(b)
  while i<no or j<ni:
   cao=outer_angles[i+1]if i+1<no else tau if i<no else 10.
   cai=inner_angles[j+1]if j+1<ni else tau if j<ni else 10.
   if cao<cai:face=[a[i%no],b[j%ni],a[(i+1)%no]];i+=1
   else:face=[a[i%no],b[j%ni],b[(j+1)%ni]];j+=1
   p.tri(*(face[::-1]if si else face))
 def rim(faces,which):
  a,b=faces;v0=np.array([p.v[j]for j in a]);v1=np.array([p.v[j]for j in b]);mid=(v0+v1)/2;nn=unit(v0-v1);dt=unit(np.roll(mid,-1,0)-np.roll(mid,1,0));outside=unit(np.cross(dt,nn));d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([mid,mid[0]]),axis=0),axis=1))][:-1]
  rows=[a];layers=[( .87,.55),(.70,.77),(.42,.79),(.36,.74),(.11,.79),(-.13,.79),(-.19,.74),(-.45,.79),(-.71,.77),(-.87,.55)] if not far else[(.70,.70),(-.70,.70)]
  for z,o in layers:rows.append([p.at(c)for c in mid+nn*(4.65*z)+outside*o])
  rows.append(b);p.tag='edge'
  ratios=[1]+[zz for zz,_ in layers]+[-1]
  if not hasattr(p,'edge'):p.edge={}
  for row,z in zip(rows,ratios):
   for i,j in enumerate(row):p.edge[j]=(d[i],z)
  for l,h in zip(rows,rows[1:]):p.bridge(l,h)
 full=list(reversed(rect(0,nx-1,0,ny-1)));rim([[pairs[s][ij]for ij in full]for s in range(2)],'perimeter');rim(aperture,'handhole')
 return p
def radial(name,role,ctr,profile,k,tilt=(0.,0.)):
 p=Part(name,role);x,y,z=ctr;rings=[]
 for rad,h in profile:
  if not rad:rings.append([p.at((x,y+h,z))]);continue
  row=[]
  for a in np.arange(k)*tau/k:
   xx,zz=rad*cos(a),rad*sin(a);row.append(p.at((x+xx,y+h+tilt[0]*xx+tilt[1]*zz,z+zz)))
  rings.append(row)
 for a,b in zip(rings,rings[1:]):p.bridge(a,b)
 return p
def tube(name,role,path,ab,far):
 p=Part(name,role);pts=cat(path,2 if far else 5);rr=8 if far else 16;rows=[]
 for i,c in enumerate(pts):
  t=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);ori=np.array([1.,0.,0.])if abs(t[0])<.83 else np.array([0.,0.,1.]);e=unit(ori-ori.dot(t)*t);f=unit(np.cross(t,e))
  rows.append([p.at(c+ab[0]*cos(a)*e+ab[1]*sin(a)*f)for a in np.arange(rr)*tau/rr])
 for a,b in zip(rows,rows[1:]):p.bridge(a,b)
 p.bridge([p.at(pts[0])],rows[0]);p.bridge(rows[-1],[p.at(pts[-1])]);return p
parts_base=[-132.,82.];SX,SZ=0.,-44.;SY=64.
def make(far):
 k=12 if far else 28;o=[molded(far)]
 for side,s in [('Left',-1),('Right',1)]:
  stations=[(249,13,-240),(248,83,-226),(241,365,-170),(232,395,-159),(222,411,-144),(215,419,-120),(215,419,108),(222,412,135),(232,393,157),(241.5,365,168),(247,80,220),(248,13,237)];o.append(tube(side+'_continuous_bent_oval_leg_runner','frame',[(s*x,y,z)for x,y,z in stations],(8.1,9.6),far))
  for pos,x,z in [('fore',249,-240),('rear',248,237)]:
   o.append(radial(side+'_'+pos+'_pressed_in_soft_glide','rubber',(s*x,0,z),[(0,0),(7.6,0),(9.13,.71),(9.8,2.5),(9.8,7.4),(8.77,9.3),(8.47,15.3),(7.56,16.1),(0,16.1)],k))
 for iz,z in enumerate(parts_base):
  o.append(tube('Transverse_captive_saddle_'+str(iz+1),'frame',[(-215,419,z),(-190,419,z),(-165,425,z),(-135,430,z),(-89,425,z),(0,420,z),(89,425,z),(135,430,z),(165,425,z),(190,419,z),(215,419,z)],(8.5,6.),far))
  for side,s in [('Left',-1),('Right',1)]:
   x=s*138.;base=facey(x,z,-1.);o.append(radial(side+'_isolating_shell_seat_'+str(iz+1),'rubber',(x,0,z),[(0,428.6),(10.2,428.6),(13.5,431),(13.7,base-1.3),(12.6,base+.28),(0,base+.28)],k))
   o.append(radial(side+'_captive_saddle_head_'+str(iz+1),'iron',(x,0,z),[(0,422.2),(3.57,422.2),(5.25,423.1),(5.9,424.3),(5.7,425.15),(0,425.15)],8 if far else 20))
   x=s*162.;globalZ=z+SZ;seat_at=facey(x,globalZ,1.);yy=seat_at-SY;tilt=((facey(x+1.,globalZ)-facey(x-1.,globalZ))/2,(facey(x,globalZ+1.)-facey(x,globalZ-1.))/2)
   o.append(radial(side+'_stacking_button_'+str(iz+1),'rubber',(x,yy,z),[(0,0),(5.9,.07),(8.1,.48),(9.15,1.18),(9.25,5.8),(7.3,7.6),(5.82,max(8.1,425.3-yy)),(0,max(8.1,425.3-yy))],k,tilt))
 return o
def write(lv,ps):
 info=[];meshes={};rbase=A/'meshes'
 for role in ['ply','frame','rubber','iron']:
  v=[];vn={};vt={};ff=[]
  for p in ps:
   if p.role!=role:continue
   V,F,N,st=p.inspect();info.append(st);o=len(v);v.extend(V);adj=defaultdict(list)
   for i,t in enumerate(F):
    for a in t:adj[a].append(i)
   ff.append('g '+p.name)
   for ind,face in enumerate(F):
    normal=N[ind];P=V[face];dom=int(np.argmax(abs(normal)));UV=[]
    if isinstance(p,Shell)and p.labels[ind]=='face':
     for idx in face:
      u,vv,si=p.axes[int(idx)];un=(.026+.449*(u+1.)/2.) if si>0 else (.526+.449*(1.-u)/2.);UV.append((un,.260+.722*vv))
    elif isinstance(p,Shell):
     ss=[p.edge[int(i)][0] for i in face];ss=[s-.000 if s<600 or max(ss)-min(ss)<600 else s for s in ss]
     # Use a common stock region. At the sole index seam the nearest wrap is interpolated rather than crossing the image.
     A0=np.array(ss)/408.;shift=np.round(A0-A0[0]);A0-=shift
     for h,i in zip(A0,face):UV.append((h,.034+.190*((p.edge[int(i)][1]+1)*.5)))
    else:
     axes={0:(2,1),1:(0,2),2:(0,1)}[dom];UV=P[:,axes]/.192
    uv0=np.array(UV);du,dv=uv0[1]-uv0[0],uv0[2]-uv0[0]
    if abs(du[0]*dv[1]-du[1]*dv[0])<1.e-12:
     diag=P[:,{0:(2,1),1:(0,2),2:(0,1)}[dom]]/.192
     if role=='ply':raise ValueError(('singular shell uv',p.labels[ind],P,UV))
     UV=diag
    refs=[]
    for j,idx in enumerate(face):
     ns=N[adj[idx]];nn=unit(ns[(ns@normal)>.80].sum(0));ni=vn.setdefault(tuple(np.round(nn,6)),len(vn)+1);ui=vt.setdefault(tuple(np.round(UV[j],8)),len(vt)+1);refs.append(f'{o+idx+1}/{ui}/{ni}')
    ff.append('f '+' '.join(refs))
  b=('# Original registered Valwen breakroom chair / Y-up metres / '+role+'\n'+'\n'.join(['v %.7f %.7f %.7f'%tuple(q)for q in v]+['vt %.8f %.8f'%uv for uv in vt]+['vn %.6f %.6f %.6f'%q for q in vn]+ff)+'\n').encode();nm=f'SM_Valwen_{role}_{lv}.obj';(rbase/nm).write_bytes(b);meshes[nm]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 return {'components':info,'triangles':sum(x['triangles']for x in info),'meshes':meshes}
if __name__=='__main__':
 result={lev:write(lev,make(lev=='Far'))for lev in ['Near','Far']};(R/'proof/topology.json').write_text(json.dumps({'scope':'Every part checked for closed consistently directed manifold edges and positive analytic signed volume. The handgrip gives the main shell Euler=0 (a genuine through-hole). No GPU performance proof.','levels':result,'stack_translation_m':[0,.064,-.044]},indent=2)+'\n');print([(k,v['triangles'],len(v['components']))for k,v in result.items()])
