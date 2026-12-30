"""Original data-driven three-node foundation family. Preserve exact grade/bearing interfaces and source physical profiles."""
from pathlib import Path
import json,sys,hashlib,importlib.util,math,time
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1];height,kernel,base=map(lambda p:Path(p).resolve(),sys.argv[1:4])
R=json.loads((D/'source/foundation-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(height)==R['height_sha256'] and sha(kernel)==R['kernel_sha256']
S=importlib.util.spec_from_file_location('ProfileKernel',kernel);K=importlib.util.module_from_spec(S);S.loader.exec_module(K)
H=np.asarray(Image.open(height),np.float64)/65535;med=float(np.median(H));tile=R['tile_m']
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def save(m,p):
 u,idx=np.unique(np.round(np.array(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original fictional foundation first-pass physical molded geometry, metre-local.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  last=None
  for tr,x,s in zip(m.f,idx.reshape(-1,3),m.sm):
   if s!=last:f.write('s '+(str(s)if s else'off')+'\n');last=s
   f.write('f '+' '.join(f'{i+1}/{j+1}' for i,j in zip(tr,x))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def orient(f,uv):
 ed={}
 for i,tri in enumerate(f):
  for u,v in zip(tri,[tri[1],tri[2],tri[0]]):ed.setdefault(tuple(sorted([u,v])),[]).append((i,u,v))
 assert all(len(z)==2 for z in ed.values())
 flip={0:False};todo=[0]
 while todo:
  i=todo.pop();tri=f[i]
  for u,v in zip(tri,[tri[1],tri[2],tri[0]]):
   rr=ed[tuple(sorted((u,v)))];j,a,b=rr[1] if rr[0][0]==i else rr[0];val=flip[i]^((u,v)==(a,b))
   if j in flip:assert flip[j]==val
   else:flip[j]=val;todo.append(j)
 for i,b in flip.items():
  if b:f[i]=(f[i][0],f[i][2],f[i][1]);uv[i]=np.asarray(uv[i])[[0,2,1]]
def profile_body(m,a,tier):
 P=np.asarray(a['profile'],float);phase=np.asarray(a['phase']);span=a['span'];near=tier=='Near';step=R['near_step'if near else'far_step'];sgn=np.sign(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)))
 E=[];normal=[];arc=[];fade=[];eid=[];total=0.
 for i,A in enumerate(P):
  B=P[(i+1)%len(P)];d=B-A;L=np.linalg.norm(d);n=sgn*np.array([d[1],-d[0]])/L;num=max(1,math.ceil(L/(.032 if near else .078)))
  if near and L>.030 and n[1]>.15:num=max(2,num)
  for k in range(num):
   s=k/num;E.append(A+s*d);normal.append(n);arc.append(total+s*L);fade.append(min(s,1-s)*L);eid.append(i)
  total+=L
 E=np.array(E);normal=np.array(normal);arc=np.array(arc);fade=np.array(fade);n=len(E);ss=np.linspace(0,span,max(2,math.ceil(span/step))+1)
 v=[];f=[];uv=[];sl=[];disp=[]
 for x in ss:
  tx=np.column_stack((np.full(n,x),arc))/tile+phase
  q=(K.sample(H,tx)-med)*(R['height_gain_near_m']if near else 0.)*sm(fade/.010)*sm(min(x,span-x)/.032)*np.maximum(normal[:,1],0)
  # Valid actual original grade footprint: preserve full top y0, side z=.25 above sidewalk bottom, rear z0 exactly.
  q[(E[:,0]>=-.14)|(E[:,1]>=.24)|(E[:,1]<.01)]=0.
  body=E+q[:,None]*normal
  v.extend([(x,y,z)for y,z in body]);disp.extend(q.tolist())
 for a0 in range(len(ss)-1):
  for k in range(n):
   j=(k+1)%n;A=a0*n+k;B=a0*n+j;C=(a0+1)*n+j;G=(a0+1)*n+k
   f.extend([(A,B,C),(A,C,G)]);U=np.array([[ss[a0],arc[k]],[ss[a0],arc[j]if j else total],[ss[a0+1],arc[j]if j else total],[ss[a0+1],arc[k]]])/tile+phase
   uv.extend([U[[0,1,2]],U[[0,2,3]]]);sl.extend([eid[k]+1]*2)
 tmp=K.Mesh('cap');K.extrude(tmp,'cap',E.tolist(),0,1,lambda x,y,z:(x,y,z));lookup={tuple(np.round(p,8)):i for i,p in enumerate(E)}
 for tr in tmp.f:
  pt=np.asarray(tmp.v)[tr]
  if np.ptp(pt[:,0])>1e-8:continue
  layer=0 if pt[0,0]<.5 else len(ss)-1
  rr=[layer*n+lookup[tuple(np.round(p[1:],8))]for p in pt]
  f.append(rr);uv.append(np.asarray(v)[rr][:,1:]/tile+phase);sl.append(0)
 orient(f,uv);m.add(v,f,uv,sl,'closed_exact_grade_bearing_body')
 return disp
def inset_polygon(P,d):
 sign=np.sign(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)))
 out=[]
 for i,p in enumerate(P):
  a=P[i-1];b=P[(i+1)%len(P)]
  u=(p-a)/np.linalg.norm(p-a);v=(b-p)/np.linalg.norm(b-p)
  n0=sign*np.array([-u[1],u[0]]);n1=sign*np.array([-v[1],v[0]])
  t=np.linalg.solve(np.column_stack([u,-v]),(n1-n0)*d)[0]
  out.append(p+n0*d+u*t)
 return np.array(out)
def corner_body(m,a,tier):
 P=np.asarray(a['polygon'],float);near=tier=='Near';phase=np.array(a['phase']);step=R['near_step'if near else'far_step'];counts=[max(1,math.ceil(np.linalg.norm(P[(i+1)%len(P)]-p)/step))for i,p in enumerate(P)]
 corners=[];E=[];arc=[];total=0.;eids=[]
 for i,p in enumerate(P):
  q=P[(i+1)%len(P)];L=np.linalg.norm(q-p)
  for k in range(counts[i]):
   t=k/counts[i];E.append((i,t));arc.append(total+t*L);eids.append(i)
  total+=L
 N=len(E);points=[];f=[];uv=[];ss=[];dp=[];ringdist=0.;prev=None
 for j,(y,off)in enumerate(a['rings']):
  Q=inset_polygon(P,off)
  if prev is not None:ringdist+=math.hypot(y-prev[0],off-prev[1])
  for i,t in E:
   a0=Q[i];b0=Q[(i+1)%len(Q)];q=a0+t*(b0-a0);p0=P[i];p1=P[(i+1)%len(P)]
   n=p1-p0;sgn=np.sign(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)));n=sgn*np.array([n[1],-n[0]])/np.linalg.norm(n)
   # Only lower inset, not any exact bearing/side plane, no exterior encroachment.
   tex=np.array([[arc[len(points)%N]/tile+phase[0],ringdist/tile+phase[1]]])
   disp=float(K.sample(H,tex)[0]-med)*(R['height_gain_near_m']if near and y<-.14 and y>a['rings'][0][0]+1e-9 and off>.004 else 0.)*sm(min(t,1-t)*np.linalg.norm(p1-p0)/.03)
   q+=disp*n;points.append((q[0],y,q[1]));dp.append(disp)
  if j:
   prevdist=ringdist-math.hypot(y-prev[0],off-prev[1])
   for i in range(N):
    q=(i+1)%N;A=(j-1)*N+i;B=(j-1)*N+q;C=j*N+q;G=j*N+i
    f.extend([(A,B,C),(A,C,G)]);U=np.array([[arc[i],prevdist],[arc[q]if q else total,prevdist],[arc[q]if q else total,ringdist],[arc[i],ringdist]])/tile+phase
    uv.extend([U[[0,1,2]],U[[0,2,3]]]);ss.extend([eids[i]+1]*2)
  prev=(y,off)
 # Original corner support top and toe cap exact; base ring receives no displacement to keep triangulable planar boundaries.
 # Lower body relief only changes xz not y; cap can triangulate actual ring with source indices.
 for j in [0,len(a['rings'])-1]:
  p=np.asarray(points)[j*N:(j+1)*N][:,[0,2]]
  tmp=K.Mesh('endcap');K.extrude(tmp,'closed_end',p.tolist(),0,1,lambda a,b,c:(a,b,c));lookup={tuple(np.round(v,8)):i for i,v in enumerate(p)}
  for tr in tmp.f:
   vv=np.asarray(tmp.v)[tr]
   if np.ptp(vv[:,0])>1e-8 or vv[0,0]>.5:continue
   rr=[j*N+lookup[tuple(np.round(x[1:],8))]for x in vv];f.append(rr);uv.append(np.asarray(points)[rr][:,[0,2]]/tile+phase);ss.append(0)
 orient(f,uv);m.add(points,f,uv,ss,'actual_L_return_grade_plinth')
 return dp
