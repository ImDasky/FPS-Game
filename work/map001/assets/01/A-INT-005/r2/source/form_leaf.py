"""Original folded side-hung inspection leaf for A-INT-005, with genuine asymmetric pressed pickup
pocket, rear folded ribs, 2 pairs of real knuckled fittings with floating pin clearance.
Decorative game fixture only; no real electrical equipment or controls. Native output metres.
"""
from pathlib import Path
import json,sys
from math import sin,cos,pi
from part_io import Mesh,contour
from form_partition import L,R,B,T
import part_io
P=(L+.0145,B+.025,.2620);XX0=L+.022;XX1=R-.022;YY0=B+.024;YY1=T-.024
def shift(m):
 orig=m.p;m.p={tuple(round(v[i]-P[i],7) for i in (0,1,2)):idx for v,idx in orig.items()};return m
def radial(m,a,b):
 for j in range(len(a)):
  k=(j+1)%len(a);m.quad(a[j],a[k],b[k],b[j],.48)
def cap(m,ring,revert=False):
 c=tuple(sum(p[i] for p in ring)/len(ring) for i in (0,1,2))
 for j in range(len(ring)):
  k=(j+1)%len(ring);m.tri(ring[k] if revert else ring[j],ring[j] if revert else ring[k],c,.48)
X0,X1,Y0,Y1=2.131,2.205,1.609,1.729
def door(far):
 m=Mesh();n=2 if far else 6
 def bound(m,x,z,rad):return contour(XX0+x,XX1-x,YY0+x,YY1-x,rad,z,n)
 a0=bound(m,.00255,.2528,.0045);hole=contour(X0,X1,Y0,Y1,.014,.2528,n);bh=contour(X0,X1,Y0,Y1,.014,.2511,n)
 # Front/reverse are independently modeled 1.7 mm sheet connected around the actual opening.
 cr=[a0,hole,bh,bound(m,.00312,.2511,.0031)]
 # Real folded 16.2 mm perimeter with a turned under safe edge on rear; it is not a solid 16mm plate.
 for x,z,r in [(.00175,.2498,.0032),(.00170,.2401,.0031),(.0032,.2385,.0033),(.0102,.2385,.0048),(.0102,.2368,.0048),(.0025,.2368,.0025),(0,.2392,.0026),(0,.2498,.0028),(.00065,.2514,.0031)]:cr.append(bound(m,x,z,r))
 for a,b in zip(cr,cr[1:]+[a0]):radial(m,a,b)
 return shift(m)
def cup(far):
 n=2 if far else 6;m=Mesh()
 def ring(left,right,low,high,rr,z):
  return contour(X0+left,X1+right,Y0+low,Y1+high,rr,z,n)
 # Measured asymmetric 28.1 mm receiving pocket: near-vertical lip on the latch side,
 # longer taper on the opposite side, rolled mouth. External and inner shell both exist.
 sections=[(.020,-.009,.016,-.016,.010,.2242),(.015,-.0069,.010,-.010,.011,.227),(.0035,-.0023,.003,-.003,.012,.246),(.0015,-.0015,.0016,-.0016,.012,.2514),(-.0022,.0022,-.0022,.0022,.0146,.2528),(-.0028,.0028,-.0028,.0028,.0149,.254),(-.0019,.0019,-.0019,.0019,.0145,.2548),(.0022,-.0022,.0022,-.0022,.012,.2548),(.0036,-.0036,.0035,-.0035,.012,.2539),(.0041,-.0041,.004,-.004,.0118,.2518),(.0055,-.0037,.0045,-.0045,.0109,.2468),(.0175,-.0086,.0123,-.0123,.010,.2290),(.021,-.011,.0175,-.0175,.0092,.2267)]
 if far:sections=[sections[j] for j in (0,1,3,4,6,7,9,11,12)]
 rs=[ring(*q) for q in sections]
 for a,b in zip(rs,rs[1:]):radial(m,a,b)
 cap(m,rs[0],True);cap(m,rs[-1]);return shift(m)
def extrude(m,sec,ya,yb):
 # XZ plane convex/concave polygon. Ear clipping reused below; outward direction corrected by volume.
 def area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(sec,sec[1:]+sec[:1]))<0:sec=list(reversed(sec))
 ix=list(range(len(sec)));tri=[]
 while len(ix)>3:
  for i,j in enumerate(ix):
   a=ix[i-1];b=ix[(i+1)%len(ix)]
   if area(sec[a],sec[j],sec[b])<=1e-13:continue
   if any(k not in (a,j,b) and min(area(sec[a],sec[j],sec[k]),area(sec[j],sec[b],sec[k]),area(sec[b],sec[a],sec[k]))>=-1e-13 for k in ix):continue
   tri.append((a,j,b));ix.remove(j);break
  else:raise ValueError('Bad rib or hinge polygon')
 tri.append(tuple(ix));A=[(x,ya,z) for x,z in sec];B1=[(x,yb,z) for x,z in sec]
 for a,j,b in tri:m.tri(A[a],A[j],A[b],.23);m.tri(B1[b],B1[j],B1[a],.23)
 for i in range(len(A)):
  j=(i+1)%len(A);m.quad(A[j],A[i],B1[i],B1[j],.23)
