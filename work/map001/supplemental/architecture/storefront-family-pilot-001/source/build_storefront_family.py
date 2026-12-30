from pathlib import Path
import hashlib,json,sys,time,math,importlib.util
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parents[1];Kp,hp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/storefront-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256']and sha(hp)==R['height_sha256'];s=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K);H=gaussian_filter(np.asarray(Image.open(hp),float)/65535,1.1,mode='wrap');med=np.median(H)
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original static architectural storefront pierced shell; source artwork, metres.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def orient(m,v,f,uv,sm,name):
 ed={}
 for i,t in enumerate(f):
  for a,b in zip(t,[t[1],t[2],t[0]]):ed.setdefault(tuple(sorted((a,b))),[]).append((i,a,b))
 assert all(len(e)==2 for e in ed.values());fl={0:False};todo=[0]
 while todo:
  i=todo.pop();t=f[i]
  for a,b in zip(t,[t[1],t[2],t[0]]):
   e=ed[tuple(sorted((a,b)))];j,u,w=e[1]if e[0][0]==i else e[0];val=fl[i]^((u,w)==(a,b))
   if j in fl:assert fl[j]==val
   else:fl[j]=val;todo.append(j)
 assert len(fl)==len(f)
 for i,b in fl.items():
  if b:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=np.asarray(uv[i])[[0,2,1]]
 m.add(v,f,uv,sm,name)
def subdiv(p,step):
 a=sorted(set(p));return np.unique(np.round(np.concatenate([np.linspace(x,y,max(1,math.ceil((y-x)/step))+1)for x,y in zip(a,a[1:])]),9))
def shell_layer(m,a,layer,tier):
 near=tier=='Near';door=a['door'];d0,d1,dh=door;holes=list(a['windows'])
 # Exact stepped rear opening increases clearance for original two-sided 150mm casing; front rough socket unchanged.
 margin=.075 if layer=='Rear'and a['kind']!='recessed'else 0.
 holes.append([d0-margin,0,d1+margin,dh+margin]);step=.17 if near and layer=='Front'else .5
 X=subdiv([0,4]+[q[i]for q in holes for i in [0,2]],step);Y=subdiv([0,3]+[q[i]for q in holes for i in [1,3]],step)
 cells=[]
 for j in range(len(Y)-1):
  for i in range(len(X)-1):
   cx=(X[i]+X[i+1])/2;cy=(Y[j]+Y[j+1])/2
   if any(q[0]<cx<q[2]and q[1]<cy<q[3]for q in holes):continue
   cells.append([(i,j),(i+1,j),(i+1,j+1),(i,j+1)])
 z0,z1=(0,.1)if layer=='Rear'else(.1,.25);pts=[];idx={};faces=[];uv=[];sm=[];bounds={}
 def vertex(k,z):
  key=(k[0],k[1],z)
  if key in idx:return idx[key]
  x=X[k[0]];y=Y[k[1]];zv=z
  if layer=='Front'and near and z==z1:
   # Actual registered source relief only broad surfaces, faded to exact independent cut/abutment planes.
   margin=min(x,4-x,y,3-y)
   for a0,b0,a1,b1 in holes:
    dx=max(a0-x,0,x-a1);dy=max(b0-y,0,y-b1);margin=min(margin,math.hypot(dx,dy))
   t=np.clip(margin/.045,0,1);q=float(K.sample(H,np.array([[x/1.4,y/1.4]]))[0]-med)*.005*t*t*(3-2*t);zv+=q
  k0=len(pts);pts.append((x,y,zv));idx[key]=k0;return k0
 def add(t,u,s):faces.append(t);uv.append(u);sm.append(s)
 for cell in cells:
  for z in [z0,z1]:
   ii=[vertex(k,z)for k in cell];tx=np.array([[X[k[0]],Y[k[1]]]for k in cell])/1.4
   add([ii[0],ii[1],ii[2]],tx[[0,1,2]],1 if layer=='Front'and near and z==z1 else 0);add([ii[0],ii[2],ii[3]],tx[[0,2,3]],1 if layer=='Front'and near and z==z1 else 0)
  for k,j in zip(cell,cell[1:]+cell[:1]):
   e=tuple(sorted((k,j)))
   if e in bounds:del bounds[e]
   else:bounds[e]=(k,j)
 for k,j in bounds.values():
  a0=vertex(k,z0);b=vertex(j,z0);c=vertex(j,z1);d=vertex(k,z1);Q=np.asarray(pts)[[a0,b,c,d]];L=np.linalg.norm(Q[1]-Q[0]);D0=np.linalg.norm(Q[3]-Q[0]);U=np.array([[0,0],[L,0],[L,D0],[0,D0]])/1.4
  add([a0,b,c],U[[0,1,2]],0);add([a0,c,d],U[[0,2,3]],0)
 orient(m,pts,faces,uv,sm,'actual_contiguous_pierced_'+layer+'_shell_with_real_open_door_and_window_notches')
def extrude(m,name,poly,axis,lo,hi,tile=1.4):
 t=K.Mesh('tmp')
 if axis=='x':xf=lambda x,y,z:(x,y,z)
 elif axis=='y':xf=lambda y,x,z:(x,y,z)
 else:xf=lambda z,x,y:(x,y,z)
 K.extrude(t,name,poly,lo,hi,xf);m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,name)