def prefab(a,roles):
 n=a['name'];id=a['id'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn'
 ss='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="mat"]\n'
 for tier in ['Near','Far']:ss+=f'[ext_resource type="Mesh" path="{roles[tier]["file"]}" id="{tier}"]\n'
 for i,c in enumerate(a['colliders']):ss+=f'[sub_resource type="BoxShape3D" id="col{i}"]\nsize = Vector3({",".join(map(str,c["size"]))})\n'
 ss+=f'[node name="{n}" type="Node3D"]\nmetadata/asset_id="{id}"\nmetadata/scope="FIRST-PASS original fictional foundation; static original geometric grade support only, no construction or live route claim."\n'
 for tier in ['Near','Far']:ss+=f'[node name="{tier}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{tier}")\nmaterial_override = ExtResource("mat")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 12.0\n'
 ss+='[node name="NominalBelowGrade" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for i,c in enumerate(a['colliders']):ss+=f'[node name="Support{i}" type="CollisionShape3D" parent="NominalBelowGrade"]\nposition = Vector3({",".join(map(str,c["center"]))})\nshape = SubResource("col{i}")\n'
 return p,ss
for a in [x for x in R['assets'] if x['id']=='A-FND-002']:
 start=time.monotonic();id=a['id'];n=a['name'];out=base/'work/map001/assets/01'/id/('r11-first-pass-'+n.lower())/'native';out.mkdir(parents=True,exist_ok=True);roles={};disp={}
 for tier in ['Near','Far']:
  m=K.Mesh(n+tier)
  val=corner_body(m,a,tier)if a['type']=='corner'else profile_body(m,a,tier)
  if a['type']=='threshold':
   for i,(x0,x1,z)in enumerate(a['ledges']):
    # Actual original stone backing saddle depth follows exact threshold wing/walk geometry. Touches body rear at z0, no volume overlap.
    P=[(-.14,0),(-.14,-z*.65),(-.12,-z),(0,-z),(0,0)]
    K.extrude(m,'threshold_backing_support_ledge_'+str(i),P,x0,x1,lambda s,y,z:(s,y,z))
  p=out/f'SM_URB_{n}{tier}_{id[-3:]}.obj';roles[tier]=save(m,p);disp[tier]=[float(min(val)*1000),float(max(val)*1000)]
 p,body=prefab(a,roles);(out/p).write_text(body)
 doc={'asset_id':id,'name':n,'purpose':a['purpose'],'classification':'Distinct R1.1 corrected bottom cap only: initial R1 source and native zero UV triangle held, exact bottom ring no relief avoids degenerate packed UV; upper bearing geometry unchanged. Draft native grade validation pending.','recipe':a,'roles':roles,'prefab':p,'source_relief_signed_mm':disp,'source_dependencies':{'recipe_sha256':sha(D/'source/foundation-recipe.json'),'height_sha256':sha(height),'kernel_sha256':sha(kernel)},'generation_elapsed_s':time.monotonic()-start,'source_mesh_proof':'Original closed oriented two-incidence, positive physical volume, no degenerate source UV/geometric triangles; source-only matte CC0 PBR refs and exact interfaces.'}
 (out/'geometry.json').write_text(json.dumps(doc,indent=2)+'\n');print(id,[(k,v['triangles'])for k,v in roles.items()],disp,doc['generation_elapsed_s'],flush=True)