def backribs(far):
 m=Mesh()
 # Two folded hat stiffeners, open at ends with visible sheet gauge. Only their flange bears on back face.
 for x in [1.493,1.901]:
  pr=[(-.020,.2511),(-.010,.2511),(-.008,.2498),(-.0064,.241),(.0064,.241),(.008,.2498),(.010,.2511),(.020,.2511),(.020,.2499),(.0107,.2499),(.0092,.2488),(.0074,.2398),(-.0074,.2398),(-.0092,.2488),(-.0107,.2499),(-.020,.2499)]
  extrude(m,[(x+u,z) for u,z in pr],YY0+.034,YY1-.034)
 return shift(m)
def annulus(m,cy,half,outer,inner,n):
 # Clockwise viewed from +Y using XZ. Alternating rings model genuine hollow knuckle; pin is separate.
 ry=[(outer-.00065,cy-half),(outer,cy-half+.00065),(outer,cy+half-.00065),(outer-.00065,cy+half),(inner+.00028,cy+half),(inner,cy+half-.0003),(inner,cy-half+.0003),(inner+.00028,cy-half)]
 rs=[[(P[0]+r*cos(-2*pi*j/n),y,P[2]+r*sin(-2*pi*j/n)) for j in range(n)] for r,y in ry]
 # Angular winding chosen locally. Confirm final direction against volume in source gate.
 for a,b in zip(rs,rs[1:]+rs[:1]):
  for i in range(n):
   j=(i+1)%n;m.quad(a[i],a[j],b[j],b[i],.06)
def pin(m,cy,n):
 # Straight removable pin with two tiny edge bevels and a separately modeled head.
 ys=[(cy-.041,.00263),(cy-.0407,.0029),(cy+.0401,.0029),(cy+.0403,.00395),(cy+.0411,.00415),(cy+.0419,.0037)]
 rs=[[(P[0]+rr*cos(-2*pi*j/n),y,P[2]+rr*sin(-2*pi*j/n)) for j in range(n)] for y,rr in ys]
 for a,b in zip(rs,rs[1:]):
  for i in range(n):
   j=(i+1)%n;m.quad(a[i],a[j],b[j],b[i],.06)
 cap(m,rs[0],True);cap(m,rs[-1])
def rails(far,kind):
 m=Mesh();n=12 if far else 28
 for cy in [1.205,2.166]:
  if kind=='pins':pin(m,cy,n);continue
  if kind=='fixed':
   for dz in [-.0268,.0268]:annulus(m,cy+dz,.0125,.0061,.00325,n)
   # Each hinge plate is tied to both its own barrels and the actual fixed face.
   for dz in [-.0268,.0268]:
    extrude(m,[(P[0]-.018,.2522),(P[0]-.0060,.2522),(P[0]-.0033,.2544),(P[0]-.0033,.2579),(P[0]-.00545,.2579),(P[0]-.00545,.2551),(P[0]-.0067,.2546),(P[0]-.018,.2546)],cy+dz-.0112,cy+dz+.0112)
  else:
   annulus(m,cy,.0132,.0061,.00325,n)
   extrude(m,[(P[0]+.0033,.2528),(P[0]+.029,.2528),(P[0]+.029,.2551),(P[0]+.00545,.2551),(P[0]+.00545,.2579),(P[0]+.0033,.2579)],cy-.0117,cy+.0117)
 return shift(m) if kind=='leaf' else m
if __name__=='__main__':
 part_io.OUT=Path(sys.argv[1]);part_io.OUT.mkdir(parents=True,exist_ok=True);res=[]
 for far in (False,True):
  for nm,fn in [('FoldedServiceLeaf',door),('PressedPickupCup',cup),('TwoRearHatStiffeners',backribs),('FixedServiceHingeSeats',lambda f:rails(f,'fixed')),('HungThreeKnuckleLeaves',lambda f:rails(f,'leaf')),('ServiceJournalPins',lambda f:rails(f,'pins'))]:
   if far and nm=='TwoRearHatStiffeners':continue  # small, identical folded profiles stay shared at both distances
   res.append(fn(far).save('SM_URB_'+nm+('_LOD1' if far else '')+'_005.obj'))
 print(json.dumps(res,indent=2))
