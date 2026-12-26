"""Merrow casting: original purely decorative wainscot edging sample. All functions in millimetres.
Raised half-round stands above body; sheltered recess next to its foot retains the dark oxide.
No force, fabrication, or functional hardware specification."""
import numpy as np
from scipy.ndimage import map_coordinates
W,H,R=154.,106.,10.;rng=np.random.default_rng(7739001);tau=2*np.pi
def smooth(x):x=np.clip(x,0,1);return x*x*(3.-2.*x)
def inner(x,y):
 u=np.abs(x-W/2)-(W/2-R);v=np.abs(y-H/2)-(H/2-R)
 return -(np.hypot(np.maximum(0.,u),np.maximum(0.,v))+np.minimum(np.maximum(u,v),0.)-R)
def edge_loop(off,step):
 # CCW, real rounded corners, require identical deterministic seed positions for base/back crown.
 rr=max(.18,R-off);ext=[(W-off-(rr),H-off-(rr)),(off+rr,H-off-rr),(off+rr,off+rr),(W-off-rr,off+rr)];arcs=[]
 # Begin at right high leg, then top, left, bottom, right, CCW.
 for j,(cx,cy) in enumerate(ext):
  a0=j*np.pi/2;a1=(j+1)*np.pi/2;angles=np.linspace(a0,a1,max(5,int(np.ceil(rr*np.pi/(2*step)))+1));arcs.append(np.column_stack([cx+rr*np.cos(angles),cy+rr*np.sin(angles)]))
 out=[]
 for j in range(4):
  arc=arcs[j];out.extend(arc);end=arc[-1];start=arcs[(j+1)%4][0];length=np.linalg.norm(start-end)
  for t in np.linspace(0.,1.,max(2,int(np.ceil(length/step))+1))[1:-1]:out.append((1-t)*end+t*start)
 return np.array(out)
# Local open pinhole cohort; muted inside a cast body, none of this is engraved or texture-painted.
pits=[]
for cx,cy in [(33,28),(101,76),(124,31),(66,68),(47,85),(22,54)]:
 for j in range(3 if cx!=66 else 4):
  xx=cx+rng.normal(0,3.3);yy=cy+rng.normal(0,2.5);a=rng.uniform(.42,1.26) if j else rng.uniform(1.19,1.52);b=a*rng.uniform(.58,.94);ang=rng.uniform(0,tau);depth=rng.uniform(.13,.33) if j==0 else rng.uniform(.07,.19);pits.append((xx,yy,a,b,ang,depth,rng.uniform(0,tau)))
def pit_at(x,y):
 x,y=np.broadcast_arrays(x,y);z=np.zeros_like(x,dtype=float);rim=z.copy()
 for cx,cy,a,b,s,deep,phi in pits:
  X=x-cx;Y=y-cy;ct,st=np.cos(s),np.sin(s);u=(ct*X+st*Y)/a;v=(-st*X+ct*Y)/b;t=np.arctan2(v,u);rad=np.hypot(u,v)*(1.+.07*np.sin(3*t+phi)+.029*np.cos(5*t-phi));q=smooth((1.-rad)/.68)
  z-=deep*q**.76;rim+=.015*(deep/.22)*np.exp(-((rad-1.)/.22)**2)*(1.+.25*np.cos(t-phi))
 return z+rim
def rib(d):
 # Convex pattern crown, a small recessed toe at its room-side root, then a quieter inner ogee.
 return 2.63*np.exp(-((d-6.75)/2.04)**2)-.49*np.exp(-((d-10.0)/.87)**2)+.62*np.exp(-((d-12.2)/1.11)**2)
def front(x,y,closed=False):
 d=inner(x,y);warp=.085*np.cos(x/27+y/59)*np.sin(y/23)-.035*np.cos(x/8-y/17);h=3.47+warp+rib(d)-.71*(1.-smooth(d/2.45))
 return h+(0 if closed else pit_at(x,y))
def wear(x,y):
 d=inner(x,y);contact=np.exp(-((d-6.72)/1.43)**2);inner_bead=np.exp(-((d-12.25)/.72)**2)
 # Worn on a hand-accessible crest only. Two asymmetric contact zones, left bottom and central upper rail.
 first=np.exp(-((x-55.)/49.)**2-((y-100.)/15.)**2);secondary=np.exp(-((x-9.)/13.)**2-((y-39.)/25.)**2)
 w=np.clip(contact*(.16+.80*first+.53*secondary)+.16*inner_bead*(.35+first),0.,1.)
 return w
