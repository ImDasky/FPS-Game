"""Kirkstead: original 4m modular mineral membrane field with real overlapping lips and concrete inspection walkway pavers. Fictional environment art, not construction guidance. Generate exact editable closed native mesh roles; all coordinates metres."""
from pathlib import Path
import hashlib,sys,math,json,importlib.util
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True)
height,kernel=map(Path,sys.argv[1:3]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(height)=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508';assert sha(kernel)=='ff83c466803ab5a887381cae28b735e4106c9ea0d08f97c7040d9f676ca80fdd'
sp=importlib.util.spec_from_file_location('KirksteadProfile',kernel);K=importlib.util.module_from_spec(sp);sp.loader.exec_module(K)
H=np.asarray(Image.open(height),dtype=float)/65535;median=np.median(H)
def write(m,role):
 p=N/f'SM_URB_Kirkstead{role}_003.obj';uv,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w') as f:
  f.write('# Original Kirkstead closed roof sculpture; metres, +Y up.\n')
  for x in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(x))
  for x in uv:f.write('vt %.8f %.8f\n'%tuple(x))
  s=None
  for q,t,ss in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=ss:s=ss;f.write('s '+(str(s)if s else 'off')+'\n')
   f.write('f '+' '.join(f'{a+1}/{b+1}'for a,b in zip(q,t))+'\n')
 return {'name':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def box(m,n,x0,x1,y0,y1,z0,z1):K.extrude(m,n,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,lambda z,x,y:(x,y,z))
def roof_strips(m,far):
 # First sheet terminates at x=1. Subsequent distinct lips lie on the top of the preceding roll and continue into each new field.
 # Cross-sections are solid and backed separately, no alpha planes or fake geometry.
 for x in range(4):
  if not x:
   K.extrude(m,'original_west_roll',[(0,-.005),(1,-.005),(1,0),(0,0)],0,4,lambda z,a,b:(a,b,z))
   # K.extrude side UV uses a fixed 1.4m chart; reconstruct top projection to exact adapted .80m donor period.
   continue
  p=np.array([(x-.065,0),(x-.065,.0027),(x-.059,.004),(x+.011,.004),(x+.022,0),(x+1,0),(x+1,-.005),(x,-.005),(x,0)],float)
  # profile is extruded equally at every longitudinal joint but lips gently wander in interior
  z=np.linspace(0,4,17 if far else 65);v=[];u=[];f=[];sm=[];n=len(p);edges=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1);arc=np.r_[0,np.cumsum(edges)]
  for zz in z:
   e=math.sin(math.pi*zz/4)**2; px=p.copy();px[:5,0]+=e*.0025*math.sin(zz*4.1+x*3);px[1:4,1]+=e*.0006*math.sin(zz*9.8+x)
   v.extend([(a,b,zz)for a,b in px])
  # form end cap with exact polygon triangulation using kernel extrusion; reuse its local triangulation by performing ear clip
  temp=K.Mesh('cap');K.extrude(temp,'cap',p.tolist(),0,4,lambda z,a,b:(a,b,z))
  # prepare orientation-independent cap indices from original x,y point keys
  lookup={tuple(np.round(q,10)):i for i,q in enumerate(p)}
  for tri in temp.f:
   loc=np.asarray(temp.v)[tri]
   if np.ptp(loc[:,2])>1e-8:continue
   iz=0 if abs(loc[0,2])<1e-8 else len(z)-1;fi=[iz*n+lookup[tuple(np.round(q[:2],10))]for q in loc]
   # align normals outward (normal sign along z)
   vv=np.asarray(v)[fi];nz=np.cross(vv[1]-vv[0],vv[2]-vv[0])[2]
   if nz*(-1 if iz==0 else 1)<0:fi.reverse()
   f.append(fi);u.append(np.asarray(v)[fi,:2]/.8);sm.append(0)
  for iz in range(len(z)-1):
   for i in range(n):
    j=(i+1)%n;a=iz*n+i;b=iz*n+j;c=(iz+1)*n+j;d=a+n
    # profile order clockwise in XY, so outward sides use reverse winding relative to this order.
    f.extend([(a,c,b),(a,d,c)]);tex=np.array([[arc[i],z[iz]],[arc[i+1],z[iz]],[arc[i+1],z[iz+1]],[arc[i],z[iz+1]]])/.8
    u.extend([tex[[0,2,1]],tex[[0,3,2]]]);sm.extend([0,0])
  m.add(v,f,u,sm,f'rolled_lip_{x}')
 # all broad upward faces use actual X/Z projection (old road donor explicitly rescaled for intended roof granule)
 for k,t in enumerate(m.f):
  q=np.array(m.v)[t];normal=np.cross(q[1]-q[0],q[2]-q[0]); 
  if abs(normal[1])>5*max(abs(normal[0]),abs(normal[2])):m.uv[k]=(q[:,[0,2]]/.80+np.array([.317,.093])).tolist()
