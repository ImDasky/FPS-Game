"""Original Kingsgate 2m exterior carved plinth/stringcourse. Physical profiled cap, recessed underside shadow/drip pocket, separate eased stone blocks with backed joints and authentic 2m donor relief. Fictional static environmental sculpture, no construction/installation engineering."""
from pathlib import Path
import math,json,hashlib,sys,importlib.util
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True);hs,kh,receiver=map(Path,sys.argv[1:4]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(hs)=='18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200';assert sha(kh)=='ff83c466803ab5a887381cae28b735e4106c9ea0d08f97c7040d9f676ca80fdd';sp=importlib.util.spec_from_file_location('KingsgateProfile',kh);K=importlib.util.module_from_spec(sp);sp.loader.exec_module(K);H=np.asarray(Image.open(hs),dtype=float)/65535;med=np.median(H);Q=json.loads(receiver.read_text());assert len(Q['samples'])==156 and all(q[2]is not None for q in Q['samples'])
# Metric local x 0..2 and global y placement .550, original wall z=.25. Profile Y/Z absolute wall-relative.
P=np.array([(0,.257),(0,.283),(.006,.291),(.041,.291),(.046,.283),(.051,.283),(.056,.304),(.062,.312),(.116,.312),(.128,.318),(.138,.318),(.138,.326),(.128,.326),(.128,.334),(.132,.340),(.140,.345),(.156,.345),(.167,.340),(.178,.330),(.202,.257)],float)
B=[(.004,.662),(.668,1.332),(1.338,1.996)]  # intentional 6mm internal and 8mm paired-module open mouths
R={};stats={}
def write(m,name):
 p=N/f'SM_URB_Kingsgate{name}_003.obj';u,ix=np.unique(np.round(np.array(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original Kingsgate nonfunctional exterior trim metre-local.\n')
  for b in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(b))
  for uv in u:f.write('vt %.8f %.8f\n'%tuple(uv))
  old=None
  for t,uv,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else 'off')+'\n');old=s
   f.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(t,uv))+'\n')
 R[name]={'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def tessellated(m,name,a,b,idx,far):
 exp=[];nn=[];arc=[];corners=[];along=[];eids=[];length=0.
 # Profile points separately subdivided on broad faces; none of the intentional notch or crown edges are merged.
 for pi,p in enumerate(P):
  q=P[(pi+1)%len(P)];d=q-p;L=np.linalg.norm(d);normal=np.array([d[1],-d[0]])/L
  # actual outward front normal cross-section may be corrected by signed orientation below
  n=max(1,math.ceil(L/(.030 if far else .012)))
  for k in range(n):
   s=k/n;exp.append(p+d*s);nn.append(normal);arc.append(length+s*L);along.append(min(s,1-s)*L);corners.append(k==0);eids.append(pi)
  length+=L
 eps=np.array(exp);nn=np.array(nn);arc=np.array(arc);span=len(eps);lens=np.array(along)
 # Derive sign from profile signed area; if clockwise, outward is consistently left normal, not right.
 if np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1))<0:nn*=-1
 xs=np.linspace(a+.003,b-.003,max(2,math.ceil((b-a)/(.047 if far else .022))+1));xs=np.r_[a,xs,b];v=[];f=[];u=[];sm=[];rel=[]
 phase=np.array([.153+.217*idx,.392+.193*idx])
 for x in xs:
  xedge=min(x-a,b-x);fade=min(1,xedge/.037);fade=fade*fade*(3-2*fade);surface=np.column_stack((np.full(span,x),arc))/2+phase
  val=K.sample(H,surface)-med;scale=np.minimum(1,lens/.009);scale=scale*scale*(3-2*scale);frontweight=np.maximum(nn[:,1],0)+np.maximum(nn[:,0],0)*.38
  dis=val*.009*scale*fade*frontweight
  # Do not displace hidden rear seating plane or intentional precision seam edges.
  dis[eps[:,1]<.260]=0.
  pp=eps+nn*dis[:,None];end=1.-min(1,xedge/.003);pp[:,0]=.101+(pp[:,0]-.101)*(1-.011*end);pp[:,1]=.257+(pp[:,1]-.257)*(1-.021*end)
  v.extend([(x,y+.55,z)for y,z in pp]);rel.extend(dis.tolist())
 # Side strips and exact cap triangulation on same expanded 2D outline, mapped to stored full-depth geometry.
 for ix in range(len(xs)-1):
  for k in range(span):
   j=(k+1)%span;a0=ix*span+k;b0=ix*span+j;c0=(ix+1)*span+j;d0=(ix+1)*span+k
   f.extend([(a0,b0,c0),(a0,c0,d0)])
   tex=np.array([[xs[ix],arc[k]],[xs[ix],arc[j]if j else length],[xs[ix+1],arc[j]if j else length],[xs[ix+1],arc[k]]])/2+phase;u.extend([tex[[0,1,2]],tex[[0,2,3]]]);sm.extend([eids[k]+1 if eids[k] in [2,7,14,15,16,17,18]else 0]*2)
 temp=K.Mesh('cap');K.extrude(temp,'expanded_cap',eps.tolist(),0,1,lambda x,y,z:(x,y,z));lookup={tuple(np.round(p,8)):i for i,p in enumerate(eps)}
 for tr in temp.f:
  pt=np.asarray(temp.v)[tr]
  if np.ptp(pt[:,0])>1e-8:continue
  ix=0 if pt[0,0]<.5 else len(xs)-1;tt=[ix*span+lookup[tuple(np.round(q[1:],8))]for q in pt];orig=np.asarray(v)[tt];sign=np.cross(orig[1]-orig[0],orig[2]-orig[0])[0]
  # The side strip orientation is corrected globally by K.Mesh, ensure end faces align with side directed edges:
  if sign*np.sign(1 if ix else -1)<0:tt.reverse()
  # Ensure consistency if profile YZ orientation is clockwise; our swept quads use +Y/Z profile direction.
  if np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1))<0:tt.reverse()
  f.append(tt);u.append(np.asarray(v)[tt][:,1:]/2+phase);sm.append(0)
 m.add(v,f,u,sm,name);stats[name+('Far'if far else'Near')]=[float(np.min(rel)*1000),float(np.max(rel)*1000)]
