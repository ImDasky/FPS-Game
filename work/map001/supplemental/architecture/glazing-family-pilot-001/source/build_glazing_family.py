from pathlib import Path
import json,math,sys,hashlib,time,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/glazing-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256'];q=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(q);q.loader.exec_module(K)
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original fictional closed static glazing art, real independent thickness and profile.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def rect(r,bevel=.001):
 x,y,X,Y=r
 return np.array([(x+bevel,y),(X-bevel,y),(X,y+bevel),(X,Y-bevel),(X-bevel,Y),(x+bevel,Y),(x,Y-bevel),(x,y+bevel)])
def compact_arc(p):
 p=list(p);changed=True
 while changed:
  changed=False
  for i in range(len(p)):
   a=np.asarray(p[i-1]);b=np.asarray(p[i]);c=np.asarray(p[(i+1)%len(p)])
   if abs(np.cross(b-a,c-b))<1e-10:
    p.pop(i);changed=True;break
 return np.asarray(p)
def captri(p):
 m=K.Mesh('temp');K.extrude(m,'helper',p,0,1,lambda z,x,y:(x,y,z));ix={tuple(np.round(v,8)):i for i,v in enumerate(p)};faces=[]
 for t in m.f:
  q=np.asarray(m.v)[t]
  if np.ptp(q[:,2])>1e-8 or q[0,2]>.5:continue
  faces.append([ix[tuple(np.round(v[:2],8))]for v in q])
 return faces
