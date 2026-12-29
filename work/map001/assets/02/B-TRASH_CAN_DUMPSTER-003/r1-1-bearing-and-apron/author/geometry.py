"""Quenby Yard | original static civilian game furniture. Native metre Y-up near/far editable mesh sources. Run in Python with NumPy."""
import numpy as np, math, json, hashlib
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]; PROD=ROOT/'production'; A=PROD/'Map001/Props/B-TRASH_CAN_DUMPSTER-003';PROOF=ROOT/'proof'
def sat(x):return min(1.,max(0.,x))
def smooth(a,b,x):
 s=sat((x-a)/(b-a));return s*s*(3-2*s)
def hump(c,width,x):
 t=abs(x-c)/width
 return .5+.5*math.cos(math.pi*t) if t<1 else 0.
class Part:
 def __init__(self,n,role):self.name=n;self.role=role;self.v=[];self.f=[]
 def vtx(self,p):self.v.append(tuple(p));return len(self.v)-1
 def ring(self,p):return [self.vtx(q) for q in p]
 def tri(self,i,j,k):
  if len({i,j,k})==3:self.f.append([i,j,k])
 def between(self,a,b):
  if len(a)==1:
   for i in range(len(b)):self.tri(a[0],b[(i+1)%len(b)],b[i])
  elif len(b)==1:
   for i in range(len(a)):self.tri(a[i],a[(i+1)%len(a)],b[0])
  else:
   assert len(a)==len(b)
   for i in range(len(a)):
    j=(i+1)%len(a);self.tri(a[i],a[j],b[j]);self.tri(a[i],b[j],b[i])
 def seal(self,rings,loop=False):
  for a,b in zip(rings,rings[1:]):self.between(a,b)
  if loop:self.between(rings[-1],rings[0])
  return self
 def compute(self):
  v=np.asarray(self.v,dtype=float);f=np.array(self.f);vv=v[f];cp=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);length=np.linalg.norm(cp,axis=1)
  assert np.min(length)>1.e-12,(self.name,'degenerate',np.min(length))
  vol=(vv[:,0]*np.cross(vv[:,1],vv[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];cp=-cp;vol=-vol
  assert vol>1e-10,(self.name,'volume',vol)
  edge=defaultdict(list)
  for a,b,c in f:
   for i,j in ((a,b),(b,c),(c,a)):edge[tuple(sorted((int(i),int(j))))].append(i>j)
  assert all(len(x)==2 and x[0]!=x[1] for x in edge.values()),self.name
  normals=cp/length[:,None];vn=np.zeros_like(v)
  # Angle rather than area weighted to avoid triangle-fan skew on a formed panel.
  for corner in (0,1,2):
   va,vb,vc=v[f[:,corner]],v[f[:,(corner+1)%3]],v[f[:,(corner+2)%3]]
   u=vb-va;w=vc-va;ang=np.arccos(np.clip(np.sum(u*w,axis=1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(w,axis=1)),-1,1));np.add.at(vn,f[:,corner],normals*ang[:,None])
  ln=np.linalg.norm(vn,axis=1);assert min(ln)>1e-6;vn/=ln[:,None]
  return v,f,normals,vn,dict(name=self.name,role=self.role,vertices=len(v),triangles=len(f),closed_edges=len(edge),euler=len(v)-len(edge)+len(f),volume_m3=vol,minimum=v.min(axis=0).round(6).tolist(),maximum=v.max(axis=0).round(6).tolist())
def contour(w,d,r,ns,na):
 """Rounded rectangle with fixed indexed corresponding straights/fillets at all scales; x,z plane, front +z."""
 z=[]
 for i,(cx,cz,begin) in enumerate(((w-r,d-r,0),(-w+r,d-r,90),(-w+r,-d+r,180),(w-r,-d+r,270))):
  for k in range(na):
   th=math.radians(begin+90*k/na);z.append((cx+r*math.cos(th),cz+r*math.sin(th)))
  th=math.radians(begin+90);a=np.array((cx+r*math.cos(th),cz+r*math.sin(th)))
  other=(((-w+r,d),( -w,-d+r),(w-r,-d),(w,d-r)))[i];b=np.array(other)
  for k in range(ns):z.append(tuple(a+(b-a)*k/ns))
 return z
def translate_box_levels(name,role,c,levels,ns,na):
 p=Part(name,role);x0,y0,z0=c;rr=[]
 for y,w,d,r in levels:rr.append(p.ring([(x0+x,y0+y,z0+z) for x,z in contour(w,d,r,ns,na)]) if w>0 else [p.vtx((x0,y0+y,z0))])
 return p.seal(rr)
def cubicshell(tier):
 near=tier=='Near'; ns,na=(22,7) if near else (7,3)
 p=Part('01_Drafted_shell_with_recessed_front_and_wheel_wells','body')
 def outer(y,w,d,rad):
  cz=.019-.010*smooth(.08,.88,y)
  yz=smooth(.19,.31,y)*(1-smooth(.69,.875,y));well=(1-smooth(.157,.292,y));out=[]
  for x,z in contour(w,d,rad,ns,na):
   xn=abs(x)/w;zn=z/d;side=smooth(.70,.97,xn);front=smooth(.63,.98,zn)
   # Wheel wells taper independently above the tyre; a two-level front molded flute and a diagonal side channel.
   wheel=.050*well*(1-smooth(-.13,-.077,z))*side
   front_relief=yz*front*(.013*hump(.125+.025*smooth(.24,.76,y),.083,abs(x))+.005*hump(0,.065,x))
   side_relief=yz*side*(.009*hump(-.061+.083*smooth(.22,.78,y),.077,z)+.005*hump(.132,.060,z))
   x-=math.copysign(wheel+side_relief,x);z-=front_relief
   out.append((x,y,z+cz))
  return out
 ylevels=[(.028,.196,.218,.040),(.030,.203,.225,.043),(.036,.210,.234,.048),(.048,.213,.237,.051),(.067,.214,.239,.052),(.094,.215,.241,.052),(.134,.218,.244,.053),(.166,.218,.246,.054),(.197,.222,.248,.055),(.227,.225,.253,.055),(.263,.228,.256,.055),(.304,.232,.259,.056),(.387,.240,.265,.055),(.515,.249,.272,.053),(.657,.257,.279,.052),(.753,.264,.284,.050),(.801,.265,.286,.050),(.843,.268,.287,.049),(.881,.271,.289,.048),(.909,.273,.290,.046),(.921,.2735,.291,.044),(.928,.2715,.289,.044)]
 if not near:ylevels=[row for i,row in enumerate(ylevels) if i in (0,4,7,9,11,14,17,21)]
 rr=[[p.vtx((0,.028,.019))]]+[p.ring(outer(*row)) for row in ylevels]
 if not near:
  # Closed lid occludes the entire lip-side return, cavity and bottom inner panel. Far retains the exterior profile and closes under the real lid.
  rr.append([p.vtx((0,ylevels[-1][0],.009))]);return p.seal(rr)
 for y,w,d,rad in reversed(ylevels):
  yy=y if y>.88 else y+.004
  rr.append(p.ring([(x*.974,yy,z*.974) for x,unused,z in outer(y,w,d,rad)]))
 rr.append([p.vtx((0,.032,.019))]);return p.seal(rr)
def collar(near):
 n,a=(12,7) if near else (2,2);p=Part('02_Continuous_overrolled_bin_mouth_with_drip_return','body')
 rr=[]
 for y,w,d,r in [( .902,.270,.288,.047),(.904,.276,.294,.049),(.908,.282,.299,.051),(.914,.286,.302,.053),(.926,.286,.302,.053),(.932,.283,.300,.052),(.934,.279,.297,.051),(.934,.269,.286,.048),(.931,.267,.284,.047),(.909,.268,.285,.047)]:
  if near or y in (.902,.908,.926,.934,.909):rr.append(p.ring([(x,y,z+.009) for x,z in contour(w,d,r,n,a)]))
 return p.seal(rr,True)
def lid(near):
 p=Part('03_Dished_lid_real_finger_scoop_and_twin_molded_rails','lid');n,a=(26,8) if near else (6,3)
 rr=[];w=.284;d=.302;cz=.008;rad=.0525
 def top(x,z):
  # Continuous radial skin. A broad crown, two raised load rails, and a genuinely concave thumb dish under a formed nose.
  u=x/w;v=z/d; crown=.030*(max(0,1-u*u)**.83)*(max(0,1-v*v)**.88)
  rails=.013*(hump(.133+.014*v,.048,abs(x)))*(1-smooth(.64,.94,abs(v)))
  cup=.023*hump(.208,.067,z)*hump(0,.125,x)
  return .944+crown+rails-cup
 # Outside skirt flows up onto rounded edge, across crown, then returns along a closed inner panel.
 for y,W,D,rad2 in [(.922,.281,.299,.053),(.922,.286,.304,.052),(.926,.290,.307,.055),(.935,.290,.307,.055),(.942,.287,.305,.054)]:
  rr.append(p.ring([(x,y,z+cz) for x,z in contour(W,D,rad2,n,a)]))
 for s in np.linspace(1,.035,29 if near else 6):
  rr.append(p.ring([(x,top(x,z),z+cz) for x,z in contour(w*s,d*s,rad*s,n,a)]))
 rr.append([p.vtx((0,top(0,0),cz))]);p.seal(rr)
 bottom=[[p.vtx((0,.925,cz))],p.ring([(x,.925,z+cz) for x,z in contour(.275,.292,.050,n,a)]),rr[0]];p.seal(bottom)
 return p
def axial(name,role,center,axis,profile,n,close=False,flatten=False):
 p=Part(name,role);c=np.array(center);u=np.array(axis,dtype=float);u/=np.linalg.norm(u)
 v=np.array((0.,1,0)) if abs(u[1])<.8 else np.array((0.,0,1));v-=u*np.dot(v,u);v/=np.linalg.norm(v);w=np.cross(u,v);rr=[]
 for t,r in profile:
  if r==0:rr.append([p.vtx(c+t*u)]);continue
  q=[]
  for j in range(n):
   th=2*math.pi*j/n;pt=c+t*u+r*(math.cos(th)*v+math.sin(th)*w)
   if flatten:pt[1]=max(0.,pt[1])
   q.append(pt)
  rr.append(p.ring(q))
 return p.seal(rr,close)
def elltube(name,role,points,rx,ry,sides=12):
 p=Part(name,role);pts=np.array(points);rr=[]
 for i,pt in enumerate(pts):
  u=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)];u/=np.linalg.norm(u);v=np.array((1.,0,0))
  if abs(np.dot(u,v))>.85:v=np.array((0.,1,0))
  v-=u*np.dot(v,u);v/=np.linalg.norm(v);w=np.cross(u,v)
  rr.append(p.ring([pt+rx*math.cos(2*math.pi*j/sides)*v+ry*math.sin(2*math.pi*j/sides)*w for j in range(sides)]))
 return p.seal([[p.vtx(pts[0])]]+rr+[[p.vtx(pts[-1])]])
