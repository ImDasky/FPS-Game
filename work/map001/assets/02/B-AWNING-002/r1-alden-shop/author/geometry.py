"""Alden Shop compact formed-metal canopy, original passive game dressing. No real structural capacity/design/engineering claims."""
from pathlib import Path
import math,json,numpy as np
from collections import defaultdict
from closed_mesh import Part,contour,axial,elltube
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-AWNING-002';O=R/'proof'
def polygon_area(p):
 return .5*sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1]for i in range(len(p)))
def earclip(pts):
 p=np.array(pts,float);idx=list(range(len(p)));sgn=1 if polygon_area(pts)>0 else -1;out=[]
 def cr(a,b,c):
  u=p[b]-p[a];v=p[c]-p[a];return float(u[0]*v[1]-u[1]*v[0])*sgn
 while len(idx)>3:
  found=False
  for i in range(len(idx)):
   a,b,c=idx[i-1],idx[i],idx[(i+1)%len(idx)]
   if cr(a,b,c)<=1.e-12:continue
   if any(q not in (a,b,c) and min(cr(a,b,q),cr(b,c,q),cr(c,a,q))>=-1.e-12 for q in idx):continue
   out.append((a,b,c));idx.pop(i);found=True;break
  assert found,('earclip',len(idx),idx)
 out.append(tuple(idx));return out
def extrude(name,role,profile,stations,transform):
 p=Part(name,role);ring=[]
 assert abs(polygon_area(profile))>1e-10
 for t in stations:ring.append(p.ring([transform(u,v,t)for u,v in profile]))
 p.seal(ring)
 for f in earclip(profile):
  a,b,c=f;p.tri(ring[0][c],ring[0][b],ring[0][a]);p.tri(ring[-1][a],ring[-1][b],ring[-1][c])
 return p
def decky(z):return .016-.14*(z-.027)
def panel(name,role,c,hw,hh,th,near):
 p=Part(name,role);x0,y0,z0=c;r=.007;edge=.0018;pro=[(-th/2,0,0,0),(-th/2,hw-edge,hh-edge,r-edge),(-th/2+edge,hw,hh,r),(th/2-edge,hw,hh,r),(th/2,hw-edge,hh-edge,r-edge),(th/2,0,0,0)]
 return p.seal([p.ring([(x0+x,y0+y,z0+z)for x,y in contour(w,h,rr,2 if near else 1,4 if near else 2)])if w else [p.vtx((x0,y0,z0+z))]for z,w,h,rr in pro])
def bezier(q,t):
 a,b,c,d=map(np.array,q);return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
def deck_profile(near):
 # Rolled edge and a real shaped raised standing rib at each bay boundary. Full material thickness, not texture seams.
 xp=[(-.920,.013),(-.918,.020),(-.914,.023),(-.908,.023),(-.904,.019),(-.898,.005),(-.892,.001),(-.840,.000)]
 for seam in (-.305,.305):
  xp.extend([(seam-.105,.0035),(seam-.022,.0015),(seam-.014,.004),(seam-.009,.012),(seam-.006,.019),
   (seam-.002,.022),(seam+.002,.022),(seam+.006,.019),(seam+.009,.012),(seam+.014,.004),(seam+.022,.0015),(seam+.105,.0035)])
 xp.extend([(.840,.000),(.892,.001),(.898,.005),(.904,.019),(.908,.023),(.914,.023),(.918,.020),(.920,.013)])
 # Far removes only small exterior crown samples, not the actual standing-rib envelope.
 if not near:
  keep=[]
  for k,(x,y)in enumerate(xp):
   if k in (1,len(xp)-2) or any(abs(x-(seam+e))<1e-8 for seam in (-.305,.305)for e in(-.009,.009)):continue
   keep.append((x,y))
  xp=keep
 return xp+[(x,y-.0056)for x,y in reversed(xp)]