def paver(m,name,x0,x1,z0,z1,phase,far):
 # True beveled stone, chamfer from outer seating perimeter to sculpted upper relief, underside .012, nominal top .05
 step=.086 if far else .038;xs=np.linspace(x0+.005,x1-.005,math.ceil((x1-x0)/step)+1);zs=np.linspace(z0+.005,z1-.005,math.ceil((z1-z0)/step)+1);X,Z=np.meshgrid(xs,zs);plane=np.column_stack((X.ravel(),Z.ravel()));uv=plane/1.4+phase
 src=K.sample(H,uv);edge=np.minimum.reduce([plane[:,0]-xs[0],xs[-1]-plane[:,0],plane[:,1]-zs[0],zs[-1]-plane[:,1]])
 d=np.clip(edge/.035,0,1);relief=.005*(src-median)*(d*d*(3-2*d));v=np.column_stack((plane[:,0],.050+relief,plane[:,1])).tolist();f=[];us=[];sm=[];nx=len(xs);nz=len(zs)
 for j in range(nz-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=b+nx;dd=a+nx;f.extend([(a,c,b),(a,dd,c)]);us.extend([uv[[a,c,b]],uv[[a,dd,c]]]);sm.extend([1,1])
 # top directed rim clockwise in local XZ for upward-facing Y
 rim=list(range(nx-1))+[j*nx+nx-1 for j in range(nz-1)]+[(nz-1)*nx+i for i in range(nx-1,0,-1)]+[j*nx for j in range(nz-1,0,-1)]
 pp=plane[rim];prev=rim
 for y,outer in [(.044,True),(.012,True)]:
  ring=pp.copy()
  if outer:
   ring[np.isclose(pp[:,0],xs[0]),0]-=.005;ring[np.isclose(pp[:,0],xs[-1]),0]+=.005;ring[np.isclose(pp[:,1],zs[0]),1]-=.005;ring[np.isclose(pp[:,1],zs[-1]),1]+=.005
  nxt=list(range(len(v),len(v)+len(rim)));v.extend(np.column_stack((ring[:,0],np.full(len(rim),y),ring[:,1])).tolist());ar=0.
  for i in range(len(rim)):
   j=(i+1)%len(rim);a,b,c,dd=prev[i],prev[j],nxt[j],nxt[i];P=np.asarray(v);L=float(np.linalg.norm(P[a]-P[b]));D0=float(np.linalg.norm(P[a]-P[dd]));D1=float(np.linalg.norm(P[b]-P[c]));f.extend([(a,b,c),(a,c,dd)]);us.extend([[(ar/1.4,0),((ar+L)/1.4,0),((ar+L)/1.4,D1/1.4)],[(ar/1.4,0),((ar+L)/1.4,D1/1.4),(ar/1.4,D0/1.4)]]);sm.extend([0,0]);ar+=L
  prev=nxt
 cen=len(v);p=np.array([(x0+x1)/2,(z0+z1)/2]);v.append([p[0],.012,p[1]])
 for i in range(len(rim)):
  j=(i+1)%len(rim);a,b=prev[i],prev[j];f.append((cen,a,b));us.append([p/1.4+phase,np.array(v[a])[ [0,2]]/1.4+phase,np.array(v[b])[[0,2]]/1.4+phase]);sm.append(0)
 m.add(v,f,us,sm,name);return [float(relief.min()*1000),float(relief.max()*1000)]
R={};bounds=[];q={}
for far in [False,True]:
 tier='Far' if far else 'Near';m=K.Mesh('Roll'+tier);roof_strips(m,far);R['Roll'+tier]=write(m,'Roll'+tier)
 m=K.Mesh('Pavers'+tier)
 for iz in range(4):
  for ix in range(2):
   x0=1.13+ix*.87; x1=x0+.862; z0=iz+.004;z1=iz+.996
   # Slight deterministic phases change physical relief within each actual independent cast. Exact outer geometry and joints are unchanged.
   key=f'C{iz}-{ix}'; q[tier+key]=paver(m,key,x0,x1,z0,z1,np.array([.261+.371*iz+.201*ix,.13+.194*iz+.373*ix]),far)
   if not far:bounds.append([x0,x1,z0,z1])
 R['Pavers'+tier]=write(m,'Pavers'+tier)
base=K.Mesh('ConcreteDeck');box(base,'continuous_solid_deck',0,4,-.160,-.009,0,4);R['Base']=write(base,'Base')
sub=K.Mesh('Backing');box(sub,'closed_dark_membrane_underlay',0,4,-.009,-.005,0,4);R['MembraneBacking']=write(sub,'MembraneBacking')
feet=K.Mesh('PaverFeet')
for i,(x0,x1,z0,z1) in enumerate(bounds):
 for x in [x0+.107,x1-.107]:
  for z in [z0+.107,z1-.107]:box(feet,f'closed_hidden_seat_{i}_{x}_{z}',x-.065,x+.065,0,.012,z-.065,z+.065)
R['Seats']=write(feet,'Seats')
counts={tier:sum(r['triangles']for key,r in R.items() if key.endswith(tier) or key in ('Base','MembraneBacking','Seats')) for tier in ('Near','Far')}
j={'asset':'A-ROOF-003 Kirkstead','scope':'Separate 4m interior deck, mineral-covered membrane with actual layer laps, beveled solid concrete inspection walkway pavers supported on 32 individually modeled seats; non-operating fictional static architectural art, no design or installation advice.','previous_slots':'A-ROOF-001 perimeter service parapet closure; A-ROOF-002 2m cast coping and returned closed joint. This has no perimeter parapet/coping, pairs internally on both axes.','module_xz_m':[4,4],'exact_nominal_layer_y_m':[-.160,-.009,-.005,0],'nominal_paver_top_m':.05,'nominal_lap_high_m':.004,'paver_bounds':bounds,'paver_edge_groove_z_mm':8,'paver_relief_mm_by_tier_tile':q,'roles':R,'triangles':counts,'concrete_source_tile_m':1.4,'adapted_mineral_scan_period_m':.80,'adapted_mineral_source_note':'Asphalt033 road photogrammetry (not a roof photo) scaled only for the finer intended fictional mineral cover; no original donor overwritten.'}
(N/'geometry.json').write_text(json.dumps(j,indent=2)+'\n');print(counts,'8 individual pavers and 32 seats')
