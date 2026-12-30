from pathlib import Path
import numpy as np,math,sys,json,time,hashlib,importlib.util
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/special-door-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256'];s=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K);lo,hi=np.array(R['receiver']['hard_leaf_box_m']);z0,z1=lo[2],hi[2]
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original fictional static door art, real closed geometric source pieces.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def orient(m,points,f,uv,sm,name):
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
 m.add(points,f,uv,sm,name)
def shell(m,a,rect,hole,tier,phase):
 x0,y0,x1,y1=rect;near=tier=='Near';b=.0022;tile=R['materials'][a['mat']]['tile'];wood=a['mat']=='wood'
 X=sorted(set([x0+b,x1-b]+([hole[0],hole[2]]if hole else[])));Y=sorted(set([y0+b,y1-b]+([hole[1],hole[3]]if hole else[])))
 v=[];f=[];uv=[];sm=[];lookup={}
 def vert(q):
  q=tuple(np.round(q,9));i=lookup.get(q)
  if i is None:i=len(v);v.append(q);lookup[q]=i
  return i
 def tri(q,grain='y',ss=0):
  q=np.asarray(q);n=np.cross(q[1]-q[0],q[2]-q[0]);ax=int(np.argmax(abs(n)));g=1 if grain=='y'else 0
  axes=[i for i in range(3)if i!=ax]if ax==g else[next(i for i in range(3)if i not in (ax,g)),g]
  f.append([vert(x)for x in q]);uv.append(q[:,axes]/tile+phase);sm.append(ss)
 def quad(q,grain='y',ss=0):tri([q[i]for i in(0,1,2)],grain,ss);tri([q[i]for i in(0,2,3)],grain,ss)
 def ring(xa,ya,xb,yb,z):return[(xa,ya,z),(xb,ya,z),(xb,yb,z),(xa,yb,z)]
 for z in [z0,z1]:
  for xa,xb in zip(X,X[1:]):
   for ya,yb in zip(Y,Y[1:]):
    cx=(xa+xb)/2;cy=(ya+yb)/2
    if hole and hole[0]<cx<hole[2]and hole[1]<cy<hole[3]:continue
    quad(ring(xa,ya,xb,yb,z),'y')
 # Outer chamfered physical perimeter exact prior frame-family interface.
 def peri(o,z):
  A=x0+o;B=x1-o;C=y0+o;E=y1-o
  xx=[A+(B-A)*(u-X[0])/(X[-1]-X[0])for u in X];yy=[C+(E-C)*(u-Y[0])/(Y[-1]-Y[0])for u in Y]
  return[(u,C,z)for u in xx[:-1]]+[(B,u,z)for u in yy[:-1]]+[(u,E,z)for u in xx[::-1][:-1]]+[(A,u,z)for u in yy[::-1][:-1]]
 pr=[(.0022,0),(.0009,.00044),(0,.0018)]if near else[(.0022,0),(0,.0018)]
 rr=[peri(o,z0+d)for o,d in pr]+[peri(o,z1-d)for o,d in pr[::-1]]
 for p,q in zip(rr,rr[1:]):
  for i in range(len(p)):
   j=(i+1)%len(p);quad([p[i],p[j],q[j],q[i]],'x'if abs(p[i][0]-p[j][0])>.0001 else'y')
 if hole:
  # True through-hole: closed internal perimeter, tapering 3mm into smaller interior socket. Actual opening is never a filled plane.
  xa,ya,xb,yb=hole;shape=[(0,z0),(.003,z0+.003),(.003,z1-.003),(0,z1)]if not near else[(0,z0),(.0012,z0+.001),(.003,z0+.003),(.003,z1-.003),(.0012,z1-.001),(0,z1)]
  rows=[ring(xa+d,ya+d,xb-d,yb-d,z)for d,z in shape]
  for p,q in zip(rows,rows[1:]):
   for i in range(4):
    j=(i+1)%4;quad([p[i],p[j],q[j],q[i]],'x'if i%2==0 else'y')
 orient(m,v,f,uv,sm,'actual_closed_leaf_shell_with_true_opening'if hole else'actual_separate_closed_leaf')
def ext(m,name,p,axis,o0,o1,tile):
 tmp=K.Mesh('tmp')
 if axis=='z':xf=lambda z,x,y:(x,y,z)
 elif axis=='x':xf=lambda x,y,z:(x,y,z)
 else:xf=lambda y,x,z:(x,y,z)
 K.extrude(tmp,name,p,o0,o1,xf);m.add(tmp.v,tmp.f,np.asarray(tmp.uv)*1.4/tile,tmp.sm,name)
def rr(r,ch=.001):
 x,y,X,Y=r;return np.array([(x+ch,y),(X-ch,y),(X,y+ch),(X,Y-ch),(X-ch,Y),(x+ch,Y),(x,Y-ch),(x,y+ch)])