def cap_fan2(yz):
 a=np.asarray(yz);n=len(a);ids=list(range(n));cc=np.cross(np.column_stack((a,np.zeros(n))),np.column_stack((np.roll(a,-1,axis=0),np.zeros(n)))).sum(axis=0)[2];orient=1 if cc>0 else -1
 def ar(q,w,e):return orient*((w[0]-q[0])*(e[1]-q[1])-(w[1]-q[1])*(e[0]-q[0]))
 tris=[]
 while len(ids)>3:
  found=False
  for j,i in enumerate(ids):
   u,v=ids[j-1],ids[(j+1)%len(ids)]
   if ar(a[u],a[i],a[v])<1e-10:continue
   if any(ar(a[u],a[i],a[k])>=-1e-11 and ar(a[i],a[v],a[k])>=-1e-11 and ar(a[v],a[u],a[k])>=-1e-11 for k in ids if k not in (u,i,v)):continue
   tris.append((u,i,v));ids.pop(j);found=True;break
  assert found,'cap polygon not ear-clippable'
 tris.append(tuple(ids));return tris
def swept_yz(name,role,sections,yz):
 p=Part(name,role);rr=[]
 for x,w,d,dz in sections:
  q=np.asarray(yz);cy=np.mean(q[:,0]);lo=np.min(q[:,1])
  ring=p.ring([(x,cy+(y-cy)*w,lo+(z-lo)*d+dz)for y,z in q]);rr.append(ring)
 p.seal(rr)
 for i,j,k in cap_fan2(yz):p.tri(rr[0][k],rr[0][j],rr[0][i]);p.tri(rr[-1][i],rr[-1][j],rr[-1][k])
 return p
