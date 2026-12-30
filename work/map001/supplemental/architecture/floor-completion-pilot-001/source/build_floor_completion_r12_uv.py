from pathlib import Path
import hashlib,json,sys,time,math,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,ep,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/floor-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K)
e=json.loads(ep.read_text());assert e['native']['Near']['actual_native_triangles']==30940 and e['native']['Far']['actual_native_triangles']==6156
S=1.695;off=.1525;edges={}
for axis,cnt in R['edge_counts'].items():
 a=np.unique(np.round(np.asarray(e['native']['Near']['edges'][axis]),8),axis=0);b=np.unique(np.round(np.asarray(e['native']['Far']['edges'][axis]),8),axis=0);assert len(a)==cnt and np.array_equal(a,b)
 a[0,0]=0.;a[-1,0]=S;assert np.all(np.diff(a[:,0])>0);edges[axis]=a
# Exact source-matched ordered perimeter, each corner represented once.
def boundary(distant=False):
 vals=[]
 for side in ['back','right','front','left']:
  a=edges[side];a=a[[0,-1]]if distant else a
  if side in ['front','left']:a=a[::-1]
  if side=='back':v=[(off+u,float(y),off)for u,y in a]
  elif side=='right':v=[(off+S,float(y),off+u)for u,y in a]
  elif side=='front':v=[(off+u,float(y),off+S)for u,y in a]
  else:v=[(off,float(y),off+u)for u,y in a]
  vals.extend(v[:-1])
 return np.asarray(vals,float)
def orient(m,v,f,uv,sm,name):
 ed={}
 for i,t in enumerate(f):
  for a,b in zip(t,[t[1],t[2],t[0]]):ed.setdefault(tuple(sorted((a,b))),[]).append((i,a,b))
 assert all(len(q)==2 for q in ed.values());flip={0:False};todo=[0]
 while todo:
  i=todo.pop();t=f[i]
  for a,b in zip(t,[t[1],t[2],t[0]]):
   qq=ed[tuple(sorted((a,b)))];j,u,w=qq[1]if qq[0][0]==i else qq[0];v0=flip[i]^((u,w)==(a,b))
   if j in flip:assert flip[j]==v0
   else:flip[j]=v0;todo.append(j)
 assert len(flip)==len(f)
 for i,b in flip.items():
  if b:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=np.asarray(uv[i])[[0,2,1]]
 m.add(v,f,uv,sm,name)
def ring(m,distant):
 inner=boundary(distant);N=len(inner);v=[];f=[];uv=[];sm=[]
 def r(q,offset,y):
  a=q.copy();a[:,[0,2]]=offset+(a[:,[0,2]]-off)/S*(2-2*offset);a[:,1]=y;return a
 # The exact dense original inner edge + 8mm shoulder unchanged; all further planar rings are coarse four-corner topology.
 # Outer 2mm constant depressed rim exactly matches verified old physical floor edge, then 7mm ramp to top.
 corners=boundary(True);rows=[inner,r(inner,.1445,0.),r(corners,.009,0.),r(corners,.002,-.005),r(corners,0,-.005),r(corners,0,-.012),r(corners,off,-.012)];starts=np.cumsum([0]+[len(q)for q in rows[:-1]]).tolist()
 for row in rows:v.extend(row.tolist())
 counts=[1,1,1,1]if distant else [len(edges[k])-1 for k in ["back","right","front","left"]];side_starts=np.cumsum([0]+counts[:-1]).tolist()
 def tri(t,vertical=None):
  Q=np.asarray(v)[t];axes=[0,2]if vertical is None else([0,1]if vertical%2==0 else[2,1]);U=Q[:,axes]/2.0
  if vertical is not None:U[:,0]+=float(vertical+1)*2.0
  f.append(t);uv.append(U);sm.append(0)
 def quad(t,vertical=None):tri([t[0],t[1],t[2]],vertical);tri([t[0],t[2],t[3]],vertical)
 for i in range(N):
  j=(i+1)%N;quad([starts[0]+i,starts[0]+j,starts[1]+j,starts[1]+i])
 def bridge(dense,coarse,vertical=False):
  for side,st in enumerate(side_starts):
   n=counts[side];A=starts[coarse]+side;C=starts[coarse]+(side+1)%4
   for q in range(n):
    i=starts[dense]+(st+q)%N;j=starts[dense]+(st+q+1)%N;tri([A,i,j],side if vertical else None)
   last=starts[dense]+(st+n)%N;tri([A,last,C],side if vertical else None)
 bridge(1,2)
 for k in [2,3,4,5]:
  for i in range(4):
   j=(i+1)%4;quad([starts[k]+i,starts[k]+j,starts[k+1]+j,starts[k+1]+i],i if k==4 else None)
 bridge(0,6,True)
 orient(m,v,f,uv,sm,'closed_exact_source_matched_collar_dense_edge_optimized_planar_rings'if not distant else'closed_distant_macro_collar_exact_corner_phase')
