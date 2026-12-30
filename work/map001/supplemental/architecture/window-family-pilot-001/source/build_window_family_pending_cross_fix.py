from pathlib import Path
import sys,json,hashlib,math,time,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/window-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256'];s=importlib.util.spec_from_file_location('Kernel',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K)
def save(m,p):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original actual static unglazed architectural frame component.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def loop(d,ch):
 x=.6-d;y=.675-d
 return np.array([(x-ch,y),(-x+ch,y),(-x,y-ch),(-x,-y+ch),(-x+ch,-y),(x-ch,-y),(x,-y+ch),(x,y-ch)])+np.array([.6,.675])
def sweep(m,name,profile,tile,ch,wood=False):
 rr=[loop(d,ch)for d,z in profile];v=[(x,y,z)for p,(d,z)in zip(rr,profile)for x,y in p];f=[];uv=[];sm=[];N=8;P=len(rr)
 arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(rr[0],-1,axis=0)-rr[0],axis=1))];p=np.array(profile);vs=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))]
 for j in range(P):
  k=(j+1)%P
  for i in range(N):
   l=(i+1)%N;a=j*N+i;b=j*N+l;c=k*N+l;d=k*N+i
   f.extend([(a,b,c),(a,c,d)]);U=np.array([[arc[i],vs[j]],[arc[i+1],vs[j]],[arc[i+1],vs[j+1]],[arc[i],vs[j+1]]])/tile
   if wood:U=U[:,::-1]
   uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 m.add(v,f,uv,sm,name)
def ext(m,name,p,z0,z1,tile):
 q=K.Mesh('tmp');K.extrude(q,name,p,z0,z1,lambda z,x,y:(x,y,z));m.add(q.v,q.f,np.asarray(q.uv)*1.4/tile,q.sm,name)
def cross_poly(width,xe,ye):
 x=.6;y=.675;w=width/2
 return [(x-w,ye[0]),(x+w,ye[0]),(x+w,y-w),(xe[1],y-w),(xe[1],y+w),(x+w,y+w),(x+w,ye[1]),(x-w,ye[1]),(x-w,y+w),(xe[0],y+w),(xe[0],y-w),(x-w,y-w)]
