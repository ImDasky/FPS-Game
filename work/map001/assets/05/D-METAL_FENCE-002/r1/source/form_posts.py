"""Original D-METAL_FENCE-002 post/cap/feet. Y-up editable game geometry; not an engineered barrier or real installation."""
from form_lydford import *
from scipy.spatial import Delaunay
ZC=-.023;YY=.010
def rect(a,b,r,n,cz=ZC):
 out=[]
 for cx,cz2,u in [(a-r,b-r,0),(-a+r,b-r,90),(-a+r,-b+r,180),(a-r,-b+r,270)]:
  for theta in np.linspace(math.radians(u),math.radians(u+90),n+1):
   out.append([cx+r*math.cos(theta),cz+cz2+r*math.sin(theta)])
 return np.round(np.array(out),10)
def circ(cx,cz,r,n,rot=0):
 return np.round(np.array([[cx+r*math.cos(2*math.pi*i/n+rot),cz+r*math.sin(2*math.pi*i/n+rot)] for i in range(n)]),10)
def ringat(xz,y):return np.column_stack((xz[:,0],np.full(len(xz),y),xz[:,1]))
def wall(m,lower,upper,sg,tag,smooth=True):
 # Surface between matched concentric sections, using physical unwrapped circumferential U.
 P=np.array(lower);Q=np.array(upper);L=len(P);uvlen=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,axis=0)-P,axis=1))];n=[]
 ringc=(P.mean(axis=0)+Q.mean(axis=0))/2
 for i in range(L):
  j=(i+1)%L;v=normalized(np.cross(Q[i]-P[i],P[j]-P[i]));cc=(P[i]+P[j]+Q[i]+Q[j])/4-ringc
  # On nearly horizontal sloped sections use radial sign as orientation diagnostic.
  z=np.dot(v[[0,2]],cc[[0,2]]);v*=sg*(1 if z>=0 else -1);n.append(v)
 for i in range(L):
  j=(i+1)%L;pd=P[i];qe=Q[i];length=(np.linalg.norm(qe-pd)+np.linalg.norm(Q[j]-P[j]))*.5
  wn=[normalized(n[i-1]+n[i]),normalized(n[i]+n[j])]if smooth else[n[i],n[i]]
  ns=[wn[0],wn[1],wn[1],wn[0]];m.quad([pd,P[j],Q[j],qe],ns,[(uvlen[i]/.48,0),(uvlen[i+1]/.48,0),(uvlen[i+1]/.48,length/.48),(uvlen[i]/.48,length/.48)],n[i],tag)
def disk(m,xz,y,sg,tag):
 p=ringat(xz,y);c=p.mean(axis=0);normal=(0,sg,0)
 for i in range(len(p)):
  a=[c,p[i],p[(i+1)%len(p)]];m.tri(a,[normal]*3,[v[[0,2]]/.48 for v in a],normal,tag)
def ringface(m,out,inn,y,sg,tag):
 a=ringat(out,y);b=ringat(inn,y);nn=[0,sg,0]
 for i in range(len(a)):
  j=(i+1)%len(a);p=[a[i],a[j],b[j],b[i]];m.quad(p,[nn]*4,[k[[0,2]]/.48 for k in p],nn,tag)
def footprint(near):
 n=5 if near else 2;ch=24 if near else 12;big=(.081,.062,.012)
 studs=[(x,ZC+z)for x in (-.060,.060) for z in(-.041,.041)]
 inner=lambda dx:[circ(x,z,.0057+dx,ch)for x,z in studs]
 ext=lambda drop:rect(big[0]-drop,big[1]-drop,big[2]-drop,n)
 shape=lambda d1,d2:[ext(d1)]+inner(d2)
 return studs,shape