for tier in ['Near','Far']:
 m=K.Mesh('Stone'+tier)
 for i,(a,b) in enumerate(B):tessellated(m,'individual_block_'+str(i),a,b,i,tier=='Far')
 write(m,'Stone'+tier)
# Separate closed backing strip and seated recess fillers (as mesh), physically below finished profile, not a masked texture plane.
m=K.Mesh('Backing');K.extrude(m,'continuous_backed_wall_contact',[(.553,.2495),(.748,.2495),(.748,.257),(.553,.257)],0,2,lambda x,y,z:(x,y,z));write(m,'Backing')
m=K.Mesh('Joint');J=P.copy();J[:,0]=.101+(.101*-0)+(J[:,0]-.101)*.965+.55;J[:,1]=.257+(J[:,1]-.257)*.78
for i,(xa,xb) in enumerate([(0,.007),(.659,.671),(1.329,1.341),(1.993,2)]):
 # Fill real mouths; behind the physically cut eased stone ends. This recessed material physically overlaps only hidden stone/mortar boundaries.
 K.extrude(m,'setback_binder_'+str(i),J.tolist(),xa,xb,lambda x,y,z:(x,y,z))
write(m,'Joint')
j={'asset':'A-ARCHITECTURAL_TRIM-003 Kingsgate','scope':'Original 2m modular exterior decorative stone stringcourse, three individual carved-looking blocks with true deep underside pocket, 6mm internal joints & 8mm combined inter-module opening. Original Ridgemere lower wall unmodified; static fictional art only. No real installation/weather/engineering design.','local_origin_x_m':0,'nominal_wall_z_m':.25,'original_wall_measured_z_range_m':Q['minmax_z_m'],'body_y_m':[.55,.752],'profile_yz_absolute':(P+np.array([.55,0])).tolist(),'actual_three_block_intervals':B,'source_displacement_metric_m':2.,'source_height_gain_m':.009,'source_height_sha256':sha(hs),'relief_signed_mm':stats,'roles':R,'triangle_counts':{tier:sum(v['triangles']for k,v in R.items()if k.endswith(tier)or k in ['Backing','Joint'])for tier in ['Near','Far']}}
(N/'geometry.json').write_text(json.dumps(j,indent=2)+'\n');print(j['triangle_counts'],stats)
