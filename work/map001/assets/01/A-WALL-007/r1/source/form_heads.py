"""Two independent, genuinely offset precast head hoods. Broad cap, quirk, molded drip throating and asymmetric
bearings on masonry, not a normal-map line. Reuses the qualified sill tool's cross-section routines; no copied mesh."""
from pathlib import Path
import sys,hashlib,math,json
helper=Path(__file__).with_name('form_weathering.py');txt=helper.read_text();exec(txt[:txt.index('report={')]);head_profile=[
 (.2375,0.,.0020),(.260,0.,.0011),(.263,.0065,.0009),(.268,.0065,.0011),(.2705,0.,.0015),
 (.2770,.0015,.0009),(.2880,.0130,.0015),(.298,.0180,.0020),(.3035,.025,.0022),
 (.3035,.034,.0011),(.2955,.041,.0010),(.2915,.059,.0018),(.285,.065,.0019),(.282,.103,.0021),
 (.278,.113,.0022),(.262,.1265,.0020),(.240,.128,.0017)]
def heads(far):
 m=io.Mesh();p=fillet(head_profile,1 if far else 3);sign=1 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))>0 else -1;ar=[0.]
 for a,b in zip(p,p[1:]+p[:1]):ar.append(ar[-1]+math.dist(a,b))
 rows=[]
 for j,(a,b) in enumerate(openings):
  # Both receive deeper bearing toward the central pier; the left and right overhangs are not generic symmetry.
  left=.073 if j==0 else .128;right=.122 if j==0 else .076;lo=a-left;hi=b+right;z0=2.4515
  def v(x,amp,i):
   z,y=p[i];return (x,z0+.063+(y-.063)*amp,.2375+(z-.2375)*amp)
  span=[(lo,.955),(lo+.0028,1.)]+[(lo+(hi-lo)*k/(5 if not far else 2),1.) for k in range(1,5 if not far else 2)]+[(hi-.0028,1.),(hi,.955)]
  for (x,k),(s,t) in zip(span,span[1:]):
   for i,(z,y) in enumerate(p):
    n=(i+1)%len(p);zz,yy=p[n];quad(m,[v(x,k,i),v(s,t,i),v(s,t,n),v(x,k,n)],[(x/2,ar[i]/2),(s/2,ar[i]/2),(s/2,ar[i+1]/2),(x/2,ar[i+1]/2)],(0,-sign*(zz-z),sign*(yy-y)))
  for (x,k),sg in [(span[0],-1),(span[-1],1)]:
   for ids in ears(p):
    pp=[v(x,k,i) for i in ids];tri(m,pp,[(pt[2]/2,pt[1]/2) for pt in pp],(sg,0,0))
  rows.append({'aperture':[a,b],'lintel':[lo,hi],'bearing_left_right_m':[left,right],'max_weather_hood_projection_beyond_outer_wall_m':.0535})
 nm='SM_URB_RidgemereOffsetWeatherHeads'+('_LOD1' if far else '')+'_007.obj';r=m.save(nm);f=out/nm;s=f.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# A-WALL-007 originally constructed offset residential head hoods, metre-native');f.write_text(s)
 return {**r,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'units':rows}
receipt.write_text(json.dumps({n:heads(f) for n,f in [('Near',False),('Far',True)]},indent=2)+'\n')
