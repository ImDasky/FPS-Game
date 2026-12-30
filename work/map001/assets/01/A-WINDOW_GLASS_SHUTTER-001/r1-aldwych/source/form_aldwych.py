"""Aldwych original stationary exterior timber louvre leaves. Real individual profiles, physical openings, receiver-conformed decorative seats. Fictional static scene art only: no functioning locks, shutters, mechanisms, weather or safety engineering."""
from pathlib import Path
import math,json,sys,hashlib,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True);kernel,seats=map(Path,sys.argv[1:3]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(kernel)=='ff83c466803ab5a887381cae28b735e4106c9ea0d08f97c7040d9f676ca80fdd';sp=importlib.util.spec_from_file_location('AldwychKernel',kernel);K=importlib.util.module_from_spec(sp);sp.loader.exec_module(K);Q=json.loads(seats.read_text());assert len(Q['probes'])==64 and all(v[2]is not None for v in Q['probes']);samples={(round(x,6),round(y,6)):z for x,y,z in Q['probes']}
leaf=[(.67,.99),(1.80,2.12)];centers=[1.101+i*.065 for i in range(18)]
R={}
def octo(x0,x1,y0,y1,c):
 if c==0:return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
 return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
def prism_x(m,n,x0,x1,y0,y1,z0,z1,c):K.extrude(m,n,octo(y0,y1,z0,z1,c),x0,x1,lambda x,y,z:(x,y,z))
def prism_y(m,n,y0,y1,x0,x1,z0,z1,c):K.extrude(m,n,octo(x0,x1,z0,z1,c),y0,y1,lambda y,x,z:(x,y,z))
def cylinder(m,n,y0,y1,x,z,r,steps):
 p=[(x+r*math.cos(i*2*math.pi/steps),z+r*math.sin(i*2*math.pi/steps))for i in range(steps)]
 K.extrude(m,n,p,y0,y1,lambda y,x,z:(x,y,z))
def louvre(m,n,x0,x1,y,z,chip,far):
 angle=math.radians(36);p=np.array(octo(-.027,.027,-.0047,.0047,0 if far else .0014));rot=np.array([[math.cos(angle),-math.sin(angle)],[math.sin(angle),math.cos(angle)]])
 p=p@rot.T+np.array([y,z]);prof=len(p)
 if not chip or far:
  K.extrude(m,n,p.tolist(),x0,x1,lambda x,y,z:(x,y,z));return
 # Small real localized chipped lip at selected individual cast/wood edges. Source authored, deterministic not noise.
 fxs=[0,.34,.44,.50,.57,1.] if not far else [0,.44,.57,1.];v=[];F=[];U=[];S=[]
 for i,s in enumerate(fxs):
  q=p.copy()
  if 0<i<len(fxs)-1:
   d=max(0.,1-abs(s-.50)/.10)*.0019;ext=int(np.argmax(q[:,1]));q[ext,1]-=d;q[(ext-1)%prof,0]-=.0008*max(0.,1.-abs(s-.5)/.10)
  v.extend([(x0+(x1-x0)*s,a,b)for a,b in q])
 for k in range(len(fxs)-1):
  for i in range(prof):
   j=(i+1)%prof;a=k*prof+i;b=k*prof+j;c=(k+1)*prof+j;d=(k+1)*prof+i;F.extend([(a,b,c),(a,c,d)]);P=np.array(v);L=np.linalg.norm(P[a]-P[b]);W=np.linalg.norm(P[a]-P[d]);U.extend([[(0,0),(L/1.4,0),(L/1.4,W/1.4)],[(0,0),(L/1.4,W/1.4),(0,W/1.4)]]);S.extend([0,0])
 # end caps fan around actual interior points; orient to close component consistently
 for k in [0,len(fxs)-1]:
  cen=len(v);x=x0+(x1-x0)*fxs[k];v.append((x,y,z))
  for i in range(prof):
   a=k*prof+i;b=k*prof+(i+1)%prof;t=(cen,b,a)if k==0 else (cen,a,b);F.append(t);U.append(np.array(v)[list(t)][:,[1,2]]/1.4);S.append(0)
 m.add(v,F,U,S,n)
def write(m,name,stock=None):
 p=N/f'SM_URB_Aldwych{name}_001.obj';u=np.array(m.uv).reshape(-1,2)
 if stock=='wood':
  u=u*(1.4/.8)
  # independent member phases preserve exact fibre direction, stagger sampled appearance rather than repeating identical crop
  start=0
  for i,c in enumerate(m.c):
   count=c['triangles']*3;u[start:start+count]+=np.array([.169*(i%5),.271*(i%7)]);start+=count
  assert start==len(u)
 if stock=='metal':u=u*1.4/.064
 uv,ix=np.unique(np.round(u,8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original Aldwych stationary architectural leaf/seat mesh. Godot metres.\n')
  for q in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(q))
  for q in uv:f.write('vt %.8f %.8f\n'%tuple(q))
  s=None
  for k,v,sm in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=sm:s=sm;f.write('s '+('off'if not sm else str(sm))+'\n')
   f.write('f '+' '.join(f'{a+1}/{b+1}'for a,b in zip(k,v))+'\n')
 R[name]={'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
# Pivot is original wall's nominal outside datum +Z=.25; production geometry deliberately contains static installed left/right pair, not a duplicate inventory entry.
for tier,n in [('Near',16),('Far',10)]:
 far=tier=='Far';w=K.Mesh('Timber'+tier);s=K.Mesh('Slats'+tier);metal=K.Mesh('Hardware'+tier)
 for ix,(a,b) in enumerate(leaf):
  for k,(x0,x1) in enumerate([(a,a+.040),(b-.040,b)]):prism_y(w,f'leaf_{ix}_stile{k}',1,2.34,x0,x1,.292,.338,.0032 if not far else 0)
  for k,(y0,y1) in enumerate([(1.,1.07),(2.27,2.34)]):prism_x(w,f'leaf_{ix}_rail{k}',a+.04,b-.04,y0,y1,.292,.338,.0032 if not far else 0)
  for i,y in enumerate(centers):
   louvre(s,f'leaf{ix}_louvre{i}',a+.04,b-.04,y,.315,(ix,i)in[(0,6),(1,12)],far)
  xs=[.904,.929,.954,.979] if ix==0 else [1.807,1.832,1.857,1.882]
  for k,ys in enumerate([[1.12,1.16,1.20,1.24],[2.11,2.15,2.19,2.23]]):
   xm=.944 if ix==0 else 1.842;ym=(ys[0]+ys[-1])/2
   prism_x(metal,f'leaf{ix}_mount{k}',xs[0]+.004,xs[-1]-.004,ys[0]+.006,ys[-1]-.006,.255,.262,.0017)
   prism_y(metal,f'leaf{ix}_folded_seat{k}',ym-.022,ym+.022,xm-.014,xm+.014,.262,.292,.0025)
   cylinder(metal,f'leaf{ix}_decorative_rounded_knuckle{k}',ym-.035,ym+.035,xm,.3,.012,n)
   for iy in [-.024,.024]:cylinder(metal,f'leaf{ix}_collar{k}_{iy}',ym+iy-.003,ym+iy+.003,xm,.3,.014,n)
 write(w,'Timber'+tier,'wood');write(s,'Slats'+tier,'wood');write(metal,'Hardware'+tier,'metal')
pads=K.Mesh('SeatPads')
for ix,xs in enumerate([[.904,.929,.954,.979],[1.807,1.832,1.857,1.882]]):
 for j,ys in enumerate([[1.12,1.16,1.20,1.24],[2.11,2.15,2.19,2.23]]):
  # Original wall sample back has a very small intentional soft pad seating allowance (0.10mm), physically near exact receiver.
  p=np.array([(x,y,samples[round(x,6),round(y,6)]-.00010)for y in ys for x in xs]);top=p.copy();top[:,2]=.255;v=np.vstack((p,top)).tolist();f=[];u=[];sm=[]
  for iy in range(3):
   for x in range(3):
    a=iy*4+x;b=a+1;c=b+4;d=a+4
    for tr in [(a,c,b),(a,d,c),(a+16,b+16,c+16),(a+16,c+16,d+16)]:f.append(tr);u.append(np.asarray(v)[list(tr)][:,:2]/1.4);sm.append(0)
  rim=[0,1,2,3,7,11,15,14,13,12,8,4]
  for i in range(len(rim)):
   a=rim[i];b=rim[(i+1)%len(rim)];c=b+16;d=a+16;f.extend([(a,b,c),(a,c,d)]);P=np.asarray(v);L=float(np.linalg.norm(P[b]-P[a]));W1=P[c,2]-P[b,2];W0=P[d,2]-P[a,2];u.extend([[(0,0),(L/1.4,0),(L/1.4,W1/1.4)],[(0,0),(L/1.4,W1/1.4),(0,W0/1.4)]]);sm.extend([0,0])
  pads.add(v,f,u,sm,f'exact_original_receiver_compliant_seat_{ix}_{j}')
write(pads,'SeatPads')
j={'asset':'A-WINDOW_GLASS_SHUTTER-001 Aldwych','static_original':'Original 2 stationary paired louvred timber leaves parked outside actual original Ridgemere western sealed window. Distinct reusable single kit, none operational. Real genuine perforation gaps and actual mounting seats. No gameplay, safety, furniture or work instructions.','leaf_x_m':leaf,'leaf_y_m':[1,2.34],'leaf_depth_m':[.292,.338],'slat_centers_y_m':centers,'slat_profile_angle_visual_deg':36,'trim_wood_metric_m':.8,'actual_original_wall_z_range_m':Q['minmax_z_m'],'four_pad_contact_allowance_mm':.10,'nominal_frame_stile_m':.04,'roles':R,'triangles':{tier:sum(r['triangles']for key,r in R.items()if key.endswith(tier)or key=='SeatPads')for tier in ('Near','Far')}};(N/'geometry.json').write_text(json.dumps(j,indent=2)+'\n');print(j['triangles'],len(R))
