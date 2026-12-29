"""A-INT-008 R2: exact R1 straight wall unmodified. A true continuous L-return sweep on the OPTIONAL terminal only.
Usage: python form_briarwell_terminal_r2.py <R1 native dir> <R2 native dir>.
Two miter-style rings join the existing cap's end section at x2 to the perpendicular molding and run across the wall depth.
No copied material/texture or gameplay collider.
"""
import json,sys,hashlib
from pathlib import Path
import numpy as np
S,O=map(Path,sys.argv[1:]);O.mkdir(exist_ok=True,parents=True)
old=json.loads((S/'source-dimensions.json').read_text());pins={v['file']:v['sha256'] for v in old['roles'].values()}
for f,h in pins.items():assert hashlib.sha256((S/f).read_bytes()).hexdigest()==h,(f,h)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def triangulate(seq):
 p=np.asarray(seq);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1));assert abs(area)>1e-12
 if area<0:p=p[::-1]
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 order=list(range(len(p)));out=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cross(p[a],p[b],p[c])<=1e-13:continue
   if any(min(cross(p[a],p[b],p[j]),cross(p[b],p[c],p[j]),cross(p[c],p[a],p[j]))>=-1e-13 for j in order if j not in [a,b,c]):continue
   out.append((a,b,c));order.pop(i);break
  else:raise RuntimeError(order)
 out.append(tuple(order));return p,out
def project(v,f,grain,phase):
 points=np.asarray(v);out=[]
 for ids in f:
  p=points[list(ids)];n=np.cross(p[1]-p[0],p[2]-p[0]);ax=int(np.argmax(abs(n)))
  if ax!=grain:u=next(a for a in range(3) if a not in [ax,grain]);w=grain
  else:u,w=[a for a in range(3) if a!=ax]
  out.append(p[:,[u,w]]/.8+np.asarray(phase))
 return np.array(out)
V=[];F=[];U=[];parts=[]
def part(n,v,f,u):
 v=np.array(v);f=np.array(f,int);u=np.array(u);p=v[f]
 vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
 if vol<0:f=f[:,[0,2,1]];u=u[:,[0,2,1]];vol=-vol
 c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 assert vol>1e-10 and np.linalg.norm(c,axis=1).min()>1e-12,n
 ed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,c=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert (c==2).all(),n
 assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(v)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(v)+ed[:,0])),n
 a=u[:,1]-u[:,0];b=u[:,2]-u[:,0];assert np.min(abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]))>1e-14,n
 base=len(V);V.extend(v.tolist());F.extend((f+base).tolist());U.extend(u.tolist());parts.append(dict(name=n,vertices=len(v),triangles=len(f),volume_m3=vol,bounds_m=[v.min(0).tolist(),v.max(0).tolist()]))
# Preserve the R1 terminal's exact field board, including original written UV and face ordering.
# Parse only its first eight vertices and first 12 triangles: documented original source dimensions.
line=(S/'SM_URB_BriarwellOptionalReturnWood_008.obj').read_text().splitlines()
v=np.array([list(map(float,l.split()[1:])) for l in line if l.startswith('v ')])
uv=np.array([list(map(float,l.split()[1:])) for l in line if l.startswith('vt ')])
f=[];u=[]
for l in [l for l in line if l.startswith('f ')][:12]:
 k=np.array([list(map(int,w.split('/'))) for w in l.split()[1:]])-1;f.append(k[:,0]);u.append(uv[k[:,1]])
assert np.array(f).max()==7 and v[:8].min(axis=0).tolist()==[2.0,.09,.012]
part('OriginalR1EndFieldBoardExact',v[:8],f,u)
def wrap(name,profile,sweep_min,sweep_max,rear,phase):
 p,tr=triangulate(profile);n=len(p);q=p[:,1];x=2+sweep_min+(sweep_max-sweep_min)*(q-q.min())/(q.max()-q.min())
 # A lies exactly on the original straight extrusion cut. B is the miter-style corner plane,
 # C is the return termination at the rear jamb. A→B bridges the full original cross section,
 # B→C is genuinely perpendicular. This is one closed indexed sweep, no crossing faces at the miter.
 rings=[np.column_stack([np.full(n,2.),p[:,0],q]),np.column_stack([x,p[:,0],q]),np.column_stack([x,p[:,0],np.full(n,rear)])]
 v=np.concatenate(rings)
 f0=[(c,b,a) for a,b,c in tr];f1=[];f2=[]
 for i in range(n):
  j=(i+1)%n;f1.extend([(i,j,n+j),(i,n+j,n+i)]);f2.extend([(n+i,n+j,2*n+j),(n+i,2*n+j,2*n+i)])
 f3=[(a+2*n,b+2*n,c+2*n) for a,b,c in tr]
 f=f0+f1+f2+f3;us=np.concatenate([project(v,f0,0,phase),project(v,f1,0,phase),project(v,f2,2,phase),project(v,f3,2,phase)])
 part(name,v,f,us)
 return dict(profile_original_yz_m=p.tolist(),start_ring_x2_m=rings[0].tolist(),corner_ring_m=rings[1].tolist(),rear_ring_m=rings[2].tolist(),return_depth_m=float(q.max()-rear),projection_x_m=sweep_max,mid_x_m=float(x.max()-2),exact_original_end_section=True)
cap=[(.972,.112),(1.023,.112),(1.023,.158),(1.020,.166),(1.014,.174),(1.005,.176),(.999,.171),(.994,.163),(.987,.161),(.982,.154),(.972,.148)]
base=[(0,.120),(.090,.120),(.090,.155),(.085,.163),(.077,.166),(.068,.160),(.062,.154),(.008,.154),(0,.157)]
p1=wrap('FullProfileMiterDadoReturn',cap,.004,.038,.012,(.12,.31))
p2=wrap('FullProfileMiterSkirtingReturn',base,.003,.028,.012,(.48,.13))
out=O/'SM_URB_BriarwellOptionalReturnWood_R2_008.obj';u,ix=np.unique(np.round(np.asarray(U).reshape(-1,2),8),axis=0,return_inverse=True)
with out.open('w') as w:
 w.write('# A-INT-008 original R2 optional terminal only, actual bent full-profile return.\n')
 for x in V:w.write('v %.8f %.8f %.8f\n'%tuple(x))
 for x in u:w.write('vt %.8f %.8f\n'%tuple(x))
 w.write('s off\n')
 for a,b in zip(F,ix.reshape(-1,3)):w.write('f '+' '.join(f'{i+1}/{j+1}' for i,j in zip(a,b))+'\n')
report={"asset":"A-INT-008 Briarwell R2 optional terminal only","R1_exact_mesh_sha256":pins,"R1_exact_main_prefab_sha256":sha(S/'PF_URB_BriarwellWainscotPartition_008.tscn'),"R1_exact_material_sha256":sha(S/'MAT_URB_BriarwellWood092Varnish_008.tres'),"R2_return_wood_mesh":{"file":out.name,"sha256":sha(out),"triangles":len(F),"vertices":len(V),"parts":parts},"cap":p1,"skirting":p2,"scope":"Only optional terminal accessory at dead end. Real bent closed sweep bridges existing uncut straight end at x2 and returns across 150 mm wall. Existing R1 end board preserved from exact written geometry and UV; plaster, materials, original straight meshes, collision and fixture placement untouched. Optional end max x2.038m; never at continuous snap."}
(O/'terminal-r2-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print(out.name,len(F),len(V),sha(out))