def plateverify_face(m,paths,y,sg,tag,holes):
 # A convex rounded outside containing four disjoint circular drill paths. Delaunay every boundary vertex; explicitly prove the four apertures and domain area.
 pts=np.vstack(paths);t=Delaunay(pts).simplices;lo=np.cumsum([0]+[len(x)for x in paths]);assert len(holes)==4;groups=np.repeat(np.arange(len(paths)),np.diff(lo));t=t[~np.all(groups[t]==groups[t][:,:1],axis=1) | np.all(groups[t]==0,axis=1)]
 area=.5*np.abs(np.cross(pts[t[:,1]]-pts[t[:,0]],pts[t[:,2]]-pts[t[:,0]])).sum()
 def ar(p):return .5*abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))
 expected=ar(paths[0])-sum(ar(p)for p in paths[1:]);assert abs(expected-area)<8e-12,(expected,area)
 ee=np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1);edges,c=np.unique(ee,axis=0,return_counts=True);got={tuple(x)for x in edges[c==1]};required={tuple(sorted((a+i,a+(i+1)%len(p))))for a,p in zip(lo,paths)for i in range(len(p))};assert got==required,(len(got),len(required))
 normal=(0,sg,0)
 for a in t:
  pp=ringat(pts[a],y);m.tri(pp,[normal]*3,pts[a]/.48,normal,tag)
def buildpost(near):
 n=5 if near else 2;post=Mesh('PostShell');cap=Mesh('FittedCap');base=Mesh('Sole');fix=Mesh('Studs');out=rect(.036,.033,.0055,n);inn=rect(.0332,.0302,.0027,n)
 for x,sg in[(out,1),(inn,-1)]:wall(post,ringat(x,.010),ringat(x,1.386),sg,'Hollow closed-ended tube stock')
 for y,sg in[(.010,-1),(1.386,1)]:ringface(post,out,inn,y,sg,'Hollow closed-ended tube stock')
 # Actual spring cover: outer rim clears the post, its underside seats on the tube at 1.386m. No buried solid plug.
 co=rect(.03855,.03555,.00805,n);ct=rect(.03735,.03435,.00685,n);ci=rect(.03635,.03335,.00585,n)
 wall(cap,ringat(co,1.377),ringat(co,1.387),1,'Formed push cap');wall(cap,ringat(co,1.387),ringat(ct,1.3882),1,'Formed push cap');disk(cap,ct,1.3882,1,'Formed push cap')
 wall(cap,ringat(ci,1.377),ringat(ci,1.386),-1,'Formed push cap');disk(cap,ci,1.386,-1,'Formed push cap');ringface(cap,co,ci,1.377,-1,'Formed push cap')
 studs,path=footprint(near)
 levels=[(0.,path(.0008,.0006)),(.0008,path(0,0)),(.0092,path(0,0)),(.010,path(.0008,.0006))]
 for (a,sh),(b,th) in zip(levels,levels[1:]):
  for i,(p,q)in enumerate(zip(sh,th)):wall(base,ringat(p,a),ringat(q,b),1 if i==0 else -1,'Four-hole beveled post sole')
 for ix,sg in [(0,-1),(-1,1)]:y,p=levels[ix];plateverify_face(base,p,y,sg,'Four-hole beveled post sole',studs)
 # Cosmetic captive hex heads with connected shanks and real underside shoulder; each shaft fits inside the sole aperture.
 for ix,(x,z) in enumerate(studs):
  tag='Hex head and captive pin '+str(ix+1);c0=circ(x,z,.0043,6,math.pi/6);h0=circ(x,z,.0083,6,math.pi/6);h1=circ(x,z,.0074,6,math.pi/6)
  disk(fix,c0,.0007,-1,tag);wall(fix,ringat(c0,.0007),ringat(c0,.010),1,tag,False);ringface(fix,h0,c0,.010,-1,tag);wall(fix,ringat(h0,.010),ringat(h0,.0150),1,tag,False);wall(fix,ringat(h0,.015),ringat(h1,.0159),1,tag,False);disk(fix,h1,.0159,1,tag)
 return {m.name:m for m in [post,cap,base,fix]}
if __name__=='__main__':
 for nn in [True,False]:
  print(nn,{k:v.fixed()[2]for k,v in buildpost(nn).items()})
