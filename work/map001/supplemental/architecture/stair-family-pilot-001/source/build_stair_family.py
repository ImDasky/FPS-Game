from pathlib import Path
import time,json,hashlib,sys,importlib.util,math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parents[1];Kp,hp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/stair-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256']and sha(hp)==R['height_sha256'];q=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(q);q.loader.exec_module(K)
H=gaussian_filter(np.asarray(Image.open(hp),float)/65535,1.0,mode='wrap');med=np.median(H)
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original fictional static architecture real concrete stair geometry.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def mapf(f,u,v,y):
 q=np.array(f['origin'])+np.array(f['axis'])*u+np.array(f['right'])*v;return(q[0],y,q[1])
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
def addcore(m,a):
 for j,f in enumerate(a['flights']):
  r=f['rise'];n=f['count'];d=f['run'];y=f['height'];L=n*d;top=[(0,y+r-.035)]
  for i in range(n):
   top.append(((i+1)*d,y+(i+1)*r-.035))
   if i<n-1:top.append(((i+1)*d,y+(i+2)*r-.035))
  p=[(0,y-.18),(L,y+n*r-.18)]+top[::-1]
  K.extrude(m,f'closed_single_formed_stair_flight_{j+1}',p,0,a['width'],lambda v,u,y:mapf(f,u,v,y))
 for j,l in enumerate(a['landings']):
  x,z,X,Z=l['rect'];y=l['y'];K.extrude(m,f'closed_landing_subslab_{j+1}',[(x,z),(X,z),(X,Z),(x,Z)],y-.18,y-.035,lambda y,x,z:(x,y,z))
