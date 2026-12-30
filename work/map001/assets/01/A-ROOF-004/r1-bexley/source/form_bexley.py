"""Original Bexley fixed sloping rooflight, fictional game asset only. Actual aperture, cast ring, cap flashing, two independently closed sloped glass panes and mullion. Units metres Godot +Y; no functional equipment, no building or installation design."""
from pathlib import Path
import numpy as np, math,hashlib,importlib.util,json,sys
from PIL import Image
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True);H,K=map(Path,sys.argv[1:3]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(H)=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508';assert sha(K)=='ff83c466803ab5a887381cae28b735e4106c9ea0d08f97c7040d9f676ca80fdd';sp=importlib.util.spec_from_file_location('KBex',K);kk=importlib.util.module_from_spec(sp);sp.loader.exec_module(kk);h=np.asarray(Image.open(H),dtype=float)/65535;med=np.median(h)
p0=.245;slope=.055
def ht(z):return p0+slope*(z-.94)
O=(1.15,2.85,.94,3.06);I=(1.34,2.66,1.09,2.91)
R={}
def rect(r,n):
 x0,x1,z0,z1=r
 return np.array([(x0+(x1-x0)*i/n,z0) for i in range(n)]+[(x1,z0+(z1-z0)*i/n) for i in range(n)]+[(x1-(x1-x0)*i/n,z1) for i in range(n)]+[(x0,z1-(z1-z0)*i/n) for i in range(n)])
def shrink(r,s):return(r[0]+s,r[1]-s,r[2]+s,r[3]-s)
def ring(m,name,loops,n,relief=None):
 # loops [(xz rectangle, y(x,z), surface role for outgoing band, optional displacement along outer normal)]
 v=[];f=[];uv=[];sm=[];M=4*n;arr=[]
 for ri,(r,yf,typ) in enumerate(loops):
  p=rect(r,n);y=np.array([yf(x,z)for x,z in p]);positions=np.column_stack((p[:,0],y,p[:,1]))
  if relief and typ.startswith('relief'):
   side=np.arange(M)//n;ns=np.repeat(np.array([[0,-1],[1,0],[0,1],[-1,0]]),n,axis=0);actual=np.minimum(np.arange(M)%n,n-np.arange(M)%n)/n;fade=np.minimum(actual/.08,1.);d=kk.sample(h,np.column_stack((np.arange(M)/M*5.7,y))/1.4+np.array([.29,.15]))-med
   positions[:,[0,2]]+=ns*d[:,None]*.006*fade[:,None]
  arr.append(positions);v.extend(positions.tolist())
 for ri,q in enumerate(loops):
  rj=(ri+1)%len(loops);P,Q=arr[ri],arr[rj];typ=q[2];L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,axis=0)-P,axis=1))];L2=np.r_[0,np.cumsum(np.linalg.norm(np.roll(Q,-1,axis=0)-Q,axis=1))]
  for i in range(M):
   j=(i+1)%M;a=ri*M+i;b=ri*M+j;c=rj*M+j;d=rj*M+i
   f.extend([(a,b,c),(a,c,d)])
   if typ=='planar':
    U=np.array([P[i,[0,2]],P[j,[0,2]],Q[j,[0,2]],Q[i,[0,2]]])/1.4
   else:
    # charts use common along-edge parameter plus physical cross-band distance. Separate seam charts preserve UV area.
    Lseg=np.linalg.norm(P[j]-P[i]);D0=np.linalg.norm(Q[i]-P[i]);D1=np.linalg.norm(Q[j]-P[j])
    U=np.array([[L[i],0],[L[i]+Lseg,0],[L[i]+Lseg,D1],[L[i],D0]])/1.4
   uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 m.add(v,f,uv,sm,name)