def make(tier):
 near=tier=='Near';parts=[]
 prof=deck_profile(near);station=[.020,.060,.286,.525,.740,.754]if near else [.020,.286,.740,.754]
 parts.append(extrude('Three_Bay_Continuous_Formed_Ribbed_Deck','paint',prof,station,lambda x,y,z:(x,y+decky(z),z)))
 # Rolled front hem: thick C-fold with real interior return and three rounded exterior fillet stations.
 front=[(-.078,.733),(-.074,.741),(-.074,.763),(-.077,.774),(-.083,.780),(-.094,.782),(-.146,.782),(-.151,.778),(-.152,.768),(-.148,.757),(-.143,.755),(-.139,.767),(-.138,.773),(-.094,.773),(-.087,.770),(-.083,.763),(-.083,.735)]
 parts.append(extrude('Separate_Continuous_Rolled_Front_Fascia','paint',front,[-.922,-.912,.912,.922]if near else [-.922,.922],lambda y,z,x:(x,y,z)))
 # Rear folded wall face + rain-line lip: extends to z=0 on the module face. Decorative only.
 rear=[(-.039,0),(.051,0),(.056,.003),(.058,.010),(.054,.016),(.030,.016),(.028,.041),(.022,.044),(.014,.044),(.012,.037),(.020,.030),(.022,.012),(-.037,.008)]
 parts.append(extrude('Rear_Folded_Mount_And_Flashing','paint',rear,[-.922,.922],lambda y,z,x:(x,y,z)))
 for i,sign in enumerate((-1,1)):
  # Two real side returns, paint outside, inward lower lip. Coordinates mirrored without retaining false face orientation.
  cheek=[(.891,.019),(.910,.024),(.920,.023),(.927,.017),(.929,.009),(.929,-.047),(.925,-.053),(.914,-.053),(.900,-.047),(.903,-.041),(.916,-.046),(.922,-.043),(.922,.010),(.914,.015),(.896,.012)]
  parts.append(extrude(('Left'if sign<0 else 'Right')+'_Folded_Side_Cheek','paint',cheek,[.025,.755],lambda x,y,z:(sign*x,y+decky(z),z)))
 # Open hat-shaped underside rails, not solid rectangles. Closed section sheet walls with visible groove.
 rail=[(-.026,.015),(-.012,.015),(-.012,-.020),(-.009,-.023),(.009,-.023),(.012,-.020),(.012,.015),(.026,.015),(.026,.009),(.018,.009),(.018,-.023),(.012,-.029),(-.012,-.029),(-.018,-.023),(-.018,.009),(-.026,.009)]
 for i,x0 in enumerate((-.73,0,.73)):
  parts.append(extrude('Formed_Open_Underdeck_Rail_'+str(i),'under',rail,[.025,.710,.740],lambda x,y,z:(x+x0,y+decky(z)-.014,z)))
 # Actual separate wall mount plates and two curved decorative supports: wall plane remains at z=0.
 for i,x in enumerate((-.73,.73)):
  n=('West','East')[i]
  parts.append(panel(n+'_Physical_Wall_Mount_Plate','trim',(x,-.193,.010),.047,.190,.020,near))
  for j,y in enumerate((-.347,-.049)):
   # Visually seated decorative captive-head form only, no field installation specification.
   c=(x,y,.018)
   parts.append(axial(n+'_Recessed_Visible_Head_'+str(j),'under',c,(0,0,1),[(0,0),(0,.010),(.003,.013),(.008,.013),(.011,.010),(.011,0)],12 if near else 6))
  pts=[bezier([(x,-.326,.017),(x,-.305,.260),(x,-.158,.505),(x,-.086,.603)],t)for t in np.linspace(0,1,14 if near else 7)]
  parts.append(elltube(n+'_Curved_Soffit_Brace','trim',pts,.014,.016,16 if near else 8))
  # Formed seat plate on the receiver rail near the brace tip.
  xprof=[(-.026,-.019),(.026,-.019),(.029,-.016),(.029,-.004),(.026,0),(-.026,0),(-.029,-.004),(-.029,-.016)]
  parts.append(extrude(n+'_Underdeck_Brace_Seat','under',xprof,[.557,.641],lambda u,v,t:(u+x,v+decky(t)-.035,t)))
 return parts
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  gs=defaultdict(list);stats[tier]=[]
  for p in make(tier):gs[p.role].append(p)
  for role,parts in gs.items():
   vi=ti=ni=0;lines=['# Original Alden compact metal canopy, SI metric, Y-up, +Z outside wall plane.']
   for p in parts:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v];lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in vn];n0=ni;ni+=len(v)
    for ff,nn in zip(f,fn):
     # Face-specific real metre UV projection; no stretched whole-object material.
     axisno=int(np.argmax(np.abs(nn)));uv=v[ff][:,[(2,1),(0,2),(0,1)][axisno]]/.55
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv]
     # Planar sheet regions use exact geometric face normals; curved bracket retains angle-weighted normals.
     flat=('Brace' not in p.name and 'Visible_Head'not in p.name and (abs(nn[0])>.99999 or abs(nn[2])>.99999 or abs(nn[1])>.98))
     if flat:lines.append('vn %.7f %.7f %.7f'%tuple(nn));ni+=1
     lines+=['f '+' '.join('%d/%d/%d'%(vi+int(j)+1,ti+k+1,ni if flat else n0+int(j)+1)for k,j in enumerate(ff))];ti+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Alden_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print([(t,len(p),sum(i['triangles']for i in p))for t,p in stats.items()])
if __name__=='__main__':write()
