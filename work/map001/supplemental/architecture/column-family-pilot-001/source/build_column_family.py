from pathlib import Path
import hashlib,importlib.util,json,math,sys,time
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parents[1];Kp,hp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/column-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256'] and sha(hp)==R['concrete_height_sha256']
S=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(S);S.loader.exec_module(K);H=gaussian_filter(np.asarray(Image.open(hp),float)/65535,1.1,mode='wrap');med=np.median(H)
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original fictional game environment column. Actual closed geometry in metres.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def ring(kind,r,N,bevel=.012):
 if kind=='round':return np.array([(r*math.cos(i*2*math.pi/N),r*math.sin(i*2*math.pi/N))for i in range(N)])
 p=np.array([[-r+bevel,-r],[r-bevel,-r],[r,-r+bevel],[r,r-bevel],[r-bevel,r],[-r+bevel,r],[-r,r-bevel],[-r,-r+bevel]])
 # physical chamfer facets unchanged; Near adds broad-face intermediate samples.
 return np.array([a+(p[(i+1)%8]-a)*j/N for i,a in enumerate(p)for j in range(N)])
def close_loft(m,name,st,kind,tier,tile,micro=False):
 near=tier=='Near';N=(32 if near else 16)if kind=='round'else(3 if near else 1);positions=[];f=[];uv=[];sm=[];relief=[]
 # Retain actual explicit molding stations. Add bounded longitudinal support only to the broad shaft for authentic height source.
 q=[]
 for i,(y,r)in enumerate(st):
  if i:
   a,b=st[i-1];count=max(1,math.ceil((y-a)/(.19 if near else .65)))if micro else 1
   q.extend([(a+(y-a)*j/count,b+(r-b)*j/count)for j in range(count)])
 q.append(st[-1])
 for y,r in q:
  poly=ring(kind,r,N,min(.012,r*.20));n=len(poly);arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(poly,-1,axis=0)-poly,axis=1))]
  tex=np.column_stack([arc[:-1],np.full(n,y)])/tile
  d=np.zeros(n)
  if micro and near and y>0.12 and y<st[-1][0]-.12:
   # Only true source-derived height along vertical shaft. Preserve physical molded end profile and max footprint.
   v=K.sample(H,tex)-med;d=v*.0045
   if kind=='square':
    # Chamfer corners preserve hard architectural arris. Mid-facet source relief only.
    d[np.arange(n)%N==0]=0.
   d=np.clip(d,-.0012,.0008)
  if kind=='round':norm=poly/np.linalg.norm(poly,axis=1)[:,None]
  else:
   e=np.roll(poly,-1,axis=0)-poly;norm=np.column_stack([e[:,1],-e[:,0]])/np.linalg.norm(e,axis=1)[:,None]
  p=poly+d[:,None]*norm;positions.extend([(x,y,z)for x,z in p]);relief.extend(d.tolist())
  if len(positions)>n:
   j=len(positions)//n-2;a=q[j][0];b=q[j+1][0]
   prev=np.asarray(positions)[j*n:(j+1)*n][:,[0,2]];arcp=np.r_[0,np.cumsum(np.linalg.norm(np.roll(prev,-1,axis=0)-prev,axis=1))];arcn=np.r_[0,np.cumsum(np.linalg.norm(np.roll(poly,-1,axis=0)-poly,axis=1))]
   # UV perimeter based on physical undeformed nominal previous ring, not altered by displacement.
   pp=ring(kind,q[j][1],N,min(.012,q[j][1]*.2));arcp=np.r_[0,np.cumsum(np.linalg.norm(np.roll(pp,-1,axis=0)-pp,axis=1))]
   for k in range(n):
    l=(k+1)%n;A=j*n+k;B=j*n+l;C=(j+1)*n+l;E=(j+1)*n+k
    f.extend([(A,B,C),(A,C,E)]);U=np.array([[arcp[k],a],[arcp[k+1],a],[arcn[k+1],b],[arcn[k],b]])/tile;uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([1 if kind=='round'else k//N+2]*2)
 v=np.asarray(positions)
 for j in [0,len(q)-1]:
  y=q[j][0];center=len(positions);positions.append((0,y,0))
  for k in range(n):
   l=(k+1)%n;A=j*n+k;B=j*n+l;t=(B,A,center)if j==0 else(A,B,center);f.append(t);uv.append(np.asarray(positions)[list(t)][:,[0,2]]/tile);sm.append(0)
 m.add(positions,f,uv,sm,name);return [min(relief),max(relief)]
def steel(a,tier):
 m=K.Mesh('Coat');tile=R['mats']['coat']['tile'];top=a['visual_top']
 # Open H cross section with real visible web and flanges, small angled root returns. Entire post is one closed concave extruded solid.
 p=[(-.115,-.110),(.115,-.110),(.115,-.087),(.018,-.087),(.012,-.081),(.012,.081),(.018,.087),(.115,.087),(.115,.110),(-.115,.110),(-.115,.087),(-.018,.087),(-.012,.081),(-.012,-.081),(-.018,-.087),(-.115,-.087)]
 if tier=='Far':p=[(-.115,-.110),(.115,-.110),(.115,-.087),(.012,-.087),(.012,.087),(.115,.087),(.115,.110),(-.115,.110),(-.115,.087),(-.012,.087),(-.012,-.087),(-.115,-.087)]
 tmp=K.Mesh('H');K.extrude(tmp,'true_open_H_web_and_flanges',p,.018,top-.018,lambda y,x,z:(x,y,z));m.add(tmp.v,tmp.f,np.asarray(tmp.uv)*1.4/tile,tmp.sm,'true_open_H_web_and_flanges')
 # Actual separate chamfered bearing plate pieces (visible shoulders and true thickness).
 close_loft(m,'lower_actual_foot_plate',[(-.00045,.155),(.0015,.16),(.016,.16),(.018,.155)],'square',tier,tile)
 close_loft(m,'upper_actual_cap_plate',[(top-.018,.155),(top-.016,.16),(top-.0015,.16),(top,.155)],'square',tier,tile)
 # Small fixed decorative polygonal caps, no operational fastener or strength design.
 n=12 if tier=='Near'else 8
 for x in [-.132,.132]:
  for z in [-.132,.132]:
   poly=[(.010*math.cos(i*2*math.pi/n),.010*math.sin(i*2*math.pi/n))for i in range(n)];t=K.Mesh('cap');K.extrude(t,'fixed_visual_mount_cap',poly,.016,.028,lambda y,u,v:(x+u,y,z+v));m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,'fixed_visual_mount_cap_'+str((x,z)))
 return m
def collision(a):
 if a['kind']=='steel':
  out=[]
  for name,size,pos in [('Web',[.024,a['nominal_top']-.036,.174],[0,a['nominal_top']/2,0]),('FlangeA',[.23,a['nominal_top']-.036,.023],[0,a['nominal_top']/2,-.0985]),('FlangeB',[.23,a['nominal_top']-.036,.023],[0,a['nominal_top']/2,.0985]),('Foot',[.32,.018,.32],[0,.009,0]),('Cap',[.32,.018,.32],[0,a['nominal_top']-.009,0])]:out.append({'name':name,'kind':'box','size':size,'center':pos})
  return out
 out=[];prof=a['profile'];kind=a['kind'];count=16 if kind=='round'else 1
 for i,((y0,r0),(y1,r1)) in enumerate(zip(prof,prof[1:])):
  y0=max(0.,y0);y1=min(a['nominal_top'],y1)
  if y1-y0<.0001:continue
  pts=[(x,y,z)for y,r in [(y0,r0),(y1,r1)]for x,z in ring(kind,r,count,min(.012,r*.2))]
  out.append({'name':'SeatSegment'+str(i),'kind':'convex','points':pts})
 return out
def prefab(a,data,col):
 id=a['id'];n=a['name'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n'+f'[ext_resource type="Material" path="res://{R["mats"][a["material"]]["path"]}" id="mat"]\n'
 for tier in ['Near','Far']:s+=f'[ext_resource type="Mesh" path="{data[tier]["file"]}" id="{tier}"]\n'
 for i,c in enumerate(col):
  if c['kind']=='box':s+=f'[sub_resource type="BoxShape3D" id="C{i}"]\nsize = Vector3('+','.join(map(str,c['size']))+')\n'
  else:s+=f'[sub_resource type="ConvexPolygonShape3D" id="C{i}"]\nmargin = 0.0\npoints = PackedVector3Array('+','.join('%.8f'%q for p in c['points']for q in p)+')\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Static decorative game art column. No real structural engineering, no live map, no operating systems."\n'
 for tier in ['Near','Far']:s+=f'[node name="{tier}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{tier}")\nmaterial_override = ExtResource("mat")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 10.0\n'
 s+='[node name="ColumnCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for i,c in enumerate(col):
  s+=f'[node name="{c["name"]}" type="CollisionShape3D" parent="ColumnCollision"]\nshape = SubResource("C{i}")\n'
  if c['kind']=='box':s+='position = Vector3('+','.join(map(str,c['center']))+')\n'
 return p,s
for a in R['assets']:
 t=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);data={};disp={}
 for tier in ['Near','Far']:
  if a['kind']=='steel':m=steel(a,tier);disp[tier]=[0.,0.]
  else:m=K.Mesh('Concrete');disp[tier]=close_loft(m,a['kind']+'_actual_molded_column',a['profile'],a['kind'],tier,1.4,True)
  data[tier]=save(m,out/('SM_URB_'+a['name']+tier+'_'+a['id'][-3:]+'.obj'))
 col=collision(a);p,s=prefab(a,data,col);(out/p).write_text(s)
 g={'recipe':a,'roles':data,'source_relief_m':disp,'colliders':col,'prefab':p,'prefab_sha256':sha(out/p),'generation_seconds':time.monotonic()-t}
 (out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(a['id'],a['name'],g['generation_seconds'],[(k,x['triangles'])for k,x in data.items()],disp,flush=True)
