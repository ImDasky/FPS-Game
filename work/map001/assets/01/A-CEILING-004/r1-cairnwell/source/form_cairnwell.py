"""Original Cairnwell 4m exposed concrete service soffit module. Actual backed longitudinal slab joints with chamfered mouths and 180mm downstand beam; source-derived signed concrete physical relief, original real CC0 scan reused. Exact nominal 4m sockets. Room -Y/plenum +Y. Orthogonal original Merrin slab receiver and same-kit longitudinal beam continuation. Static environment artwork only."""
from pathlib import Path
import sys,json,hashlib,math,importlib.util
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True);height,helper=map(Path,sys.argv[1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(height)=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508';assert sha(helper)=='ff83c466803ab5a887381cae28b735e4106c9ea0d08f97c7040d9f676ca80fdd';spec=importlib.util.spec_from_file_location('registered_geometry_kernel',helper);K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
H=np.asarray(Image.open(height),dtype=float)/65535;med=float(np.median(H));tile=1.4;gain=.009
PANELS=[('WestOuter',0,1.073,False,True),('WestInner',1.087,1.76,True,False),('EastInner',2.24,2.853,False,True),('EastOuter',2.867,4,True,False)]
PROFILE=[(1.76,.022),(1.76,0),(1.780,-.020),(1.780,-.169),(1.792,-.181),(2.208,-.181),(2.220,-.169),(2.220,-.020),(2.240,0),(2.240,.022)]
phase=np.array([.193,.471]);sample=lambda q:map_coordinates(H,np.vstack(((1-q[:,1])*H.shape[0]-.5,q[:,0]*H.shape[1]-.5)),order=1,mode='grid-wrap')
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def save(m,name):
 f=N/f'SM_URB_Cairnwell{name}_004.obj';uv,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with f.open('w') as w:
  w.write('# Cairnwell original physical exposed concrete source mesh; metres. Existing photographic Concrete040 shared.\n');last=None
  for p in m.v:w.write('v %.8f %.8f %.8f\n'%tuple(p))
  for p in uv:w.write('vt %.8f %.8f\n'%tuple(p))
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   q=str(s) if s else 'off'
   if q!=last:w.write('s '+q+'\n');last=q
   w.write('f '+' '.join(f'{x+1}/{y+1}' for x,y in zip(a,b))+'\n')
 return {'file':f.name,'sha256':sha(f),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def panel(m,name,x0,x1,left,right,step,far):
 xs=np.linspace(x0,x1,int(math.ceil((x1-x0)/step))+1);zs=np.linspace(0,4,int(math.ceil(4/step))+1);X,Z=np.meshgrid(xs,zs);p=np.column_stack([X.ravel(),Z.ravel()]);uv=p/tile+phase;edge=np.minimum.reduce([p[:,0]-x0,x1-p[:,0],p[:,1],4-p[:,1]]);fade=smooth(edge/.045);relief=-gain*(sample(uv)-med)*fade;assert np.max(np.abs(relief))<.005;v=np.column_stack([p[:,0],relief,p[:,1]]).tolist();nx=len(xs);nz=len(zs);f=[];us=[];sm=[]
 for iz in range(nz-1):
  for ix in range(nx-1):
   a=iz*nx+ix;b=a+1;c=b+nx;d=a+nx;f.extend([(a,b,c),(a,c,d)]);us.extend([uv[[a,b,c]],uv[[a,c,d]]]);sm.extend([1,1])
 rim=list(range(nx-1))+[iz*nx+nx-1 for iz in range(nz-1)]+[(nz-1)*nx+ix for ix in range(nx-1,0,-1)]+[iz*nx for iz in range(nz-1,0,-1)];assert len(rim)==2*(nx+nz-2);orig=p[rim];prev=rim
 def next_ring(y,shift):
  q=orig.copy();
  if left:q[np.isclose(q[:,0],x0),0]-=shift
  if right:q[np.isclose(q[:,0],x1),0]+=shift
  nxt=list(range(len(v),len(v)+len(rim)));v.extend(np.column_stack([q[:,0],np.full(len(q),y),q[:,1]]).tolist());return nxt
 # True 14mm mouth and 10mm interior: 2mm physical chamfer each adjacent slab edge, .004m deep; top y=.022 backing.
 for yy,shift in [(.004,.002),(.022,.002)]:
  nxt=next_ring(yy,shift);ar=0.
  for i in range(len(rim)):
   j=(i+1)%len(rim);a,b,c,d=prev[j],prev[i],nxt[i],nxt[j];P=np.asarray(v);L=float(np.linalg.norm(P[a]-P[b]));D1=float(np.linalg.norm(P[a]-P[d]));D0=float(np.linalg.norm(P[b]-P[c]));f.extend([(a,b,c),(a,c,d)]);us.extend([[( (ar+L)/tile,0),(ar/tile,0),(ar/tile,D0/tile)],[((ar+L)/tile,0),(ar/tile,D0/tile),((ar+L)/tile,D1/tile)]]);sm.extend([0,0]);ar+=L
  prev=nxt
 cen=len(v);v.append([(x0+x1)/2,.022,2.]);cu=np.array([v[cen][0]/tile+phase[0],2/tile+phase[1]])
 for i in range(len(rim)):
  j=(i+1)%len(rim);a,b=prev[j],prev[i];f.append((cen,a,b));us.append([cu,[v[a][0]/tile+phase[0],v[a][2]/tile+phase[1]],[v[b][0]/tile+phase[0],v[b][2]/tile+phase[1]]]);sm.append(0)
 m.add(v,f,us,sm,name);return {'stations':len(p),'actual_signed_y_mm_min':float(relief.min()*1000),'actual_signed_y_mm_max':float(relief.max()*1000),'physical_y_p05_p95_mm':np.percentile(relief,[5,95]).tolist(),'original_source_uv_metres_per_tile':tile,'joint_edges_left_right':[left,right]}
def beam(m,step,far):
 profile=np.array(PROFILE);samples=[];arc=0.;total=sum(np.linalg.norm(np.roll(profile,-1,axis=0)-profile,axis=1));
 for i in range(len(profile)):
  a=profile[i];b=profile[(i+1)%len(profile)];delta=b-a;L=float(np.linalg.norm(delta));nn=np.array([delta[1],-delta[0]])/L;n=max(1,math.ceil(L/step))
  for j in range(n):
   t=j/n;samples.append((a+t*delta,nn,arc+t*L,i,t,L));
  arc+=L
 zs=np.linspace(0,4,math.ceil(4/step)+1);P=np.array([q[0] for q in samples]);NS=np.array([q[1] for q in samples]);A=np.array([q[2] for q in samples]);M=len(samples);v=[];rel=[]
 for z in zs:
  uv=np.column_stack([A,np.full(M,z)])/tile+np.array([.573,.119]);edge=np.array([min(t*L,(1-t)*L) for _,_,_,_,t,L in samples]);fade=smooth(edge/.024)*smooth(min(z,4-z)/.045);delta=gain*(sample(uv)-med)*fade;xy=P+NS*delta[:,None];v.extend(np.column_stack([xy,np.full(M,z)]).tolist());rel.extend(delta.tolist())
 f=[];u=[];sm=[]
 for iz in range(len(zs)-1):
  for i in range(M):
   j=(i+1)%M; a=iz*M+i;b=iz*M+j;c=(iz+1)*M+j;d=(iz+1)*M+i; ax=A[i];bx=A[j] if j else total;uv=np.array([[ax,zs[iz]],[bx,zs[iz]],[bx,zs[iz+1]],[ax,zs[iz+1]]])/tile+np.array([.573,.119]);f.extend([(a,b,c),(a,c,d)]);u.extend([uv[[0,1,2]],uv[[0,2,3]]]);sm.extend([samples[i][3]+1]*2)
 for zi,z in [(0,0), (len(zs)-1,4)]:
  cen=len(v);v.append([2.,-.066,z]);cu=np.array([2.,-.066])/tile
  for i in range(M):
   j=(i+1)%M;a=zi*M+i;b=zi*M+j;f.append((cen,b,a) if zi==0 else (cen,a,b));pa=np.array(v[a][:2])/tile;pb=np.array(v[b][:2])/tile;u.append([cu,pb,pa] if zi==0 else [cu,pa,pb]);sm.append(0)
 m.add(v,f,u,sm,'closed_chamfered_concrete_beam');q=np.array(rel);return {'physical_source_relief_stations':len(q),'signed_outwards_relief_mm_min_max':[float(q.min()*1000),float(q.max()*1000)],'end_profile_points_exact':PROFILE,'profile_vertex_count':M,'z_stations':len(zs)}
roles={};measure={}
for far in [False,True]:
 tier='Far' if far else 'Near';m=K.Mesh('Slab'+tier);measure['Slab'+tier]=[panel(m,*p,.12 if far else .043,far) for p in PANELS];roles['Slab'+tier]=save(m,'Slab'+tier);m=K.Mesh('Beam'+tier);measure['Beam'+tier]=beam(m,.082 if far else .025,far);roles['Beam'+tier]=save(m,'Beam'+tier)
m=K.Mesh('Backing');K.extrude(m,'full_continuous_backing_slab',[(0,.022),(4,.022),(4,.160),(0,.160)],0,4,lambda z,x,y:(x,y,z));roles['Backing']=save(m,'Backing')
report={'asset':'A-CEILING-004 Cairnwell','scope':'Original 4m exposed concrete beam/soffit with two backed physical recessed longitudinal slab construction joints, true cut 2mm mouth bevel and dimensional beam edge, unique versus suspended grid and round service throat. Concrete040 CC0 photo source exact height-derived relief, not scanned beam metrology. No gameplay or map changes.','nominal_grid_m':[4,.16,4],'actual_envelope_y_m':[-.181,.160],'panel_z_m':[0,4],'actual_beam_profile_xy_m':PROFILE,'actual_beam_z_m':[0,4],'joint_center_x_m':[1.08,2.86],'joint_mouth_m':.014,'joint_throat_m':.010,'joint_backing_depth_m':.022,'overlay_ends':'x 0/4 exact y=0 slab socket with original Merrin; z 0/4 exact same-kit full beam continuation; no displacement at physical seam edges.','source_height_sha256':sha(height),'source_height_gain_m_per_unit':gain,'source_height_median':med,'material_tile_real_m':tile,'roles':roles,'physical_relief':measure,'visible_near_triangles':sum(roles[k]['triangles'] for k in ('SlabNear','BeamNear','Backing')),'visible_far_triangles':sum(roles[k]['triangles'] for k in ('SlabFar','BeamFar','Backing'))};(N/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print('CAIRNWELL',report['visible_near_triangles'],report['visible_far_triangles'],measure['BeamNear'])
