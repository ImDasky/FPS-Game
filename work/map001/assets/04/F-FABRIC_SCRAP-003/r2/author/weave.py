"""Original editable loom and relaxed cloth form, geometry in virtual mm. No scanned/third-party source."""
import math,numpy as np
pi=math.pi
# 11 longitudinal coarse single yarns, 20 transverse; dark border yarn woven in, never painted across.
NW,NF=11,20;px,pz=2.82,2.60;x0,z0=-(NF-1)*px/2,-(NW-1)*pz/2
left=[-30.9,-34.1,-32.4,-29.6,-35.8,-39.0,-36.1,-30.1,-33.6,-31.7,-30.5]
right=[35.4,32.2,36.2,35.0,32.4,30.2,34.4,31.8,32.1,29.7,30.1]
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def un(v):return v/max(1e-13,np.linalg.norm(v))
def surf(x,z,flat=False):
 x=np.asarray(x);z=np.asarray(z);xx=x+.40*np.sin((z+3)*.19+(.03*x))+.20*z*(x/32.)/13.;zz=z+.54*np.sin(.117*x+.12*z)+.36*np.sin(.071*x-.16*z)
 # A relaxed shallow broad bearing field, not a regular all-over ripple.
 y=.08+1.02*np.exp(-((x+9+.27*z)/6.8)**2)*np.exp(-((z+1.2)/14.)**2)+.52*np.exp(-((x-1.8-.49*z)/4.2)**2)*np.exp(-((z-6)/9.)**2)
 if not flat:
  # Finite cloth length feeds a smooth folded corner. This is a parametric arc with a continuing tangent, not a height-painted bump.
  b=19.9+.19*z+.24*np.sin(.25*z);s=np.maximum(0,xx-b);r=4.65+.55*sm((z+11)/27);maxangle=(.36+.35*sm((8-z)/17.0))*pi;theta=np.minimum(s/r,maxangle);tail=np.maximum(0,s-r*maxangle)
  xx=np.where(s>0,b+r*np.sin(theta)+tail*np.cos(theta),xx);y+=r*(1-np.cos(theta))+tail*np.sin(theta)
 else:y=0.*xx
 return np.stack(np.broadcast_arrays(xx,y,zz),axis=-1)
def normal(x,z,flat=False):
 a=surf(x+.02,z,flat)-surf(x-.02,z,flat);b=surf(x,z+.02,flat)-surf(x,z-.02,flat);return un(np.cross(b,a))
def weft_bounds(i):
 # Upper-right corner loses picks gradually. Distinct free warp threads extend past that tear, not a rectangle clipped after export.
 lo=z0-1.35-[.39,.6,-.35,.12,.28,-.45,.18][i%7];hi=-z0+1.42+[.35,-.10,.48,-.36,-.25,.15,.09][i%7]
 if i in (17,18,19):hi-=([0.35,1.9,5.1][i-17])
 return lo,hi
def yarn(t,g,j,flat=False):
 if g=='warp':
  x=t; z=z0+j*pz;lo,hi=left[j],right[j];shade=j in (1,2,8)
  # Small relaxed warp thread paths; tails can separate as they exit their last actual over/under crossing.
  first=x0;last=x0+(NF-1)*px-(px if j>8 else 0)- (px if j==10 else 0)
  le=np.clip((first-x)/max(1.5,first-lo),0,1);ri=np.clip((x-last)/max(1.5,hi-last),0,1)
  z+=.13*np.sin(.18*x+j*.84)+le*le*(.40*np.sin(j*2.19)+(.54 if j==5 else 0))+ri*ri*.48*np.sin(j*2.38+.4)
  k=(t-x0)/px;phase=math.cos(pi*k+pi*j);q=phase/math.sqrt(.42+.58*phase*phase);span=(1-sm(le))*(1-sm(ri))
  cr=(.485+.025*math.sin(j*.91))*q*span
  fr=.16*le*le*(1+np.sin(j+.31*x))+.15*ri*ri*(1+np.cos(j+.4*x))
  a=.86*(1+.025*np.sin(.62*t+j))*(1-.59*le*le)*(1-.31*ri*ri);b=.225*(1+.06*math.sin(.71*t+j))*(1-.38*le*le)*(1-.26*ri*ri)
 else:
  z=t;x=x0+j*px;lo,hi=weft_bounds(j);shade=False
  lower=np.clip((z0-z)/max(.8,z0-lo),0,1);upper=np.clip((z+z0)/max(.8,hi+z0),0,1)
  k=(t-z0)/pz;phase=math.cos(pi*k+pi*j);q=phase/math.sqrt(.42+.58*phase*phase)
  cr=-(.475+.018*math.sin(j*.71))*q;fr=.07*lower+.09*upper
  a=.76*(1+.038*np.sin(.64*t+j*.96))*(1-.46*lower*lower)*(1-.36*upper*upper);b=.205*(1+.05*math.sin(.75*t-j))*(1-.16*lower*lower)*(1-.16*upper*upper)
  x+=.10*np.sin(.24*z+.74*j)
 base=surf(x,z,flat);n=normal(x,z,flat)
 return base+n*(cr+fr),n,float(a),float(b),lo,hi
def samples(g,j,lod):
 if g=='warp':lo,hi=left[j],right[j];base=x0;p=px;n=NF
 else:lo,hi=weft_bounds(j);base=z0;p=pz;n=NW
 if lod=='Near':
  # Extra support on each side of a crossing rounds the yarn crimp, instead of a triangular zigzag.
  pos=[base+p*(i+q) for i in range(-1,n+1) for q in (-.21,.21)]
 else:
  pos=[base+p*i for i in range(-1,n+1)]
  # Keep a few extra shape supports over only the physically rolled corner: individual longitudinal cords must not cut through the transverse picks as LOD changes.
  if g=='warp':pos.extend([base+p*(i+q) for i in range(15,22) for q in (-.28,.28)])
  if g=='weft' and j>=15:pos.extend([base+p*(i+q) for i in range(-1,n+1) for q in (-.28,.28)])
 pos += [lo,hi,lo+.25,hi-.24]
 if g=='warp' and lod=='Near':pos += [lo+1.8,lo+4.2,hi-2.0]
 return sorted(set(round(float(x),6) for x in pos if lo<=x<=hi))