def make(tier):
 near=tier=='Near';parts=[cubicshell(tier),collar(near),lid(near)];ns=52 if near else 20
 # A load-returning front molded apron rather than a painted line. Cross-sections have a genuine re-entrant, open underside; end returns feather back into the parent shell.
 apron=[(.860,.290),(.860,.297),(.857,.302),(.851,.312),(.849,.320),(.846,.3235),(.842,.3245),(.811,.3235),(.803,.3225),(.800,.3205),(.801,.3175),(.807,.3155),(.837,.3145),(.841,.3135),(.844,.3095),(.848,.298),(.847,.290)]
 secs=[(-.207,.44,.14,-.002),(-.203,.69,.47,-.001),(-.195,.91,.83,0),(-.181,1.,1.,0),(-.130,1.,1.,0),(.130,1.,1.,0),(.181,1.,1.,0),(.195,.91,.83,0),(.203,.69,.47,-.001),(.207,.44,.14,-.002)]
 parts.append(swept_yz('04_Front_integrally_molded_pickup_apron_and_open_underlip','body',secs,apron))
 # Three shorter tapering webs under the return make the apron plausible without repeatedly filling its negative space.
 gyz=[(.839,.294),(.843,.298),(.842,.315),(.836,.317),(.829,.315),(.816,.306),(.785,.295),(.773,.293),(.773,.288),(.819,.290)]
 for gi,gx in enumerate([-.158,0.,.158]):
  parts.append(swept_yz('04b_Return_web_'+str(gi+1),'body',[(gx-.005,.84,.86,0),(gx-.0039,1,1,0),(gx+.0039,1,1,0),(gx+.005,.84,.86,0)],gyz))

 for side in (-1,1):
  tag='L' if side<0 else 'R'; x=.241*side;cy=.107;z=-.213
  # Hollow stepped bearing shoulders seat inside each molded wheel well, rather than leaving an exposed unsupported axle between the shell and wheel. The wheel may turn clear of the stationary solid body.
  parts.append(axial(tag+'_Molded_axle_bearing_pod','body',(side*.185,cy,z),(side,0,0),[(-.060,.0084),(-.060,.034),(-.055,.042),(-.044,.047),(-.027,.048),(-.010,.044),(.008,.032),(.017,.024),(.024,.021),(.027,.018),(.027,.013),(.034,.0125),(.034,.0084)],28 if near else 12,True))
  # Underbody gussets from closed bearing to folded lower return, not stray floating spokes.
  gy=[(.065,-.200),(.071,-.211),(.105,-.210),(.139,-.203),(.162,-.185),(.177,-.157),(.186,-.122),(.180,-.118),(.158,-.141),(.117,-.163),(.086,-.180)]
  sx=side*.188
  parts.append(swept_yz(tag+'_Axle_well_buttress','body',[(sx-.008,.87,.90,0),(sx-.005,1,1,0),(sx+.005,1,1,0),(sx+.008,.87,.90,0)],gy))

  # The tire's circular cheek is not represented by a black disk. It retains a recessed sidewall and bored inside at both LODs.
  prof=[(-.0255,.067),(-.0285,.069),(-.029,.078),(-.027,.081),(-.027,.090),(-.024,.099),(-.018,.104),(-.012,.107),(.012,.107),(.018,.104),(.024,.099),(.027,.090),(.027,.081),(.029,.078),(.0285,.069),(.0255,.067)]
  if not near:prof=[prof[k] for k in (0,1,3,5,7,8,10,12,14,15)]
  parts.append(axial(tag+'_Solid_rubber_tire_with_recessed_cheeks','tire',(x,cy,z),(side,0,0),prof,ns,True,True))
  parts.append(axial(tag+'_Molded_open_rim','lid',(x,cy,z),(side,0,0),[(-.024,.056),(-.025,.061),(-.025,.067),(-.022,.070),(.022,.070),(.026,.068),(.026,.059),(.022,.056)],ns,True))
  for k in range(5):
   th=2*math.pi*k/5+.25
   def P(rad,lag,offset):return (x+side*offset,cy+rad*math.cos(th+lag),z+rad*math.sin(th+lag))
   pts=[P(.014,-.12,.010),P(.028,-.08,.012),P(.044,.04,.013),P(.060,.13,.011)]
   parts.append(elltube(tag+'_Web_spoke_'+str(k+1),'lid',pts,.006,.008,8 if near else 6))
  parts.append(axial(tag+'_Bored_hub','lid',(x,cy,z),(side,0,0),[(-.024,.008),(-.024,.020),(-.019,.025),(.012,.026),(.021,.023),(.023,.014),(.023,.008)],24 if near else 12,True))
  parts.append(axial(tag+'_Rolled_steel_axle_end','zinc',(x,cy,z),(side,0,0),[(.017,0),(.017,.010),(.019,.0118),(.026,.0118),(.029,.009),(.029,0)],20 if near else 10))
  # Closed front feet with shallow fulcrum skids, real four contacts with the two tyres.
  parts.append(translate_box_levels(tag+'_Forefoot_contact_skid','body',(side*.151,0,.196),[(0,0,0,0),(0,.022,.030,.009),(.002,.026,.034,.010),(.011,.027,.034,.012),(.022,.026,.032,.011),(.043,.024,.029,.012),(.043,0,0,0)],3 if near else 1,4 if near else 2))
  # Continuous rounded section side arm from rear shoulder to the clear hand opening.
  pts=[(side*.175,.882,-.253),(side*.175,.902,-.272),(side*.175,.928,-.285),(side*.175,.951,-.298),(side*.175,.966,-.316),(side*.175,.970,-.332)]
  parts.append(elltube(tag+'_Rear_recessed_draw_handle_yoke','body',pts,.017,.014,16 if near else 8))
  # Hinge barrels stop short of either end of the actual game pin and have a real through-bore.
  parts.append(axial(tag+'_Shell_hinge_barrel','body',(side*.176,.936,-.283),(1,0,0),[(-.026,.008),(-.026,.019),(-.023,.022),(.023,.022),(.026,.019),(.026,.008)],24 if near else 12,True))
  parts.append(axial(tag+'_Lid_hinge_knuckle','lid',(side*.123,.936,-.283),(1,0,0),[(-.024,.008),(-.024,.018),(-.021,.020),(.021,.020),(.024,.018),(.024,.008)],24 if near else 12,True))
  parts.append(axial(tag+'_Hinge_pin','zinc',(side*.15,.936,-.283),(1,0,0),[(-.055,0),(-.055,.006),(-.053,.0076),(.053,.0076),(.055,.006),(.055,0)],14 if near else 8))
 parts.append(axial('Rear_recessed_handle_spanning_open_finger_space','body',(0,.970,-.331),(1,0,0),[(-.190,0),(-.190,.009),(-.186,.015),(-.175,.016),(-.142,.016),(-.131,.0148),(.131,.0148),(.142,.016),(.175,.016),(.186,.015),(.190,.009),(.190,0)],28 if near else 12))
 parts.append(axial('Continuous_nonfunctional_roller_axle','zinc',(0,.107,-.213),(1,0,0),[(-.262,0),(-.262,.0076),(.262,.0076),(.262,0)],16 if near else 8))
 return parts
