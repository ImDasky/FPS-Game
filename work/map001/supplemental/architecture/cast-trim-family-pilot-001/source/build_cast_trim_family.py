"""Actual deterministic editable profile geometry for three distinct first-pass exterior cast trim assets."""
import sys,json,hashlib,math,importlib.util,time
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1]
height,kernel,out=map(Path,sys.argv[1:4]);out=out.resolve()
R=json.loads((D/'source/family-recipe.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(height)==R['source_height_sha256'] and sha(kernel)==R['kernel_sha256']
S=importlib.util.spec_from_file_location('ProfileKernel',kernel);K=importlib.util.module_from_spec(S);S.loader.exec_module(K)
H=np.asarray(Image.open(height),np.float64)/65535.;med=float(np.median(H));tile=R['source_tile_m']
def smooth(e):e=np.clip(e,0,1);return e*e*(3-2*e)
def save(m,p):
 uv,idx=np.unique(np.round(np.array(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 assert not p.exists(),p
 with p.open('w')as f:
  f.write('# Original first-pass cast trim, metre-local true physical profile, exact shared licensed source.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for u in uv:f.write('vt %.8f %.8f\n'%tuple(u))
  last=None
  for t,u,s in zip(m.f,idx.reshape(-1,3),m.sm):
   if last!=s:f.write('s '+(str(s)if s else 'off')+'\n');last=s
   f.write('f '+' '.join(f'{a+1}/{b+1}'for a,b in zip(t,u))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c}
def linear(a,tier):
 p=np.asarray(a['profile'],float);phase=np.array(a['phase']);span=a['span'];nr=R['near_profile_step_m'if tier=='Near'else'far_profile_step_m'];ns=R['near_longitudinal_step_m'if tier=='Near'else'far_longitudinal_step_m']
 exp=[];norm=[];arc=[];edge=[];ids=[];L=0.
 sign=np.sign(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))
 for i,A in enumerate(p):
  B=p[(i+1)%len(p)];d=B-A;w=np.linalg.norm(d);n=np.array([d[1],-d[0]])/w*sign
  count=max(1,math.ceil(w/nr))
  # At least one interior point on true broad forward faces for sampled relief, never on tiny undercut.
  if w>=.035 and n[1]>.1 and tier=='Near':count=max(count,2)
  for k in range(count):
   t=k/count;exp.append(A+t*d);norm.append(n);arc.append(L+t*w);edge.append(min(t,1-t)*w);ids.append(i)
  L+=w
 ex=np.array(exp);norm=np.array(norm);arc=np.array(arc);ee=np.array(edge);n=len(ex);ts=np.linspace(0,span,max(2,math.ceil(span/ns)+1));v=[];f=[];uv=[];sm=[];disp=[]
 for t in ts:
  tex=np.column_stack([np.full(n,t),arc])/tile+phase
  q=(K.sample(H,tex)-med)*R['height_gain_m'][tier]*smooth(ee/.009)*smooth(min(t,span-t)/.025)*np.maximum(norm[:,1],0)
  q[ex[:,1]<.008]=0
  pp=ex+q[:,None]*norm
  v.extend([(t,b,z)if a['type']=='linear_x'else(b,t,z)for b,z in pp]);disp.extend(q.tolist())
 for i in range(len(ts)-1):
  for k in range(n):
   q=(k+1)%n;A=i*n+k;B=i*n+q;C=(i+1)*n+q;E=(i+1)*n+k
   f.extend([(A,B,C),(A,C,E)])
   U=np.array([[ts[i],arc[k]],[ts[i],arc[q]if q else L],[ts[i+1],arc[q]if q else L],[ts[i+1],arc[k]]])/tile+phase
   uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([ids[k]+1]*2)
 # Existing exact shared cap triangulation from physically expanded poly.
 tmp=K.Mesh('cap');K.extrude(tmp,'cap',ex.tolist(),0,1,lambda x,y,z:(x,y,z))
 lookup={tuple(np.round(x,8)):i for i,x in enumerate(ex)}
 for tr in tmp.f:
  pt=np.asarray(tmp.v)[tr]
  if np.ptp(pt[:,0])>1e-8:continue
  side=0 if pt[0,0]<.5 else len(ts)-1
  ff=[side*n+lookup[tuple(np.round(q[1:],8))]for q in pt]
  # Cap winding must oppose the existing side strip boundary; orientation correction below global by K.Mesh.
  pp=np.asarray(v)[ff];axis=0 if a['type']=='linear_x'else 1;di=np.cross(pp[1]-pp[0],pp[2]-pp[0])[axis]
  target=(-1 if side==0 else 1)*sign*(1 if a['type']=='linear_x' else -1)
  if di*target<0:ff.reverse()
  f.append(ff);uv.append(np.asarray(v)[ff][:,[1,2] if axis==0 else [0,2]]/tile+phase);sm.append(0)
 m=K.Mesh(a['name']+tier)
 # Orient side/cap consistently by explicit traversal; correct local winding rather than dropping bad topology.
 edge_map={}
 for i,tri in enumerate(f):
  for x,y in zip(tri,[tri[1],tri[2],tri[0]]):edge_map.setdefault(tuple(sorted((x,y))),[]).append((i,x,y))
 assert all(len(v)==2 for v in edge_map.values())
 flip={0:False};todo=[0]
 while todo:
  i=todo.pop();tri=f[i]
  for x,y in zip(tri,[tri[1],tri[2],tri[0]]):
   pair=edge_map[tuple(sorted((x,y)))];j,u0,v0=pair[1]if pair[0][0]==i else pair[0]
   val=flip[i]^((x,y)==(u0,v0))
   if j in flip:assert flip[j]==val
   else:flip[j]=val;todo.append(j)
 for i,flag in flip.items():
  if flag:f[i]=(f[i][0],f[i][2],f[i][1]);uv[i]=np.array(uv[i])[[0,2,1]]
 m.add(v,f,uv,sm,'closed_continuous_molded_'+a['type'])
 return m,[float(min(disp)*1000),float(max(disp)*1000)]
def panel(a,tier):
 w,h=a['size'];phase=np.array(a['phase']);step=R['near_longitudinal_step_m'if tier=='Near'else'far_longitudinal_step_m'];nx=max(3,math.ceil(w/step));ny=max(3,math.ceil(h/step))
 stations=[(i/nx,0)for i in range(nx)]+[(1,i/ny)for i in range(ny)]+[(1-i/nx,1)for i in range(nx)]+[(0,1-i/ny)for i in range(ny)]
 N=len(stations);v=[];f=[];uv=[];sm=[];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([np.array(stations)*[w,h],np.array(stations[0])*[w,h]]),axis=0),axis=1))];dist=0
 last=None
 for i,(inset,z)in enumerate(a['rings']):
  if last is not None:dist+=np.linalg.norm(np.array([inset,z])-last)
  pts=[(inset+s*(w-2*inset),inset+t*(h-2*inset),z)for s,t in stations];v.extend(pts)
  if i:
   da=dist-np.linalg.norm(np.array([inset,z])-last)
   for j in range(N):
    q=(j+1)%N;f.extend([((i-1)*N+j,(i-1)*N+q,i*N+q),((i-1)*N+j,i*N+q,i*N+j)])
    tex=np.array([[arc[j],da],[arc[j+1],da],[arc[j+1],dist],[arc[j],dist]])/tile+phase;uv.extend([tex[[0,1,2]],tex[[0,2,3]]]);sm.extend([0,0])
  last=np.array([inset,z])
 # Exact original closed rear face; front recessed center true displaced grid shares same ring boundary.
 rear=len(v);v.append((w/2,h/2,0.))
 for j in range(N):
  q=(j+1)%N;f.append((q,j,rear));uv.append(np.asarray([v[q],v[j],v[rear]])[:,:2]/tile+phase);sm.append(0)
 inset,z=a['rings'][-1];edge_lookup={tuple(np.round(q,8)):i+(len(a['rings'])-1)*N for i,q in enumerate(stations)}
 ix={};disp=[]
 for b in range(ny+1):
  for c in range(nx+1):
   k=c/nx;l=b/ny;x=inset+k*(w-2*inset);y=inset+l*(h-2*inset)
   if (c in (0,nx)or b in(0,ny)):ix[b,c]=edge_lookup[tuple(np.round((k,l),8))];continue
   val=float(K.sample(H,np.array([[x/tile+phase[0],y/tile+phase[1]]]))[0]-med)*R['height_gain_m'][tier]*smooth(min(k,1-k,l,1-l)/.12)
   ix[b,c]=len(v);v.append((x,y,z+val));disp.append(val)
 for b in range(ny):
  for c in range(nx):
   A=ix[b,c];B=ix[b,c+1];C=ix[b+1,c+1];E=ix[b+1,c];f.extend([(A,B,C),(A,C,E)])
   uv.extend([np.asarray([v[A],v[B],v[C]])[:,:2]/tile+phase,np.asarray([v[A],v[C],v[E]])[:,:2]/tile+phase]);sm.extend([1,1])
 m=K.Mesh(a['name']+tier);m.add(v,f,uv,sm,'closed_miter_ring_recessed_field')
 return m,[float(min(disp+[0])*1000),float(max(disp+[0])*1000)]
def native_prefab(a,roles):
 id=a['id'];n=a['name'];x,y,z=a['collider'];p='PF_URB_'+n+'_'+id[-3:]+'.tscn'
 s='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="mat"]\n'
 for tier in ['Near','Far']:s+=f'[ext_resource type="Mesh" path="{roles[tier]["file"]}" id="{tier}"]\n'
 s+=f'[sub_resource type="BoxShape3D" id="Nominal"]\nsize = Vector3({x},{y},{z})\n[node name="{n}" type="Node3D"]\nmetadata/asset_id = "{id}"\nmetadata/usage = "FIRST-PASS DRAFT ONLY; static decorative nominal body. No live route or real construction claim."\n'
 for tier in ['Near','Far']:
  s+=f'[node name="{tier}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{tier}")\nmaterial_override = ExtResource("mat")\nvisibility_range_{"end" if tier=="Near"else"begin"} = 12.0\n'
 s+=f'[node name="NominalStatic" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="Body" type="CollisionShape3D" parent="NominalStatic"]\nposition = Vector3({x/2},{y/2},{z/2})\nshape = SubResource("Nominal")\n'
 return p,s
result={}
for a in R['assets']:
 start=time.monotonic();id=a['id'];slug=a['name'];dest=out/'work/map001/assets/01'/id/('r1-first-pass-'+slug.lower())/'native';dest.mkdir(parents=True,exist_ok=True);roles={};dis={}
 for tier in ['Near','Far']:
  m,q=panel(a,tier)if a['type']=='panel'else linear(a,tier)
  p=dest/f'SM_URB_{slug}{tier}_{id[-3:]}.obj';roles[tier]=save(m,p);dis[tier]=q
 name,ss=native_prefab(a,roles);p=dest/name;assert not p.exists();p.write_text(ss)
 doc={'asset_id':id,'name':slug,'purpose':a['purpose'],'classification':'Editable distinct draft geometry, native import/actual socket validation pending. No art/AAA approval','recipe':a,'placement_seat_z':R['seat_z_m'],'reusable_material_source':'Exact existing MAT_URB_Concrete_Cast_001 CC0 stock source at native project path','source_dependency_sha256':{'height':sha(height),'kernel':sha(kernel),'recipe':sha(D/'source/family-recipe.json')},'roles':roles,'prefab':name,'actual_source_relief_signed_mm':dis,'actual_generation_elapsed_s':time.monotonic()-start,'source_closed_volume_edges_UV':'K.Mesh actual source positive volume, directed closed 2-incidence edges, nondegenerate geometry/UV'}
 (dest/'geometry.json').write_text(json.dumps(doc,indent=2)+'\n');result[id]={'candidate':str(dest.relative_to(out)),'roles':roles,'generation_elapsed_s':doc['actual_generation_elapsed_s']}
 print(id,[(t,roles[t]['triangles'])for t in roles],dis,flush=True)
print('FAMILY',json.dumps(result))
