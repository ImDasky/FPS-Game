from pathlib import Path
import hashlib,json,sys,time,math,importlib.util
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
D=Path(__file__).resolve().parents[1];Kp,hp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/stair-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha']and sha(hp)==R['concrete_height_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K);H=gaussian_filter(np.asarray(Image.open(hp),float)/65535,1.,mode='wrap');med=np.median(H)
def add(m,n,p,lo,hi,xf,tile):
 t=K.Mesh(n);K.extrude(t,n,p,lo,hi,xf);m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,n)
def orient(m,v,f,uv,sm,n):
 ed={}
 for i,t in enumerate(f):
  for a,b in zip(t,[t[1],t[2],t[0]]):ed.setdefault(tuple(sorted((a,b))),[]).append((i,a,b))
 assert all(len(q)==2 for q in ed.values());fl={0:False};todo=[0]
 while todo:
  i=todo.pop();t=f[i]
  for a,b in zip(t,[t[1],t[2],t[0]]):
   ee=ed[tuple(sorted((a,b)))];j,u,w=ee[1]if ee[0][0]==i else ee[0];q=fl[i]^((u,w)==(a,b))
   if j in fl:assert fl[j]==q
   else:fl[j]=q;todo.append(j)
 assert len(fl)==len(f)
 for i,b in fl.items():
  if b:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=np.asarray(uv[i])[[0,2,1]]
 m.add(v,f,uv,sm,n)