def prism(m,name,r,lo,top):
 # 8 vertices sloping exactly on the roof plane. All surfaces true solid.
 x0,x1,z0,z1=r;P=rect(r,1);v=[(x,fn(x,z),z)for fn in [lo,top]for x,z in P];f=[(0,1,2),(0,2,3),(4,6,5),(4,7,6)];u=[]
 for t in f:u.append(np.array(v)[list(t)][:,[0,2]]/1.4)
 for i in range(4):
  j=(i+1)%4;a=i;b=j;c=j+4;d=i+4;f.extend([(a,c,b),(a,d,c)]);L=np.linalg.norm(np.array(v)[a]-np.array(v)[b]);D0=np.linalg.norm(np.array(v)[a]-np.array(v)[d]);D1=np.linalg.norm(np.array(v)[b]-np.array(v)[c]);u.extend([[(0,0),(L/1.4,D1/1.4),(L/1.4,0)],[(0,0),(0,D0/1.4),(L/1.4,D1/1.4)]])
 m.add(v,f,u,[0]*len(f),name);return v
def write(m,name):
 p=N/f'SM_URB_Bexley{name}_004.obj';u=np.array(m.uv).reshape(-1,2);
 if name=='Top':u=u*(1.4/.8)+np.array([.317,.093])
 if name.startswith(('Cap','Frame')):u=u*(1.4/.064)
 uv,ix=np.unique(np.round(u,8),axis=0,return_inverse=True)
 with p.open('w') as s:
  s.write('# Original fixed rooflight scenery mesh; metre-local.\n')
  for q in m.v:s.write('v %.8f %.8f %.8f\n'%tuple(q))
  for q in uv:s.write('vt %.8f %.8f\n'%tuple(q))
  old=None
  for t,r,sm in zip(m.f,ix.reshape(-1,3),m.sm):
   if old!=sm:s.write('s '+('off'if sm==0 else str(sm))+'\n');old=sm
   s.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(t,r))+'\n')
 R[name]={'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
const=lambda y:lambda x,z:y
plane=lambda a:lambda x,z:ht(z)+a
deck=[(0,I[0],0,4),(I[1],4,0,4),(I[0],I[1],0,I[2]),(I[0],I[1],I[3],4)]
bottom=kk.Mesh('Deck');wear=kk.Mesh('Top')
for q,r in enumerate(deck):
 prism(bottom,'fixed_slab_'+str(q),r,const(-.160),const(-.005));prism(wear,'upper_cover_'+str(q),r,const(-.005),const(0.))
write(bottom,'Deck');write(wear,'Top')
for tier,n in [('Near',24),('Far',6)]:
 m=kk.Mesh('Curb'+tier);loops=[(O,const(0.),'vertical'),(O,lambda x,z:ht(z)*.24,'relief1'),(O,lambda x,z:ht(z)*.5,'relief2'),(O,lambda x,z:ht(z)*.77,'relief3'),(O,plane(-.013),'bevel'),(shrink(O,.013),plane(0.),'planar'),(shrink(I,-.010),plane(0.),'bevel'),(I,plane(-.010),'vertical'),(I,const(0.),'planar')];ring(m,'continuous_real_cast_curb',loops,n,True);write(m,'Curb'+tier)
 m=kk.Mesh('Cap'+tier)
 outer=shrink(O,-.013);inside=shrink(I,-.006)
 # thin true folded skirt wrapping cast top with slight overhang, no closed fake void
 loops=[(outer,plane(-.022),'vertical'),(outer,plane(.003),'bevel'),(shrink(outer,.003),plane(.008),'planar'),(inside,plane(.008),'vertical'),(inside,plane(0.),'planar'),(shrink(outer,.002),plane(0.),'vertical'),(shrink(outer,.002),plane(-.022),'planar')]
 ring(m,'closed_curb_cap_with_real_drip_return',loops,n//3);write(m,'Cap'+tier)
 m=kk.Mesh('Frame'+tier);o=(1.268,2.732,1.012,2.988);i=(1.350,2.650,1.10,2.90)
 loops=[(o,plane(.008),'vertical'),(o,plane(.037),'bevel'),(shrink(o,.005),plane(.042),'planar'),(shrink(i,-.004),plane(.042),'bevel'),(i,plane(.038),'vertical'),(i,plane(.008),'planar')];ring(m,'continuous_eased_outer_glazing_frame',loops,n//2)
 # third divider has narrow top chamfer profile and physical sides.
 r=(1.966,2.034,1.100,2.900);Kp=[(r[0],.008),(r[1],.008),(r[1],.037),(r[1]-.004,.042),(r[0]+.004,.042),(r[0],.037)];kk.extrude(m,'three_dimensional_center_stile',Kp,r[2],r[3],lambda z,x,y:(x,ht(z)+y,z));write(m,'Frame'+tier)
m=kk.Mesh('Glass');panes=[(1.350,1.966,1.100,2.900),(2.034,2.650,1.100,2.900)];forbidden=[]
for i,r in enumerate(panes):prism(m,'independent_solid_clear_pane'+str(i),r,plane(.020),plane(.028))
write(m,'Glass')
# Rubber seating rails sit under pane margins, physically below transparent glass, separated from frame geometry.
m=kk.Mesh('Gaskets');gaskets=[]
for i,(x0,x1,z0,z1) in enumerate(panes):
 for j,r in enumerate([(x0,x0+.015,z0,z1),(x1-.015,x1,z0,z1),(x0+.015,x1-.015,z0,z0+.014),(x0+.015,x1-.015,z1-.014,z1)]):
  prism(m,'gasket_%d_%d'%(i,j),r,plane(.009),plane(.020));gaskets.append(r)
write(m,'Gaskets')
# Explicit expected collision sections for isolated test host, using simple convex closed nominal profiles.
coll=[]
for i,r in enumerate(deck):coll.append({'id':'deck_'+str(i),'points':[(x,y,z)for y in [-.16,0]for x,z in rect(r,1)]})
curbrect=[(O[0],I[0],O[2],O[3]),(I[1],O[1],O[2],O[3]),(I[0],I[1],O[2],I[2]),(I[0],I[1],I[3],O[3])]
for i,r in enumerate(curbrect):coll.append({'id':'curb_'+str(i),'points':[(x,yf(x,z),z)for yf in [const(0.),plane(0.)]for x,z in rect(r,1)]})
for i,r in enumerate(panes):coll.append({'id':'glass_'+str(i),'points':[(x,yf(x,z),z)for yf in [plane(.020),plane(.028)]for x,z in rect(r,1)]})
frame=[(1.268,1.35,1.012,2.988),(2.65,2.732,1.012,2.988),(1.35,2.65,1.012,1.10),(1.35,2.65,2.90,2.988),(1.966,2.034,1.10,2.90)]
for i,r in enumerate(frame):coll.append({'id':'frame_'+str(i),'points':[(x,yf(x,z),z)for yf in [plane(.008),plane(.042)]for x,z in rect(r,1)]})
out={'asset':'A-ROOF-004 Bexley','scope':'Original static module, fixed two-pane rooflight with actual sealed sloping glass over real roof aperture; no real construction or safety guidance, no operational gameplay. Distinct from service edge, cast coping, mineral walkway roof interior.','roof_grid_xz_m':[4,4],'clear_structural_opening_xz':I,'nominal_cast_curb_outer':O,'glass_pane_rects':panes,'roof_plane_y0':p0,'roof_plane_z_reference':.94,'roof_plane_slope':slope,'panes_8mm_thickness':.008,'nominal_clear_glass_y_offset':.028,'frame_top_y_offset':.042,'roles':R,'collision_sections':coll,'triangle_counts':{tier:sum(v['triangles']for k,v in R.items()if k.endswith(tier) or k in ['Deck','Top','Glass','Gaskets'])for tier in ['Near','Far']}};(N/'geometry.json').write_text(json.dumps(out,indent=2)+'\n');print(out['triangle_counts'],len(R))