def cross_loft(m,profile,tile):
 points=[];f=[];uv=[];sm=[];P=len(profile)
 rr=[np.array(cross_poly(w,(.047,1.153),(.047,1.303)))for w,z in profile];N=len(rr[0])
 for (w,z),p in zip(profile,rr):points.extend([(x,y,z)for x,y in p])
 for j in range(P-1):
  rr0=rr[j];rr1=rr[j+1];z0=profile[j][1];z1=profile[j+1][1]
  L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(rr0,-1,axis=0)-rr0,axis=1))]
  for i in range(N):
   k=(i+1)%N;A=j*N+i;B=j*N+k;C=(j+1)*N+k;E=(j+1)*N+i
   h=math.sqrt((z1-z0)**2+(profile[j+1][0]-profile[j][0])**2/4);U=np.array([[L[i],0],[L[i+1],0],[L[i+1],h],[L[i],h]])/tile
   f.extend([(A,B,C),(A,C,E)]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 for j in [0,P-1]:
  poly=rr[j];q=K.Mesh('cap');K.extrude(q,'cap',poly,0,1,lambda z,x,y:(x,y,z));lookup={tuple(np.round(p,8)):i for i,p in enumerate(poly)}
  for t in q.f:
   v=np.asarray(q.v)[t]
   if np.ptp(v[:,2])>1e-8 or v[0,2]>.5:continue
   tri=[j*N+lookup[tuple(np.round(p[:2],8))]for p in v];f.append(tri);uv.append(v[:,:2]/tile);sm.append(0)
 # actual directed two-incidence orient connected cross surface, preserve exact source.
 ed={}
 for j,t in enumerate(f):
  for a,b in zip(t,[t[1],t[2],t[0]]):ed.setdefault(tuple(sorted((a,b))),[]).append((j,a,b))
 assert all(len(e)==2 for e in ed.values());fl={0:False};todo=[0]
 while todo:
  j=todo.pop();t=f[j]
  for a,b in zip(t,[t[1],t[2],t[0]]):
   e=ed[tuple(sorted((a,b)))];k,u,w=e[1]if e[0][0]==j else e[0];val=fl[j]^((u,w)==(a,b))
   if k in fl:assert fl[k]==val
   else:fl[k]=val;todo.append(k)
 assert len(fl)==len(f)
 for j,yes in fl.items():
  if yes:f[j]=[f[j][0],f[j][2],f[j][1]];uv[j]=np.asarray(uv[j])[[0,2,1]]
 m.add(points,f,uv,sm,'single_closed_fourlight_cross_muntin_with_actual_rebated_shoulders')
def body(a,tier):
 m=K.Mesh('Frame');d=a['frame_inset_m'];near=tier=='Near';wood=a['material']=='wood';tile=R['mats'][a['material']]['tile_m']
 # True molded solid wood or folded-form broad profile. Continuous inner glazing rebate at middle depth, not a painted line.
 outer=[(.001,-.151),(.004,-.156),(d-.010,-.156),(d-.006,-.150),(d-.006,-.108),(d,-.105),(d,-.089),(d-.017,-.089),(d-.017,-.049),(d-.022,-.041),(.006,-.041),(.001,-.045)]if near else[(.001,-.151),(.004,-.156),(d-.010,-.156),(d-.006,-.150),(d-.006,-.108),(d,-.105),(d,-.089),(d-.017,-.089),(d-.017,-.049),(.006,-.041),(.001,-.045)]
 sweep(m,'outer_continuous_actual_frame_with_glazing_rebate',outer,tile,.003,wood)
 if a['kind']=='cross':cross_loft(m,[(.044,-.149),(.050,-.145),(.050,-.108),(.058,-.105),(.058,-.089),(.042,-.088),(.042,-.049),(.046,-.044)]if near else[(.044,-.149),(.050,-.145),(.058,-.105),(.058,-.089),(.042,-.088),(.046,-.044)],tile)
 if a['kind']=='arch':
  n=28 if near else 14;arc=[(.6-.550*math.cos(t*math.pi/n),.79+.455*math.sin(t*math.pi/n))for t in range(n+1)]
  # Closed solid rectangular rough-opening arch spandrel. Upper corners retained, open rounded inner aperture below.
  ext(m,'actual_curved_head_spandrel',arc+[(1.150,1.305),(.050,1.305)],-.143,-.060,tile)
  # True shaped curved interior lip at front, overlaps spandrel in hidden material depth but not coplanar surfaces.
  outerarc=[(.6-.548*math.cos(t*math.pi/n),.79+.458*math.sin(t*math.pi/n))for t in range(n+1)]
  innerarc=[(.6-.528*math.cos(t*math.pi/n),.79+.435*math.sin(t*math.pi/n))for t in range(n+1)]
  ext(m,'closed_actual_arch_rebate_lip',outerarc+innerarc[::-1],-.085,-.050,tile)
 return m
def prefab(a,d):
 n=a['name'];i=a['id'];p='PF_URB_'+n+'_'+i[-3:]+'.tscn';s='[gd_scene format=3]\n'
 for role,mat in [('Frame',a['material']),('Seal','seal')]:s+=f'[ext_resource type="Material" path="res://{R["mats"][mat]["path"]}" id="{role}mat"]\n'
 for role in ['Near','Far','Seal']:s+=f'[ext_resource type="Mesh" path="{d[role]["file"]}" id="{role}"]\n'
 col='COL_URB_'+n+'ActualFrame_'+i[-3:]+'.tres'
 s+=f'[ext_resource type="Shape3D" path="{col}" id="collision"]\n[node name="{n}" type="Node3D"]\nmetadata/id = "{i}"\nmetadata/role = "Static unglazed frame component. Separate actual future glazing. No functionality or live map."\n'
 for tier in ['Near','Far']:s+=f'[node name="{tier}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{tier}")\nmaterial_override = ExtResource("Framemat")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 9.0\n'
 s+='[node name="MountSeal" type="MeshInstance3D" parent="."]\nmesh = ExtResource("Seal")\nmaterial_override = ExtResource("Sealmat")\n[node name="ActualOpenFrameCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="ActualFarShape" type="CollisionShape3D" parent="ActualOpenFrameCollision"]\nshape = ExtResource("collision")\n'
 return p,s,col
for a in R['assets'][1:]:
 t=time.monotonic();p=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';p.mkdir(parents=True,exist_ok=True);assert not any(p.iterdir());d={}
 for tier in ['Near','Far']:d[tier]=save(body(a,tier),p/('SM_URB_'+a['name']+tier+'_'+a['id'][-3:]+'.obj'))
 seal=K.Mesh('Seal');sweep(seal,'continuous_true_mounting_elastomer',[(.0002,-.105),(.001,-.096),(.004,-.094),(.007,-.097),(.007,-.111),(.004,-.114),(.001,-.112)],1.,.002,False);d['Seal']=save(seal,p/('SM_URB_'+a['name']+'MountSeal_'+a['id'][-3:]+'.obj'))
 pr,s,col=prefab(a,d);(p/pr).write_text(s);g={'recipe':a,'roles':d,'prefab':pr,'prefab_sha256':sha(p/pr),'collision_output':col,'generation_seconds':time.monotonic()-t};(p/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(a['id'],a['name'],g['generation_seconds'],[(k,r['triangles'])for k,r in d.items()],flush=True)