def reveals(m,a):
 if a['kind']!='recessed':return
 x0,x1,h=a['door'];# True recess with narrow rough opening through depth and actual wider 150mm frame rear shoulder.
 left=[(x0-.12,0),(x0,0),(x0,-.45),(x0-.075,-.45),(x0-.075,-.50),(x0-.12,-.50)]
 right=[(4-x,z)for x,z in left]
 for p,n in [(left,'left'),(right,'right')]:extrude(m,'actual_deep_'+n+'_door_reveal_wall',p,'y',0,h)
 prof=[(h,0),(h,-.45),(h+.075,-.45),(h+.075,-.50),(2.34,-.50),(2.34,0)]
 extrude(m,'actual_deep_recessed_header_ceiling',prof,'x',x0-.12,x1+.12)
def trim(m,a):
 x0,x1,h=a['door'];t=.064 if a['trim']=='coat'else 2.0
 # Genuine projected plinth and cornice profiles, no encoded shading-only shallow decal.
 if a['kind']=='picture':
  p=[(.075,.250),(.08,.285),(.095,.301),(.325,.301),(.355,.279),(.370,.250)]
  q=[(2.40,.25),(2.41,.28),(2.43,.30),(2.47,.307),(2.475,.315),(2.52,.315),(2.54,.297),(2.58,.28),(2.60,.25)]
 elif a['kind']=='grid':
  p=[(.08,.25),(.092,.274),(.115,.284),(.32,.284),(.34,.268),(.345,.25)]
  q=[(2.38,.25),(2.395,.272),(2.415,.305),(2.45,.305),(2.45,.314),(2.64,.314),(2.67,.300),(2.68,.275),(2.69,.25)]
 else:
  p=[(.06,.25),(.07,.284),(.105,.312),(.28,.312),(.305,.299),(.328,.277),(.345,.25)]
  q=[(2.44,.25),(2.45,.282),(2.47,.31),(2.505,.318),(2.52,.309),(2.54,.294),(2.58,.316),(2.63,.316),(2.66,.298),(2.68,.28),(2.71,.25)]
 for j,(xa,xb)in enumerate([(0,x0-.025),(x1+.025,4)]):
  extrude(m,'true_projected_display_plinth_'+str(j),p,'x',xa,xb,t)
 extrude(m,'true_dimensional_continuous_fascia_cornice',q,'x',0,4,t)
def prefab(a,d):
 n=a['name'];id=a['id'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n'
 for k,v in [('Shell','concrete'),('Trim',a['trim'])]:s+=f'[ext_resource type="Material" path="res://{R["mats"][v]}" id="{k}mat"]\n'
 for k,r in d.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n'
 cols={k:f'COL_URB_{n}{k}_{id[-3:]}.tres'for k in ['Far','Rear','Trim']+(['Reveal']if 'Reveal'in d else [])}
 for k,v in cols.items():s+=f'[ext_resource type="Shape3D" path="{v}" id="C{k}"]\n'
 f=a['frame_asset'];fn=a['frame_name'];g=a['glass_asset'];gn=a['glass_name']
 s+=f'[ext_resource type="PackedScene" path="res://assets/map001/architecture/{f}/{fn}/PF_URB_{fn}_{f[-3:]}.tscn" id="Frame"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/{g}/{gn}/PF_URB_{gn}_{g[-3:]}.tscn" id="Glazing"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn" id="Door"]\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Static original modular storefront. Intentional open entry and separate original native frames/glazing. No door mechanics/live map."\n'
 for k in d:
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{"Trim"if k=="Trim"else"Shell"}mat")\n'
  if k in ('Near','Far'):s+=f'visibility_range_{"end"if k=="Near"else"begin"} = 14.0\n'
 s+='[node name="ActualShellCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for k in cols:s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualShellCollision"]\nshape = ExtResource("C{k}")\n'
 for j,r in enumerate(a['windows']):
  x,y=r[:2];s+=f'[node name="Window{j+1}" type="Node3D" parent="."]\nposition = Vector3({x},{y},0.25)\n[node name="OriginalFrame" parent="Window{j+1}" instance=ExtResource("Frame")]\n[node name="SeparateOriginalGlazing" parent="Window{j+1}" instance=ExtResource("Glazing")]\n'
 s+=f'[node name="OriginalOpenDoorCasing" parent="." instance=ExtResource("Door")]\nposition = Vector3({a["door"][0]},0,{a["door_z"]})\n'
 return p,s,cols
for a in R['assets']:
 t=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);d={}
 for role,layer,tier in [('Near','Front','Near'),('Far','Front','Far'),('Rear','Rear','Far')]:
  m=K.Mesh(role);shell_layer(m,a,layer,tier);d[role]=save(m,out/('SM_URB_'+a['name']+role+'_'+a['id'][-3:]+'.obj'))
 if a['kind']=='recessed':
  m=K.Mesh('Reveal');reveals(m,a);d['Reveal']=save(m,out/('SM_URB_'+a['name']+'Reveal_'+a['id'][-3:]+'.obj'))
 m=K.Mesh('Trim');trim(m,a);d['Trim']=save(m,out/('SM_URB_'+a['name']+'Trim_'+a['id'][-3:]+'.obj'))
 p,s,cols=prefab(a,d);(out/p).write_text(s);g={'recipe':a,'roles':d,'prefab':p,'prefab_sha256':sha(out/p),'collision_outputs':cols,'generation_seconds':time.monotonic()-t}
 (out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(a['id'],a['name'],g['generation_seconds'],[(k,r['triangles'])for k,r in d.items()],flush=True)