def ring_gasket(m,name,rectouter,rectinner,z0,z1):
 p=rr(rectouter,.0015);q=rr(rectinner,.001);N=8;rings=[(p,z0),(p,z1),(q,z1),(q,z0)];v=[(x,y,z)for t,z in rings for x,y in t];f=[];uv=[];sm=[]
 for j in range(4):
  k=(j+1)%4;t,z=rings[j];w,u=rings[k]
  for i in range(N):
   h=(i+1)%N;A=j*N+i;B=j*N+h;C=k*N+h;E=k*N+i;Q=np.asarray(v)[[A,B,C,E]]
   U=Q[:,:2]if z==u else np.array([[0,0],[np.linalg.norm(Q[1]-Q[0]),0],[np.linalg.norm(Q[1]-Q[0]),abs(u-z)],[0,abs(u-z)]])
   f.extend([(A,B,C),(A,C,E)]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 m.add(v,f,uv,sm,name)
def pull(a,tier):
 m=K.Mesh('Pull');n=14 if tier=='Near'else 8
 for j,(x,y,h) in enumerate(a['pulls']):
  for side,z,sgn in [('rear',z0,-1.),('front',z1,1.)]:
   for d in [-h/2,h/2]:
    poly=[(x+.012*math.cos(k*2*math.pi/n),y+d+.012*math.sin(k*2*math.pi/n))for k in range(n)]
    ext(m,f'fixed_decorative_stem_{j}_{side}_{d}',poly,'z',min(z-.0004*sgn,z+.026*sgn),max(z-.0004*sgn,z+.026*sgn),1.4)
   poly=[(x+.009*math.cos(k*2*math.pi/n),z+.026*sgn+.009*math.sin(k*2*math.pi/n))for k in range(n)]
   ext(m,f'fixed_decorative_grip_{j}_{side}',poly,'y',y-h/2-.006,y+h/2+.006,1.4)
 return m
def prefab(a,d):
 n=a['name'];i=a['id'];p='PF_URB_'+n+'_'+i[-3:]+'.tscn';s='[gd_scene format=3]\n';mats={'Body':a['mat'],'Pull':'metal'}
 if a['kind']=='glazed':mats.update({'Glass':'glass','Gaskets':'gasket'})
 if a['kind']=='louver':mats.update({'Slats':'coat'})
 for k,v in mats.items():s+=f'[ext_resource type="Material" path="res://{R["materials"][v]["path"]}" id="{k}mat"]\n'
 for k,r in d.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n'
 cols={k:f'COL_URB_{n}{k}_{i[-3:]}.tres'for k in d if k.startswith('FarBody')or k in ('Glass','Slats')}
 for k,v in cols.items():s+=f'[ext_resource type="Shape3D" path="{v}" id="C{k}"]\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{i}"\nmetadata/role = "Static decorative fixed door art. No action, lock, live map or security function."\n[node name="ActualStaticCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for k,r in d.items():
  mat='Body'if 'Body'in k else'Pull'if 'Pull'in k else k
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{mat}mat")\n'
  if k.startswith('Near'):s+='visibility_range_end = 9.0\n'
  if k.startswith('Far'):s+='visibility_range_begin = 9.0\n'
  if k in cols:s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualStaticCollision"]\nshape = ExtResource("C{k}")\n'
 return p,s,cols
for a in R['assets']:
 t=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);d={}
 for tier in ['Near','Far']:
  rects=[(lo[0],lo[1],.6225,hi[1]),(.6255,lo[1],hi[0],hi[1])]if a['kind']=='paired'else[(lo[0],lo[1],hi[0],hi[1])]
  for j,r in enumerate(rects):
   m=K.Mesh('Body');shell(m,a,r,a.get('hole'),tier,np.array([.13+j*.39,.25+j*.17]));k=tier+'Body'+str(j+1);d[k]=save(m,out/('SM_URB_'+a['name']+k+'_'+a['id'][-3:]+'.obj'))
  k=tier+'Pull';d[k]=save(pull(a,tier),out/('SM_URB_'+a['name']+k+'_'+a['id'][-3:]+'.obj'))
 if a['kind']=='glazed':
  q=K.Mesh('Glass');ext(q,'separate_real_sixmm_glass',rr([.158,1.258,1.090,2.032],.001),'z',.0258,.0318,1.);d['Glass']=save(q,out/('SM_URB_'+a['name']+'Glass_'+a['id'][-3:]+'.obj'))
  q=K.Mesh('Gaskets')
  for k,a0,b0 in [('rear',.022,.0258),('front',.0318,.0356)]:ring_gasket(q,k+'_actual_shaped_glazing_edge_seal',[.1528,1.2528,1.0952,2.0372],[.162,1.262,1.086,2.028],a0,b0)
  d['Gaskets']=save(q,out/('SM_URB_'+a['name']+'Gaskets_'+a['id'][-3:]+'.obj'))
 if a['kind']=='louver':
  q=K.Mesh('Slats')
  for i,y in enumerate([.27,.355,.44,.525,.61,.695,.78,.865]):
   poly=[(y-.020,.013),(y-.015,.011),(y+.018,.044),(y+.018,.046),(y+.012,.048),(y-.020,.016)]
   ext(q,'actual_individual_angled_decorative_slat_'+str(i+1),poly,'x',.181,1.067,0.064)
  d['Slats']=save(q,out/('SM_URB_'+a['name']+'Slats_'+a['id'][-3:]+'.obj'))
 pr,s,cols=prefab(a,d);(out/pr).write_text(s);g={'recipe':a,'roles':d,'prefab':pr,'prefab_sha256':sha(out/pr),'collision_outputs':cols,'generation_seconds':time.monotonic()-t};(out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n')
 print(a['id'],a['name'],g['generation_seconds'],[(k,r['triangles'])for k,r in d.items()],flush=True)
