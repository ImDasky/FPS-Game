from pathlib import Path
import hashlib,importlib.util,json,math,sys,time
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parents[1];Kp,Cp,Sp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/floor-family-stone-r11-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['source_kernel_sha256'] and sha(Cp)==R['source_height_sha256']['concrete']and sha(Sp)==R['source_height_sha256']['stone']
S=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(S);S.loader.exec_module(K)
H={k:gaussian_filter(np.asarray(Image.open(p),dtype=float)/65535,1.1,mode='wrap')for k,p in [('concrete',Cp),('stone',Sp)]};M={k:np.median(v)for k,v in H.items()}
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original actual modular floor surface; metre-local closed separate construction bodies.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def smooth01(q):q=np.clip(q,0,1);return q*q*(3-2*q)
def piece(m,a,k,r,rect,tier):
 # top's authentic source UV and geometry height use same metric coordinate orientation.
 fin=a['finish'];tile=R['materials'][fin]['tile_m'];gain=R['materials'][fin]['height_gain_m'];near=tier=='Near'
 x0,z0,x1,z1=rect;bw=a['bevel_m'];dep=a['depth_m'];step=a['near_step_m'if near else'far_step_m'];phase=np.array([.0,.0])if fin=='stone'else np.array([.13,.21])if fin=='concrete'else np.array([r*.127,k*.193])
 x=np.linspace(x0+bw,x1-bw,max(1,math.ceil((x1-x0-2*bw)/step))+1);z=np.linspace(z0+bw,z1-bw,max(1,math.ceil((z1-z0-2*bw)/step))+1)
 xx,zz=np.meshgrid(x,z);xz=np.column_stack((xx.ravel(),zz.ravel()))
 def planUV(q):return q[:,::-1]/tile+phase if fin=='wood'else q/tile+phase
 tex=planUV(xz);fade=smooth01(np.min(np.column_stack((xz[:,0]-x[0],x[-1]-xz[:,0],xz[:,1]-z[0],z[-1]-xz[:,1])),axis=1)/.035)
 dy=(K.sample(H[fin],tex)-M[fin])*gain*fade if fin in H and near else np.zeros(len(xz));v=[[q[0],y,q[1]]for q,y in zip(xz,dy)]
 f=[];uv=[];sm=[];nx=len(x);nz=len(z)
 def add(t,u,s):f.append(t);uv.append(u);sm.append(s)
 for j in range(nz-1):
  for i in range(nx-1):
   p=j*nx+i;q=p+1;s=p+nx+1;t=p+nx
   add([p,q,s],tex[[p,q,s]],1 if near else 0);add([p,s,t],tex[[p,s,t]],1 if near else 0)
 # Existing face boundary vertex indices, clockwise in x,z. True multi-level arris along all four physical edges.
 border=list(range(nx))+[j*nx+nx-1 for j in range(1,nz)]+[(nz-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(nz-2,0,-1)]
 base=np.asarray(v)[border][:,[0,2]];N=len(border);norm=(base-np.array([x[0],z[0]]))/np.array([x[-1]-x[0],z[-1]-z[0]])
 levels=[(bw*.40,-bw*.32),(0.,-bw*.85),(0.,-dep)] if near else[(0.,-bw*.85),(0.,-dep)]
 prev=border;last=np.asarray(v)[prev]
 for inward,y in levels:
  lo=np.array([x0+inward,z0+inward]);hi=np.array([x1-inward,z1-inward]);p=lo+norm*(hi-lo);new=[len(v)+i for i in range(N)];v.extend([[j[0],y,j[1]]for j in p])
  now=np.asarray(v)[new]
  for i in range(N):
   j=(i+1)%N;corn=np.array([last[i],last[j],now[j],now[i]]);axis=0 if abs(corn[1,0]-corn[0,0])>abs(corn[1,2]-corn[0,2])else 2
   # Develop tapered bevel UV from actual slanted profile arc; side wood charts retain appropriate horizontal grain without UV collapse.
   L=np.linalg.norm(corn[1]-corn[0]);h=np.linalg.norm(corn[3]-corn[0]);coord=float(corn[0,axis]);U=np.array([[coord,0],[coord+L,0],[coord+L,h],[coord,h]])/tile+phase
   if fin=='wood'and axis==0:U=U[:,::-1]
   add([prev[i],prev[j],new[j]],U[[0,1,2]],0);add([prev[i],new[j],new[i]],U[[0,2,3]],0)
  prev=new;last=now
 center=len(v);v.append([(x0+x1)/2,-dep,(z0+z1)/2]);allv=np.asarray(v)
 for i in range(N):
  j=(i+1)%N;t=[prev[j],prev[i],center];add(t,planUV(allv[t][:,[0,2]]),0)
 # Orient connected actual two-incidence surface; authored top grid and perimeter must have opposite shared edge direction.
 ed={}
 for i,t in enumerate(f):
  for a0,b0 in zip(t,t[1:]+t[:1]):ed.setdefault(tuple(sorted((a0,b0))),[]).append((i,a0,b0))
 assert all(len(e)==2 for e in ed.values())
 flip={0:False};todo=[0]
 while todo:
  i=todo.pop();t=f[i]
  for a0,b0 in zip(t,t[1:]+t[:1]):
   e=ed[tuple(sorted((a0,b0)))];j,u,w=e[1]if e[0][0]==i else e[0];val=flip[i]^((a0,b0)==(u,w))
   if j in flip:assert flip[j]==val
   else:flip[j]=val;todo.append(j)
 assert len(flip)==len(f)
 for i,yes in flip.items():
  if yes:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=np.asarray(uv[i])[[0,2,1]]
 m.add(v,f,uv,sm,f'{fin}_actual_piece_{r:02d}_{k:02d}')
 return [float(dy.min()),float(dy.max())]
def gapbox(m,name,xa,za,xb,zb,bottom,top):
 # Explicit actual narrow joint fill only; no overlapping coplanar faces with finish pieces.
 if xb-xa<1e-7 or zb-za<1e-7:return
 # kernel uses full physical source geometry, plan UV tile1.4 for gap material.
 K.extrude(m,name,[(xa,za),(xb,za),(xb,zb),(xa,zb)],bottom,top,lambda y,x,z:(x,y,z))
def parts(a,tier):
 surface=K.Mesh('Finish');gaps=K.Mesh('Joint');d=a['depth_m'];g=a['gap_m']/2;spacing=a['spacing_m'];relief=[]
 # Long continuous narrow horizontal mortar rows, half at module outside; vertical strips only within each finish row.
 for r in range(len(a['rows'])+1):
  z=r*spacing;gapbox(gaps,'horizontal_actual_joint_'+str(r),0,max(0,z-g),2,min(2,z+g),-d,a['joint_top_m'])
 for r,X in enumerate(a['rows']):
  za=r*spacing+g;zb=(r+1)*spacing-g
  for i,x in enumerate(X):gapbox(gaps,f'vertical_actual_joint_{r}_{i}',max(0,x-g),za,min(2,x+g),zb,-d,a['joint_top_m'])
  for i,(xa,xb)in enumerate(zip(X,X[1:])):relief.append(piece(surface,a,i,r,(xa+g,za,xb-g,zb),tier))
 return surface,gaps,relief
def prefab(a,data):
 name=a['name'];i=a['id'];dep=a['depth_m'];p='PF_URB_'+name+'_'+i[-3:]+'.tscn'
 s='[gd_scene format=3]\n'
 for role,mat in [('Finish',a['finish']),('Joint',a['joint']),('Slab','concrete')]:s+=f'[ext_resource type="Material" path="res://{R["materials"][mat]["path"]}" id="{role}mat"]\n'
 for tier in ['Near','Far']:s+=f'[ext_resource type="Mesh" path="{data[tier]["file"]}" id="{tier}"]\n'
 s+=f'[ext_resource type="Mesh" path="{data["Joint"]["file"]}" id="Joint"]\n'
 s+=f'[sub_resource type="BoxMesh" id="Slab"]\nsize = Vector3(2,{.15-dep},2)\n[sub_resource type="BoxShape3D" id="Nominal"]\nsize = Vector3(2,0.15,2)\n[node name="{name}" type="Node3D"]\nmetadata/id = "{i}"\nmetadata/role = "Detached original 2m static modular floor, 0 nominal grade, .15m collision thickness. No live map change."\n'
 for tier in ['Near','Far']:s+=f'[node name="{tier}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{tier}")\nmaterial_override = ExtResource("Finishmat")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 4.5\n'
 s+=f'[node name="JointFill" type="MeshInstance3D" parent="."]\nmesh = ExtResource("Joint")\nmaterial_override = ExtResource("Jointmat")\n[node name="ActualSlab" type="MeshInstance3D" parent="."]\nposition = Vector3(1,{-(.15+dep)/2},1)\nmesh = SubResource("Slab")\nmaterial_override = ExtResource("Slabmat")\n[node name="FloorContact" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="NominalWalkingSurface" type="CollisionShape3D" parent="FloorContact"]\nposition = Vector3(1,-0.075,1)\nshape = SubResource("Nominal")\n'
 return p,s
for a in R['assets']:
 t=time.monotonic();p=B/'work/map001/assets/01'/a['id']/('r11-first-pass-'+a['name'].lower())/'native';p.mkdir(parents=True,exist_ok=True);assert not any(p.iterdir());data={};ds={}
 for tier in ['Near','Far']:
  surface,gap,relief=parts(a,tier);ds[tier]=[min(q[0]for q in relief),max(q[1]for q in relief)];data[tier]=save(surface,p/('SM_URB_'+a['name']+tier+'_'+a['id'][-3:]+'.obj'))
  if tier=='Near':data['Joint']=save(gap,p/('SM_URB_'+a['name']+'Joint_'+a['id'][-3:]+'.obj'))
 pr,s=prefab(a,data);(p/pr).write_text(s);r={'recipe':a,'roles':data,'actual_source_height_relief_m':ds,'prefab':pr,'prefab_sha256':sha(p/pr),'generation_seconds':time.monotonic()-t}
 (p/'geometry.json').write_text(json.dumps(r,indent=2)+'\n');print(a['id'],a['name'],r['generation_seconds'],[(k,x['triangles'])for k,x in data.items()],ds,flush=True)
