from pathlib import Path
import sys,hashlib,json,time,math,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/roof-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256'];s=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K)
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original fictional static roof art: actual physically modeled sheet and closed hollow shell.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def base(a,u):
 lo=a['base_height'];hi=a['top_height']
 if a['kind']=='gable':return lo+(hi-lo)*(1-abs(u-2)/2)
 return lo+(hi-lo)*u/4
def deckunder(a,u):return base(a,u)-a['thickness']-a['deck_thickness']
def cross_ext(m,name,axis,lo,hi,p):
 K.extrude(m,name,p,lo,hi,lambda z,x,y:(x,y,z)if axis=='z'else(z,y,x))
def closed_box(m,name,x0,y0,z0,x1,y1,z1):
 K.extrude(m,name,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,lambda y,x,z:(x,y,z))
def shell(a):
 m=K.Mesh('Shell');kind=a['kind'];th=a['thickness'];de=a['deck_thickness'];d=lambda u:deckunder(a,u)
 if kind in ('gable','shed'):
  knots=[0,2,4]if kind=='gable'else[0,4]
  for j,(u0,u1)in enumerate(zip(knots,knots[1:])):
   cross_ext(m,'actual_separate_sloped_deck_under_cover_'+str(j), 'z',0,4,[(u0,d(u0)),(u1,d(u1)),(u1,base(a,u1)-th),(u0,base(a,u0)-th)])
  roofpoly=[(0,0),(4,0)]+[(u,d(u))for u in knots[::-1]]
  for name,z0,z1 in [('front',0,.10),('back',3.90,4.)]:cross_ext(m,'actual_'+name+'_gable_or_shed_closed_end_shell','z',z0,z1,roofpoly)
  for name,x0,x1 in [('west',0,.12),('east',3.88,4.)]:
   cross_ext(m,'actual_'+name+'_low_eave_shell','z',.10,3.9,[(x0,0),(x1,0),(x1,d(x1)),(x0,d(x0))])
 else:
  cross_ext(m,'actual_sloped_monitor_roof_deck','x',0,4,[(0,d(0)),(4,d(4)),(4,base(a,4)-th),(0,base(a,0)-th)])
  for name,x0,x1 in [('west',0,.12),('east',3.88,4.)]:
   cross_ext(m,'actual_'+name+'_monitor_tapered_side_shell','x',x0,x1,[(.10,0),(3.75,0),(3.75,d(3.75)),(.10,d(.10))])
  cross_ext(m,'actual_low_back_monitor_end','x',0,4,[(0,0),(.10,0),(.10,d(.10)),(0,d(0))])
  x0,y0,x1,y1=a['rough_opening']
  closed_box(m,'actual_monitor_below_rough_socket',0,0,3.75,4,y0,4)
  closed_box(m,'actual_monitor_left_jamb',0,y0,3.75,x0,y1,4)
  closed_box(m,'actual_monitor_right_jamb',x1,y0,3.75,4,y1,4)
  cross_ext(m,'actual_tapered_monitor_window_head','x',0,4,[(3.75,y1),(4,y1),(4,d(4)),(3.75,d(3.75))])
 return m
def profile(a,tier):
 near=tier=='Near'
 if a['profile']=='corrugated':
  n=(12 if near else 6)*20;return np.array([(4*i/n,.018*(1-math.cos(2*math.pi*20*i/n)))for i in range(n+1)])
 p=[(0,.024),(.008,.024),(.024,.003),(.035,0)]if near else[(0,.024),(.012,.024),(.035,0)]
 for i in range(1,8):
  x=i*.5
  p.extend([(x-.035,0),(x-.022,.003),(x-.009,.024),(x+.009,.024),(x+.022,.003),(x+.035,0)]if near else[(x-.035,0),(x-.010,.024),(x+.010,.024),(x+.035,0)])
 p.extend([(4-.035,0),(4-.024,.003),(4-.008,.024),(4,.024)]if near else[(4-.035,0),(4-.012,.024),(4,.024)])
 return np.array(p)