def box(m,n,x0,x1,y0,y1,z0,z1,tile,bev=0):
 b=bev;p=[(x0+b,z0),(x1-b,z0),(x1,z0+b),(x1,z1-b),(x1-b,z1),(x0+b,z1),(x0,z1-b),(x0,z0+b)]if b else[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
 add(m,n,p,y0,y1,lambda y,x,z:(x,y,z),tile)
def tube(m,n,a,b,r,segments=12):
 a=np.asarray(a,float);b=np.asarray(b,float);ax=(b-a)/np.linalg.norm(b-a);ref=np.array([1.,0.,0.])if abs(ax[0])<.8 else np.array([0.,0.,1.]);u=np.cross(ax,ref);u/=np.linalg.norm(u);v=np.cross(ax,u);p=[(r*math.cos(i*2*math.pi/segments),r*math.sin(i*2*math.pi/segments))for i in range(segments)]
 add(m,n,p,0,np.linalg.norm(b-a),lambda t,x,y:tuple(a+t*ax+x*u+y*v),.064)
def deck(m,n,w,z0,z1,y,tier='Shared',depress_back=.005,depress_front=.005,thickness=.15,photo=False):
 # Actual closed physical deck. Distinct .002m outer lip plateau and 7mm bevel, measured existing receivers.
 nx=max(2,math.ceil(w/(.14 if tier=='Near'else .45)));nz=max(2,math.ceil((z1-z0)/(.14 if tier=='Near'else .45)))
 X=np.unique(np.round(np.r_[np.linspace(0,w,nx+1),.002,.009,w-.009,w-.002],9));Z=np.unique(np.round(np.r_[np.linspace(z0,z1,nz+1),z0+.002,z0+.009,z1-.009,z1-.002],9));nx=len(X);nz=len(Z);N=nx*nz;vv=[];f=[];uv=[];sm=[]
 for j in [0,1]:
  for zz in Z:
   for xx in X:
    if j==0:h=y-thickness
    else:
     def edge(d,v):return -v*max(0.,min(1.,(.009-d)/.007))
     h=y+min(edge(xx,.005),edge(w-xx,.005),edge(zz-z0,depress_back),edge(z1-zz,depress_front))
     if photo and tier=='Near':
      e=min(xx,w-xx,zz-z0,z1-zz);t=np.clip((e-.009)/.035,0,1);h+=float(K.sample(H,np.array([[xx/1.4+.17,(zz-z0)/1.4+.23]]))[0]-med)*.003*t*t*(3-2*t)
    vv.append([xx,h,zz])
 for j in [0,1]:
  for iz in range(nz-1):
   for ix in range(nx-1):
    a=j*N+iz*nx+ix;b=a+1;c=a+nx+1;d=a+nx;U=np.array([[X[ix],Z[iz]],[X[ix+1],Z[iz]],[X[ix+1],Z[iz+1]],[X[ix],Z[iz+1]]])/(1.4 if photo else 1.4)
    if j:f.extend([[a,c,b],[a,d,c]]);uv.extend([U[[0,2,1]],U[[0,3,2]]]);sm.extend([1 if photo else 0]*2)
    else:f.extend([[a,b,c],[a,c,d]]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 rim=list(range(nx))+[j*nx+nx-1 for j in range(1,nz)]+[(nz-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(nz-2,0,-1)]
 for a,b in zip(rim,rim[1:]+rim[:1]):
  Q=np.array(vv)[[a,b,b+N,a+N]];L=np.linalg.norm(Q[1]-Q[0]);U=np.array([[0,0],[L,0],[L,thickness],[0,thickness]])/1.4;f.extend([[b,a,a+N],[b,a+N,b+N]]);uv.extend([U[[1,0,3]],U[[1,3,2]]]);sm.extend([0,0])
 m.add(vv,f,uv,sm,n)
def metal_stair_assets(a):
 w=a['width'];r=a['rise']/a['count'];run=a['run'];L=a['length'];m=K.Mesh('treads')
 for i in range(a['count']):
  t=i*run;h=(i+1)*r
  p=[(t-.008,h-.028),(t-.008,h-.008),(t-.003,h),(t+run-.003,h),(t+run,h-.003),(t+run,h-.035),(t,h-.035)]
  add(m,'actual_open_separate_formed_tread_'+str(i+1),p,0,w,lambda x,u,y:(x,y,-u),1.4)
 treads=m;m=K.Mesh('landings');deck(m,'real_lower_landing',w,0,.5,0,depress_back=.0028,depress_front=.005,thickness=.15);deck(m,'real_upper_landing',w,a['upper_end_z'],-L,a['rise'],depress_back=.005,depress_front=.0028,thickness=.15);landings=m
 m=K.Mesh('sides');p=[(0,-.18),(L,a['rise']-.18),(L,a['rise']+.04),(0,.04)]
 for x0,x1 in [(.025,.075),(w-.075,w-.025)]:
  add(m,'actual_separate_side_stringer_'+str(x0),p,x0,x1,lambda x,u,y:(x,y,-u),1.4)
  for i in range(a['count']):
   u=i*run+run/2;h=(i+1)*r
   box(m,'actual_individual_tread_seat_'+str([i,x0]),max(0,x0-.006),min(w,x1+.020),h-.09,h-.035,-u-.045,-u+.045,1.4,.003)
 sides=m;m=K.Mesh('rails')
 for x in [.045,w-.045]:
  pts=[]
  for i in [0,2,4,5]:
   u=(i+.5)*run;h=(i+1)*r;P=(x,h+1.,-u);pts.append(P);tube(m,'actual_tread_post_'+str([x,i]),(x,h-.002,-u),P,.017)
  tube(m,'actual_stair_sloped_handrail_'+str(x),pts[0],pts[-1],.020,16)
  for zz in [-2.17,-2.60]:
   tube(m,'actual_upper_landing_post_'+str([x,zz]),(x,a['rise']-.002,zz),(x,a['rise']+1,zz),.017)
  tube(m,'actual_landing_return_hand_rail_'+str(x),pts[-1],(x,a['rise']+1,-2.60),.020,16)
 return [('Treads',treads,'metal'),('Landings',landings,'metal'),('Strings',sides,'metal'),('Rail',m,'coat')]
def landing_assets(a):
 w=a['width'];D0=a['depth'];rows=[]
 for t in ['Near','Far']:
  m=K.Mesh('deck');deck(m,'actual_closed_transfer_platform_'+t,w,0,D0,0,t,.005,.00158,.18,True);rows.append((t,m,'cast'))
 m=K.Mesh('underside')
 # Physical edge apron; does not project across exact old floor/stair connection faces.
 for x in [.30,1.70]:
  p=[(-.18,.04),(-.23,.06),(-.23,1.94),(-.18,1.96)];add(m,'real_underside_transfer_rib_'+str(x),p,x-.055,x+.055,lambda xx,y,z:(xx,y,z),1.4)
 rows.append(('Underside',m,'cast'));m=K.Mesh('rails')
 # Decorative rails terminate into single post bodies, short return wings preserve 1.5m stair socket.
 for x in [.045,w-.045]:
  for z in [.045,1.,1.955]:tube(m,'actual_landing_side_post_'+str([x,z]),(x,-.001,z),(x,1.,z),.020,12)
  tube(m,'actual_side_rail_'+str(x),(x,.97,.045),(x,.97,1.955),.020,16)
 for x0,x1 in [(.045,.25),(1.955,1.75)]:
  tube(m,'actual_socket_return_terminal_post_'+str(x1),(x1,-.001,1.955),(x1,1.,1.955),.020,12)
  tube(m,'actual_short_socket_return_'+str(x0),(x0,.97,1.955),(x1,.97,1.955),.020,16)
 rows.append(('Rail',m,'coat'));return rows
def save(m,p,mat):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original static architectural game artwork. Metres, not real stair safety design.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c,'material':mat}
def collision(a):
 if a['kind']=='landing':return [{'name':'Landing','kind':'box','size':[2,.18,2],'center':[1,-.09,1]}]
 L=a['length'];d=a['run'];w=a['width'];h=a['rise'];cs=[]
 for j,(u0,y0,u1,y1)in enumerate([(-d*.5,0,L-d*.5,h),(L-d*.5,h,L,h)]):
  pts=[(x,yy,-u)for u,y in [(u0,y0),(u1,y1)]for x in [0,w]for yy in [y-.18,y]]
  cs.append({'name':'ContinuousRun'+str(j),'kind':'convex','points':pts})
 for name,z0,z1,y in [('LowerLanding',0,.5,0),('UpperLanding',a['upper_end_z'],-L,h)]:
  cs.append({'name':name,'kind':'box','size':[w,.18,z1-z0],'center':[w/2,y-.09,(z0+z1)/2]})
 return cs
for a in R['assets']:
 t=time.monotonic();n=a['name'];id=a['id'];out=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';out.mkdir(parents=True);roles={}
 for k,m,mat in (metal_stair_assets(a)if a['kind']=='metal'else landing_assets(a)):roles[k]=save(m,out/('SM_URB_'+n+k+'_'+id[-3:]+'.obj'),mat)
 cs=collision(a);fn='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n';rc=f'COL_URB_{n}ActualRail_{id[-3:]}.tres'
 for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["mats"][r["material"]]}" id="M{k}"]\n'
 s+=f'[ext_resource type="Shape3D" path="{rc}" id="RailCol"]\n'
 for i,c in enumerate(cs):
  if c['kind']=='box':s+=f'[sub_resource type="BoxShape3D" id="C{i}"]\nsize = Vector3('+','.join(map(str,c['size']))+')\n'
  else:s+=f'[sub_resource type="ConvexPolygonShape3D" id="C{i}"]\nmargin = 0.0\npoints = PackedVector3Array('+','.join('%.8f'%x for p in c['points']for x in p)+')\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "{a["description"]}"\n'
 for k,r in roles.items():
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
  if k in ['Near','Far']:s+=f'visibility_range_{"end"if k=="Near"else"begin"} = 7.0\n'
 s+='[node name="WalkProxy" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for i,c in enumerate(cs):
  s+=f'[node name="{c["name"]}" type="CollisionShape3D" parent="WalkProxy"]\nshape = SubResource("C{i}")\n'
  if c["kind"]=="box":s+='position = Vector3('+','.join(map(str,c['center']))+')\n'
 s+='[node name="ActualRailCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="Rail" type="CollisionShape3D" parent="ActualRailCollision"]\nshape = ExtResource("RailCol")\n'
 (out/fn).write_text(s);g={'recipe':a,'roles':roles,'colliders':cs,'rail_collision':rc,'prefab':fn,'prefab_sha256':sha(out/fn),'generation_seconds':time.monotonic()-t};(out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(id,g['generation_seconds'],[(k,r['triangles'])for k,r in roles.items()])