def cap(m,name,rect,base,y,tier):
 # Actual full 35mm tread cap with 3mm curving edge and source physical top relief, no normal-map substitute.
 u0,v0,u1,v1=rect;near=tier=='Near';bev=.003;step=.15 if near else .42
 U=np.linspace(u0+bev,u1-bev,max(1,math.ceil((u1-u0-2*bev)/step))+1);V=np.linspace(v0+bev,v1-bev,max(1,math.ceil((v1-v0-2*bev)/step))+1)
 xx,zz=np.meshgrid(U,V);uvloc=np.column_stack([xx.ravel(),zz.ravel()]);v0s=np.array([base(u,v,y)for u,v in uvloc]);tex=v0s[:,[0,2]]/1.4
 e=np.min(np.column_stack([uvloc[:,0]-U[0],U[-1]-uvloc[:,0],uvloc[:,1]-V[0],V[-1]-uvloc[:,1]]),axis=1);fade=np.clip(e/.025,0,1);fade=fade*fade*(3-2*fade)
 disp=(K.sample(H,tex)-med)*.0048*fade if near else np.zeros(len(tex));v0s[:,1]+=disp
 verts=v0s.tolist();f=[];uv=[];sm=[];nx=len(U);nz=len(V)
 def add(t,q,s):f.append(t);uv.append(q);sm.append(s)
 for j in range(nz-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx+1;d=a+nx;add([a,b,c],tex[[a,b,c]],1);add([a,c,d],tex[[a,c,d]],1)
 border=list(range(nx))+[j*nx+nx-1 for j in range(1,nz)]+[(nz-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(nz-2,0,-1)]
 t=uvloc[border];norm=(t-[U[0],V[0]])/np.array([U[-1]-U[0],V[-1]-V[0]]);N=len(border)
 stages=[(.0012,-.001), (0.,-.0028),(0.,-.035)]if near else[(0.,-.0028),(0.,-.035)]
 prev=border;old=np.asarray(verts)[prev]
 for off,dep in stages:
  A=np.array([u0+off,v0+off]);B=np.array([u1-off,v1-off]);q=A+norm*(B-A)
  new=[len(verts)+i for i in range(N)];verts.extend([base(u,v,y+dep)for u,v in q]);now=np.asarray(verts)[new]
  for i in range(N):
   j=(i+1)%N;L=np.linalg.norm(old[j]-old[i]);h=np.linalg.norm(now[i]-old[i]);P=np.array([[0,0],[L,0],[L,h],[0,h]])/1.4
   add([prev[i],prev[j],new[j]],P[[0,1,2]],0);add([prev[i],new[j],new[i]],P[[0,2,3]],0)
  prev=new;old=now
 center=len(verts);verts.append(base((u0+u1)/2,(v0+v1)/2,y-.035));p=np.asarray(verts)
 for i in range(N):
  j=(i+1)%N;t=[prev[j],prev[i],center];add(t,p[t][:,[0,2]]/1.4,0)
 orient(m,verts,f,uv,sm,name)
 return [float(disp.min()),float(disp.max())]
def caps(m,a,tier):
 d=[]
 for j,f in enumerate(a['flights']):
  for i in range(f['count']):
   u=i*f['run'];y=f['height']+(i+1)*f['rise'];d.append(cap(m,f'actual_individual_nosed_tread_{j+1}_{i+1}',(u-.006,0,u+f['run'],a['width']),lambda u,v,y:mapf(f,u,v,y),y,tier))
 for j,l in enumerate(a['landings']):
  x,z,X,Z=l['rect'];d.append(cap(m,f'actual_landing_top_{j+1}',(x,z,X,Z),lambda u,v,y:(u,y,v),l['y'],tier))
 return [min(c[0]for c in d),max(c[1]for c in d)]
def tube(m,name,a,b,r,n=12,tile=.064):
 a=np.array(a,float);b=np.array(b,float);ax=(b-a)/np.linalg.norm(b-a);ref=np.array([1.,0.,0.])if abs(ax[0])<.8 else np.array([0.,0.,1.]);u=np.cross(ax,ref);u/=np.linalg.norm(u);v=np.cross(ax,u)
 p=[(r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n))for i in range(n)];tmp=K.Mesh('tube');K.extrude(tmp,name,p,0,np.linalg.norm(b-a),lambda t,x,y:tuple(a+t*ax+x*u+y*v));m.add(tmp.v,tmp.f,np.asarray(tmp.uv)*1.4/tile,tmp.sm,name)
def rails(m,a):
 if not a['rail']:return
 for j,f in enumerate(a['flights']):
  N=f['count'];run=f['run'];rise=f['rise'];u=[(i+.5)*run for i in sorted(set([0,N-1]+list(range(0,N,3))))]
  for side in [.045,a['width']-.045]:
   ys=[f['height']+rise*(t/run+.5)+1.0 for t in u]
   for k,(t,y)in enumerate(zip(u,ys)):
    tube(m,f'rail_post_{j}_{side}_{k}',mapf(f,t,side,y-1.002),mapf(f,t,side,y),.016,12)
   tube(m,f'actual_slope_handrail_{j}_{side}',mapf(f,u[0],side,ys[0]),mapf(f,u[-1],side,ys[-1]),.020,16)
 # Only real decorative tube rails; no visual full invisible guard plane.
 if a['id']=='A-STAIR_LANDING-004':
  for j,(A,B) in enumerate([((.045,1.998,-3.255),(1.455,1.998,-3.255)),((.045,1.998,-3.255),(.045,1.998,-1.845))]):
   tube(m,'outer_landing_top_rail_'+str(j),A,B,.020,16)
   for i,P in enumerate([A,tuple((np.array(A)+np.array(B))/2),B]):tube(m,f'outer_landing_post_{j}_{i}',(P[0],.998,P[2]),P,.016,12)
def collision(a):
 cs=[]
 for j,f in enumerate(a['flights']):
  n=f['count'];r=f['rise'];d=f['run'];y=f['height'];L=n*d
  for k,(u0,y0,u1,y1)in enumerate([(-d*.5,y,L-d*.5,y+n*r),(L-d*.5,y+n*r,L,y+n*r)]):
   pts=[mapf(f,u,v,yy)for u,h in [(u0,y0),(u1,y1)]for v in [0,a['width']]for yy in [h-.18,h]]
   cs.append({'name':f'ContinuousRun{j+1}_{k}','kind':'convex','points':pts})
 for j,l in enumerate(a['landings']):
  x,z,X,Z=l['rect'];y=l['y'];cs.append({'name':f'Landing{j+1}','kind':'box','size':[X-x,.18,Z-z],'center':[(x+X)/2,y-.09,(z+Z)/2]})
 return cs
def prefab(a,d,cols):
 n=a['name'];id=a['id'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="concrete"]\n'
 if 'Rail'in d:s+='[ext_resource type="Material" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres" id="coat"]\n'
 for role,r in d.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{role}"]\n'
 rc='COL_URB_'+n+'ActualDecorativeRail_'+id[-3:]+'.tres'if 'Rail'in d else None
 if rc:s+=f'[ext_resource type="Shape3D" path="{rc}" id="RailCol"]\n'
 for i,c in enumerate(cols):
  if c['kind']=='box':s+=f'[sub_resource type="BoxShape3D" id="C{i}"]\nsize = Vector3('+','.join(map(str,c['size']))+')\n'
  else:s+=f'[sub_resource type="ConvexPolygonShape3D" id="C{i}"]\nmargin = 0.0\npoints = PackedVector3Array('+','.join('%.8f'%v for p in c['points']for v in p)+')\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Static game art. Real visible steps; independently documented pedestrian incline collision approximation. No real construction certification."\n'
 for role in d:
  s+=f'[node name="{role}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{role}")\nmaterial_override = ExtResource("{"coat"if role=="Rail"else"concrete"}")\n'
  if role in ('Near','Far'):s+=f'visibility_range_{"end"if role=="Near"else"begin"} = 7.0\n'
 s+='[node name="WalkProxy" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for i,c in enumerate(cols):
  s+=f'[node name="{c["name"]}" type="CollisionShape3D" parent="WalkProxy"]\nshape = SubResource("C{i}")\n'
  if c['kind']=='box':s+='position = Vector3('+','.join(map(str,c['center']))+')\n'
 if rc:s+='[node name="ActualRailCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="Rail" type="CollisionShape3D" parent="ActualRailCollision"]\nshape = ExtResource("RailCol")\n'
 return p,s,rc
for a in R['assets']:
 t=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);d={};rel={};m=K.Mesh('Core');addcore(m,a);d['Core']=save(m,out/('SM_URB_'+a['name']+'Core_'+a['id'][-3:]+'.obj'))
 for tier in ['Near','Far']:
  m=K.Mesh(tier);rel[tier]=caps(m,a,tier);d[tier]=save(m,out/('SM_URB_'+a['name']+tier+'_'+a['id'][-3:]+'.obj'))
 if a['rail']:
  m=K.Mesh('Rail');rails(m,a);d['Rail']=save(m,out/('SM_URB_'+a['name']+'Rail_'+a['id'][-3:]+'.obj'))
 col=collision(a);p,s,rc=prefab(a,d,col);(out/p).write_text(s);g={'recipe':a,'roles':d,'source_relief_m':rel,'colliders':col,'prefab':p,'prefab_sha256':sha(out/p),'rail_collision_output':rc,'generation_seconds':time.monotonic()-t}
 (out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(a['id'],a['name'],g['generation_seconds'],[(k,r['triangles'])for k,r in d.items()],rel,flush=True)