def sheet(m,a,tier,u0,u1,pr,label):
 # Actual paired upper/lower 3D surface ribbons, closed physical sheet thickness. Geometry is real standing seam/true wave, not texture.
 N=len(pr);t=a['thickness'];tile=R['mats'][a['material']]['tile'];v=[];f=[];uv=[];sm=[]
 def xf(u,w,h):return(w,base(a,u)+h,u)if a['kind']=='monitor'else(u,base(a,u)+h,w)
 for u in [u0,u1]:
  for dy in [0,-t]:v.extend([xf(u,w,h+dy)for w,h in pr])
 Q=np.asarray(v);slope=math.hypot(u1-u0,base(a,u1)-base(a,u0));arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]
 def add(T,tx,s=0):f.append(T);uv.append(np.asarray(tx));sm.append(s)
 for i in range(N-1):
  j=i+1
  for k in [0,1]:
   A=k*N+i;B=k*N+j;C=2*N+k*N+j;E=2*N+k*N+i;U=np.array([[arc[i],0],[arc[j],0],[arc[j],slope],[arc[i],slope]])/tile
   add([A,B,C],U[[0,1,2]],1 if a['profile']=='corrugated'else 0);add([A,C,E],U[[0,2,3]],1 if a['profile']=='corrugated'else 0)
  for j0 in [0,1]:
   A=j0*2*N+i;B=j0*2*N+j;C=j0*2*N+N+j;E=j0*2*N+N+i
   # True sheet edge in width-height coordinates; vertical thickness remains real.
   U=np.array([[pr[i,0],pr[i,1]],[pr[j,0],pr[j,1]],[pr[j,0],pr[j,1]-t],[pr[i,0],pr[i,1]-t]])/tile
   add([A,B,C],U[[0,1,2]]);add([A,C,E],U[[0,2,3]])
 for i in [0,N-1]:
  A=i;B=2*N+i;C=3*N+i;E=N+i;U=np.array([[0,0],[slope,0],[slope,t],[0,t]])/tile
  add([A,B,C],U[[0,1,2]]);add([A,C,E],U[[0,2,3]])
 ed={}
 for i,T in enumerate(f):
  for u,w in zip(T,[T[1],T[2],T[0]]):ed.setdefault(tuple(sorted((u,w))),[]).append((i,u,w))
 assert all(len(e)==2 for e in ed.values());fl={0:False};todo=[0]
 while todo:
  i=todo.pop();T=f[i]
  for u,w in zip(T,[T[1],T[2],T[0]]):
   e=ed[tuple(sorted((u,w)))];j,x,y=e[1]if e[0][0]==i else e[0];val=fl[i]^((u,w)==(x,y))
   if j in fl:assert fl[j]==val
   else:fl[j]=val;todo.append(j)
 assert len(fl)==len(f)
 for i,b in fl.items():
  if b:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=uv[i][[0,2,1]]
 m.add(v,f,uv,sm,label)
def body(a,tier):
 m=K.Mesh('RoofCover');pr=profile(a,tier)
 if a['kind']=='gable':
  sheet(m,a,tier,0,2,pr,'actual_west_standing_seam_slope');sheet(m,a,tier,2,4,pr,'actual_east_standing_seam_slope')
 else:sheet(m,a,tier,0,4,pr,'actual_'+a['profile']+'_closed_cover')
 return m
def prefab(a,d):
 n=a['name'];id=a['id'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n'
 for role,k in [('Shell','concrete'),('Cover',a['material'])]:s+=f'[ext_resource type="Material" path="res://{R["mats"][k]["path"]}" id="{role}mat"]\n'
 for k,r in d.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n'
 cols={k:f'COL_URB_{n}{k}_{id[-3:]}.tres'for k in ['Shell','Far']}
 for k,v in cols.items():s+=f'[ext_resource type="Shape3D" path="{v}" id="C{k}"]\n'
 if a['kind']=='monitor':s+='[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WINDOW_FRAME-004/Ashford/PF_URB_AshfordFixedHighTransom_004.tscn" id="ExistingTransom"]\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Static architectural roof shell, no live map or real building engineering/traversal claim."\n'
 for k in ['Shell','Near','Far']:
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{"Shell"if k=="Shell"else"Cover"}mat")\n'
  if k!='Shell':s+=f'visibility_range_{"end"if k=="Near"else"begin"} = 14.0\n'
 s+='[node name="ActualRoofCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for k in cols:s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualRoofCollision"]\nshape = ExtResource("C{k}")\n'
 if a['kind']=='monitor':s+='[node name="ExistingAshfordClerestory" parent="." instance=ExtResource("ExistingTransom")]\nposition = Vector3(1,0.34,4)\n'
 return p,s,cols
for a in R['assets']:
 t=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);d={}
 for role,m in [('Shell',shell(a)),('Near',body(a,'Near')),('Far',body(a,'Far'))]:d[role]=save(m,out/('SM_URB_'+a['name']+role+'_'+a['id'][-3:]+'.obj'))
 p,s,cols=prefab(a,d);(out/p).write_text(s);g={'recipe':a,'roles':d,'prefab':p,'prefab_sha256':sha(out/p),'collision_outputs':cols,'generation_seconds':time.monotonic()-t}
 (out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(a['id'],a['name'],g['generation_seconds'],[(k,v['triangles'])for k,v in d.items()],flush=True)