def write():
 import shutil
 (A/'meshes').mkdir(parents=True,exist_ok=True);PROOF.mkdir(parents=True,exist_ok=True); stats={}
 for tier in ('Near','Far'):
  stats[tier]=[];roles=defaultdict(list)
  for p in make(tier):roles[p.role].append(p)
  for role,parts in roles.items():
   fp=A/'meshes'/f'SM_Quenby_{role}_{tier}.obj';out=['# Original Quenby Yard urban prop, metres, Godot Y-up, +Z front; distinct named editable mesh parts.']; vi=ti=0
   for p in parts:
    v,f,fn,vn,s=p.compute();stats[tier].append(s);out.append('o '+p.name)
    out+=['v %.7f %.7f %.7f'%tuple(row) for row in v];out+=['vn %.7f %.7f %.7f'%tuple(row) for row in vn]
    for ids,normal in zip(f,fn):
     ax=np.argmax(np.abs(normal));coord=[(2,1),(0,2),(0,1)][ax];uv=v[ids][:,coord]/(.34 if role in ('body','lid') else .18)
     for row in uv:out.append('vt %.6f %.6f'%tuple(row))
     out.append('f '+' '.join('%d/%d/%d'%(vi+int(idx)+1,ti+j+1,vi+int(idx)+1) for j,idx in enumerate(ids)));ti+=3
    vi+=len(v)
   fp.write_text('\n'.join(out)+'\n')
 (PROOF/'physical-geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print({t:dict(parts=len(s),triangles=sum(p['triangles'] for p in s),min=np.min([p['minimum'] for p in s],axis=0).tolist(),max=np.max([p['maximum'] for p in s],axis=0).tolist()) for t,s in stats.items()})
if __name__=='__main__':write()