def glass(m,name,p,z0,z1):
 # Actual six mm slab, 0.5mm physical tapered edges on both glass faces; exact outer perimeter maintained.
 N=len(p);center=p.mean(0);span=np.ptp(p,axis=0);scale=(span-.001)/span;small=center+(p-center)*scale
 rings=[(small,z0),(p,z0+.0005),(p,z1-.0005),(small,z1)];v=[(x,y,z)for q,z in rings for x,y in q];f=[];uv=[];sm=[]
 for j in range(3):
  a,z=rings[j];b,w=rings[j+1];arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(a,-1,axis=0)-a,axis=1))]
  for i in range(N):
   k=(i+1)%N;A=j*N+i;B=j*N+k;C=(j+1)*N+k;E=(j+1)*N+i;h=np.linalg.norm(np.asarray(v[E])-np.asarray(v[A]));U=np.array([[arc[i],0],[arc[i+1],0],[arc[i+1],h],[arc[i],h]])
   f.extend([(A,B,C),(A,C,E)]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 tri=captri(small)
 for t in tri:
  # Helper bottom is reverse of cap direction; orient all consistent below.
  for j in [0,3]:
   f.append(tuple(j*N+i for i in t));uv.append(small[t]);sm.append(0)
 orient_add(m,v,f,uv,sm,name)
def orient_add(m,v,f,uv,sm,name):
 ed={}
 for i,t in enumerate(f):
  for a,b in zip(t,[t[1],t[2],t[0]]):ed.setdefault(tuple(sorted((a,b))),[]).append((i,a,b))
 assert all(len(e)==2 for e in ed.values());flip={0:False};todo=[0]
 while todo:
  i=todo.pop();t=f[i]
  for a,b in zip(t,[t[1],t[2],t[0]]):
   e=ed[tuple(sorted((a,b)))];j,u,w=e[1]if e[0][0]==i else e[0];val=flip[i]^((u,w)==(a,b))
   if j in flip:assert flip[j]==val
   else:flip[j]=val;todo.append(j)
 assert len(flip)==len(f)
 for i,b in flip.items():
  if b:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=np.asarray(uv[i])[[0,2,1]]
 m.add(v,f,uv,sm,name)
def gasket(m,name,outer,inner,z0,z1):
 assert len(outer)==len(inner);N=len(outer);rings=[(outer,z0),(outer,z1),(inner,z1),(inner,z0)];v=[(x,y,z)for q,z in rings for x,y in q];f=[];uv=[];sm=[]
 for j in range(4):
  k=(j+1)%4;q,z=rings[j];r,w=rings[k]
  for i in range(N):
   h=(i+1)%N;A=j*N+i;B=j*N+h;C=k*N+h;E=k*N+i;a=np.asarray(v)[[A,B,C,E]]
   if z==w:U=a[:,:2]
   else:
    leng=np.linalg.norm(a[1]-a[0]);dep=abs(w-z);U=np.array([[0,0],[leng,0],[leng,dep],[0,dep]])
   f.extend([(A,B,C),(A,C,E)]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 m.add(v,f,uv,sm,name)
# Exact source arc profiles (actual source native preflight checked); use piecewise interpolated authored original near/far cut rather than a spherical guess.
def curve(n):
 return np.array([(.6-.550*math.cos(i*math.pi/n),.79+.455*math.sin(i*math.pi/n))for i in range(n+1)])
N=curve(28);F=curve(14)
def arch_poly(x0,x1,y0,offset,which,compact=False,count=None):
 if count is None:
  xx=np.unique(np.r_[x0,np.array(N)[:,0][(N[:,0]>x0)&(N[:,0]<x1)],x1])
 else:xx=x0+(x1-x0)*np.asarray(count)
 ny=np.interp(xx,N[:,0],N[:,1]);fy=np.interp(xx,F[:,0],F[:,1]);yy=(np.maximum(ny,fy)if which=='outer'else np.minimum(ny,fy))+offset
 p=np.array([(x0,y0),(x1,y0)]+list(zip(xx[::-1],yy[::-1])))
 if compact:p=compact_arc(p)
 return p,((xx-x0)/(x1-x0))
def prefab(a,d):
 n=a['name'];id=a['id'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n'
 for k,mp in R['mats'].items():s+=f'[ext_resource type="Material" path="res://{mp}" id="{k}"]\n'
 for k,r in d.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n'
 panes=[k for k in d if k.startswith('Pane')]
 for k in panes:s+=f'[ext_resource type="Shape3D" path="COL_URB_{n}{k}_{id[-3:]}.tres" id="C{k}"]\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Separate static original glass and gasket set. Exact matching frame only. No operating systems/live map."\n[node name="FixedGlazingCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for k in panes:
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("glass")\n[node name="{k}" type="CollisionShape3D" parent="FixedGlazingCollision"]\nshape = ExtResource("C{k}")\n'
 s+='[node name="SeparateContinuousGaskets" type="MeshInstance3D" parent="."]\nmesh = ExtResource("Gaskets")\nmaterial_override = ExtResource("gasket")\n'
 return p,s,{k:f'COL_URB_{n}{k}_{id[-3:]}.tres'for k in panes}
for a in R['assets']:
 t=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);d={};g=K.Mesh('Gaskets');pane_bounds={}
 if a['kind']=='arch':
  p,_=arch_poly(.059,1.141,.059,-.005,'inner',True)
  outer,r=arch_poly(.0538,1.1462,.0538,.0002,'outer')
  inner,_=arch_poly(.063,1.137,.063,-.009,'inner',False,r)
  gasket(g,'actual_continuous_shaped_arch_gasket',outer,inner,*a['seal_z'])
  polys=[p]
 else:
  polys=[]
  for j,r in enumerate(a['rects']):
   p=rect(r,.001);polys.append(p);x,y,X,Y=r;e=a['gasket_expand'];i=a['gasket_inner'];outer=rect([x-e,y-e,X+e,Y+e],.0015);inner=rect([x+i,y+i,X-i,Y-i],.001)
   gasket(g,'actual_closed_gasket_for_pane_'+str(j+1),outer,inner,*a['seal_z'])
 for j,p in enumerate(polys):
  key='Pane'+str(j+1);m=K.Mesh(key);glass(m,'separate_actual_closed_six_mm_'+key,p,*a['pane_z']);d[key]=save(m,out/('SM_URB_'+a['name']+key+'_'+a['id'][-3:]+'.obj'));pane_bounds[key]=p.tolist()
 d['Gaskets']=save(g,out/('SM_URB_'+a['name']+'Gaskets_'+a['id'][-3:]+'.obj'))
 pr,s,cols=prefab(a,d);(out/pr).write_text(s);report={'recipe':a,'roles':d,'pane_perimeter_actual_source':pane_bounds,'prefab':pr,'prefab_sha256':sha(out/pr),'collision_outputs':cols,'generation_seconds':time.monotonic()-t}
 (out/'geometry.json').write_text(json.dumps(report,indent=2)+'\n');print(a['id'],a['name'],report['generation_seconds'],[(k,r['triangles'])for k,r in d.items()],flush=True)