def fallback(m):
 p=boundary(True);N=len(p);v=np.vstack([p,np.column_stack([p[:,0],np.full(N,-.012),p[:,2]]),[1.,0.,1.],[1.,-.012,1.]]);f=[];uv=[];sm=[]
 for i in range(N):
  j=(i+1)%N
  for tri in [[2*N,i,j],[2*N+1,N+j,N+i]]:
   f.append(tri);Q=v[tri];uv.append(np.column_stack(((Q[:,0]-off)/2.26,1-(Q[:,2]-off)/2.26)));sm.append(0)
  L=np.linalg.norm(v[i]-v[j]);U=np.array([[0,0],[L,0],[L,.012],[0,.012]])/2.26;f.extend([[i,N+i,N+j],[i,N+j,j]]);uv.extend([U[[0,3,2]],U[[0,2,1]]]);sm.extend([0,0])
 orient(m,v,f,uv,sm,'closed_distant_optical_tile_patch_actual_unchanged_source_UV_phase')
def add(m,n,p,lo,hi,xf,tile):
 t=K.Mesh(n);K.extrude(t,n,p,lo,hi,xf);m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,n)
def plate(m,x0,x1,z0,z1,n,ext_x0,ext_x1,ext_z0,ext_z1):
 P=np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]]);N=4;rows=[]
 def make(dx0,dx1,dz0,dz1,y):
  q=P.copy();q[[0,3],0]+=dx0;q[[1,2],0]-=dx1;q[[0,1],1]+=dz0;q[[2,3],1]-=dz1
  return np.column_stack((q[:,0],np.full(N,y),q[:,1]))
 rows=[make(0,0,0,0,-.012),make(0,0,0,0,-.005)]
 if any([ext_x0,ext_x1,ext_z0,ext_z1]):
  rows.append(make(.002 if ext_x0 else .0006,.002 if ext_x1 else .0006,.002 if ext_z0 else .0006,.002 if ext_z1 else .0006,-.005))
 rows.append(make(.009 if ext_x0 else .002,.009 if ext_x1 else .002,.009 if ext_z0 else .002,.009 if ext_z1 else .002,0.))
 v=np.vstack(rows);f=[];uv=[];sm=[]
 for j in range(len(rows)-1):
  for i in range(4):
   h=(i+1)%4;a=j*4+i;b=j*4+h;c=(j+1)*4+h;d=(j+1)*4+i;Q=v[[a,b,c,d]]
   if abs(Q[0,1]-Q[3,1])<1e-12:U=Q[:,[0,2]]/1.4
   else:
    L=np.linalg.norm(Q[1]-Q[0]);U=np.array([[0,0],[L,0],[L,np.linalg.norm(Q[2]-Q[1])],[0,np.linalg.norm(Q[3]-Q[0])]])/1.4
   f.extend([[a,b,c],[a,c,d]]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 for j,tri in [(0,[0,1,2]),(0,[0,2,3]),(len(rows)-1,[0,2,1]),(len(rows)-1,[0,3,2])]:
  t=[4*j+i for i in tri];f.append(t);uv.append(v[t][:,[0,2]]/1.4);sm.append(0)
 orient(m,v,f,uv,sm,n)
def tread(m,x,z,angle,n):
 # Manufactured lozenge emboss: actual low profile slope, not random texture noise. Exact metric XY/Z UVs; top physically 1.8mm high.
 shape=np.array([[-.018,0],[-.012,-.004],[.012,-.004],[.018,0],[.012,.004],[-.012,.004]]);c=math.cos(angle);s=math.sin(angle);rot=np.array([[c,-s],[s,c]]);q=shape@rot.T;N=6
 v=np.vstack([np.column_stack((q[:,0]+x,np.full(N,-.0002),q[:,1]+z)),np.column_stack((q[:,0]*.75+x,np.full(N,.0018),q[:,1]*.75+z))]);f=[];uv=[];sm=[]
 for i in range(N):
  j=(i+1)%N;A=v[[i,j,N+j,N+i]];L=np.linalg.norm(A[1]-A[0]);U=np.array([[0,0],[L,0],[L,np.linalg.norm(A[2]-A[1])],[0,np.linalg.norm(A[3]-A[0])]])/1.4;f.extend([[i,j,N+j],[i,N+j,N+i]]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 for j in range(1,N-1):
  for tri in [[0,j,j+1],[N,N+j+1,N+j]]:f.append(tri);uv.append(v[tri][:,[0,2]]/1.4);sm.append(0)
 orient(m,v,f,uv,sm,n)
def save(m,p,mat):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original static modular floor artwork, metre scale.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c,'material':mat}
for a in R['assets']:
 if a['kind']!='tile':continue
 t=time.monotonic();n=a['name'];id=a['id'];out=B/'work/map001/assets/01'/id/('r12-first-pass-'+n.lower())/'native';out.mkdir(parents=True);roles={}
 def role(k,m,mat):roles[k]=save(m,out/('SM_URB_'+n+k+'_'+id[-3:]+'.obj'),mat)
 if a['kind']=='tile':
  m=K.Mesh('Collar');ring(m,False);role('Collar',m,'stone')
  m=K.Mesh('DistantCollar');ring(m,True);role('DistantCollar',m,'stone')
  m=K.Mesh('DistantTile');fallback(m);role('DistantTile',m,'tile_far')
 else:
  m=K.Mesh('plates')
  for j in range(4):
   for i in range(4):
    x0=i*.5+(.0015 if i else 0);x1=(i+1)*.5-(.0015 if i<3 else 0);z0=j*.5+(.0015 if j else 0);z1=(j+1)*.5-(.0015 if j<3 else 0)
    plate(m,x0,x1,z0,z1,'physical_individually_closed_access_plate_'+str(i)+'_'+str(j),i==0,i==3,j==0,j==3)
  role('Plates',m,'metal')
  m=K.Mesh('treads')
  for j in range(4):
   for i in range(4):
    for v in range(4):
     for u in range(4):
      x=i*.5+.085+u*.11;z=j*.5+.085+v*.11;angle=math.pi/4*(1 if (u+v)%2==0 else -1)
      tread(m,x,z,angle,'manufactured_physical_lozenge_'+str(i)+'_'+str(j)+'_'+str(u)+'_'+str(v))
  role('Treads',m,'metal')
 fn='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n'
 for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["materials"][r["material"]]}" id="M{k}"]\n'
 s+=f'[ext_resource type="Material" path="res://{R["materials"]["cast"]}" id="Cast"]\n'
 reuse=[]
 if a['kind']=='tile':
  for t0,mat in [('Near','tile_near'),('Far','tile_far')]:
   s+=f'[ext_resource type="Material" path="res://{R["materials"][mat]}" id="Tile{t0}Mat"]\n'
   for j in range(3):
    for i in range(3):
     k=f'Tile{i}{j}{t0}';p=f'sourcekit/bramridge/SM_Bramridge_QuarryFloor_{i}_{j}_{t0}.obj';s+=f'[ext_resource type="Mesh" path="res://{p}" id="{k}"]\n';reuse.append({'node':k,'runtime_source':p,'actual_source_sha256':e['actual_source_hashes']['res://'+p],'tier':t0,'position':[off,0,off],'actual_repository_source':'work/map001/assets/03/K-CERAMIC_TILE-002/r1/production/'+Path(p).name})
 s+='[sub_resource type="BoxMesh" id="Backing"]\nsize = Vector3(2,0.138,2)\n[sub_resource type="BoxShape3D" id="Walk"]\nsize = Vector3(2,0.15,2)\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "{a["description"]}"\n[node name="ActualBacking" type="MeshInstance3D" parent="."]\nmesh = SubResource("Backing")\nposition = Vector3(1,-0.081,1)\nmaterial_override = ExtResource("Cast")\n[node name="FloorContact" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="NominalWalkingSurface" type="CollisionShape3D" parent="FloorContact"]\nposition = Vector3(1,-0.075,1)\nshape = SubResource("Walk")\n'
 for k,r in roles.items():
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
  if k=='Collar':s+='visibility_range_end = 26.0\n'
  if k.startswith('Distant'):s+='visibility_range_begin = 26.0\n'
  if k=='Treads':s+='visibility_range_end = 4.5\n'
 for r in reuse:
  k=r['node'];t0=r['tier'];s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nposition = Vector3({off},0,{off})\nmaterial_override = ExtResource("Tile{t0}Mat")\n'
  s+='visibility_range_end = 2.2\n' if t0=='Near'else 'visibility_range_begin = 2.2\nvisibility_range_end = 26.0\n'
 (out/fn).write_text(s);g={'recipe':a,'roles':roles,'reused_original_source':reuse,'prefab':fn,'prefab_sha256':sha(out/fn),'generation_seconds':time.monotonic()-t,'native_source_edge_counts':{k:len(v)for k,v in edges.items()}if a['kind']=='tile'else {}}
 (out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(id,g['generation_seconds'],[(k,r['triangles'])for k,r in roles.items()],len(reuse))
