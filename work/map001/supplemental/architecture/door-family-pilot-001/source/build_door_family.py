from pathlib import Path
import hashlib,importlib.util,json,math,sys,time
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/door-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Kp)==R['kernel_sha256'];S=importlib.util.spec_from_file_location('ProfileKernel',Kp);K=importlib.util.module_from_spec(S);S.loader.exec_module(K)
lo,hi=np.array(R['receiver']['body_box_m']);x0,y0,z0=lo;x1,y1,z1=hi
def obj(mesh,p):
 assert not p.exists();u,ix=np.unique(np.round(np.array(mesh.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w') as f:
  f.write('# Original authored static fictional environment artwork. Metre-local; no operating hardware.\n')
  for v in mesh.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  prev=None
  for a,b,s in zip(mesh.f,ix.reshape(-1,3),mesh.sm):
   if s!=prev:f.write('s '+(str(s)if s else'off')+'\n');prev=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(mesh.f),'vertices':len(mesh.v),'components':mesh.c}
def leaf(m,a,tier):
 # Shared welded closed body. Measured frame socket plane unchanged. Each cavity has physical molded return on both faces.
 near=tier=='Near';tile=R['materials'][a['material']]['metric_tile_m'];p=np.asarray(a['phase']);typ=a['type'];rects=a['recesses']
 bev=.0022
 profile=[(.0022,0.),(.0009,.00044),(0.,.0018)] if near else[(.0022,0.),(0.,.0018)]
 X=sorted(set([x0+bev,x1-bev]+[v for q in rects for v in(q[0],q[2])]))
 Y=sorted(set([y0+bev,y1-bev]+[v for q in rects for v in(q[1],q[3])]))
 v=[];f=[];uv=[];sm=[];lookup={}
 def vert(q):
  q=tuple(np.round(q,9));i=lookup.get(q)
  if i is None:i=len(v);v.append(q);lookup[q]=i
  return i
 def tri(q,grain='y',sg=0,phase=p):
  q=np.asarray(q,float);normal=np.cross(q[1]-q[0],q[2]-q[0]);ax=np.argmax(abs(normal));g=1 if grain=='y'else 0
  if ax==g:axes=[i for i in range(3)if i!=ax]
  else:axes=[next(i for i in range(3)if i not in (ax,g)),g]
  iz=[vert(j)for j in q];assert len(set(iz))==3
  f.append(iz);uv.append(q[:,axes]/tile+phase);sm.append(sg)
 def quad(q,grain='y',sg=0,phase=p):tri([q[i]for i in(0,1,2)],grain,sg,phase);tri([q[i]for i in(0,2,3)],grain,sg,phase)
 def xy_ring(left,bottom,right,top,z):
  return [(left,bottom,z),(right,bottom,z),(right,top,z),(left,top,z)]
 # Face grid is actual joinery field layout, not a texture pretending to be panel relief.
 for face,z,dir in [('rear',z0,1.),('front',z1,-1.)]:
  for xa,xb in zip(X,X[1:]):
   for ya,yb in zip(Y,Y[1:]):
    cx=(xa+xb)/2;cy=(ya+yb)/2
    if any(q[0]<cx<q[2]and q[1]<cy<q[3]for q in rects):continue
    grain='x' if typ=='panel'and .155<cx<1.093 else'y';quad(xy_ring(xa,ya,xb,yb,z),grain,0,p)
  for j,r in enumerate(rects):
   xa,ya,xb,yb=r
   # Station (inset amount, absolute face recess); preserve same rim and deepest field in both LODs.
   if typ=='panel':steps=[(0.,0.),(.005,.0015),(.010,.0065),(.017,.008),(.020,.0125),(.031,.014),(.045,.014)] if near else [(0.,0.),(.010,.0065),(.020,.0125),(.045,.014)]
   else:steps=[(0.,0.),(.004,.0007),(.012,.004),(.022,.009),(.034,.0115),(.044,.012)] if near else[(0.,0.),(.012,.004),(.034,.0115),(.044,.012)]
   prev=None
   for i,(w,depth) in enumerate(steps):
    ring=xy_ring(xa+w,ya+w,xb-w,yb-w,z+dir*depth)
    if prev is not None:
     for k in range(4):
      n=(k+1)%4;quad([prev[k],prev[n],ring[n],ring[k]],'x'if typ=='panel'and k%2==0 else'sy'.replace('s',''),(10+j*4+k)if near else 0,p)
    prev=ring
   quad(prev,'y',0,p+np.array([.167*(j+1),.093*(j+1)]))
 # perimeter face subdivisions track face noding so all ring edges stay genuinely welded.
 def perimeter(off,z):
  A=x0+off;B=x1-off;C=y0+off;E=y1-off
  xx=[A+(B-A)*(x-X[0])/(X[-1]-X[0])for x in X];yy=[C+(E-C)*(y-Y[0])/(Y[-1]-Y[0])for y in Y]
  return [(x,C,z)for x in xx[:-1]]+[(B,y,z)for y in yy[:-1]]+[(x,E,z)for x in xx[::-1][:-1]]+[(A,y,z)for y in yy[::-1][:-1]]
 rings=[perimeter(w,z0+d)for w,d in profile]+[perimeter(w,z1-d)for w,d in profile[::-1]]
 for a0,b0 in zip(rings,rings[1:]):
  for i in range(len(a0)):
   j=(i+1)%len(a0);grain='x'if abs(a0[i][0]-a0[j][0])>.0001 else'y';quad([a0[i],a0[j],b0[j],b0[i]],grain,2 if near else 0,p)
 # Orient each edge-sharing triangle then actual kernel enforces closure, signed volume, finite geometric/UV areas.
 edges={}
 for k,a0 in enumerate(f):
  for i,j in zip(a0,a0[1:]+a0[:1]):edges.setdefault(tuple(sorted((i,j))),[]).append((k,i,j))
 assert all(len(e)==2 for e in edges.values()),[(k,e)for k,e in edges.items()if len(e)!=2][:10]
 flips={0:False};todo=[0]
 while todo:
  k=todo.pop();a0=f[k]
  for i,j in zip(a0,a0[1:]+a0[:1]):
   e=edges[tuple(sorted((i,j)))];h,u,w=e[1]if e[0][0]==k else e[0];b=flips[k]^((i,j)==(u,w))
   if h in flips:assert flips[h]==b
   else:flips[h]=b;todo.append(h)
 assert len(flips)==len(f)
 for i,b in flips.items():
  if b:f[i]=[f[i][0],f[i][2],f[i][1]];uv[i]=uv[i][[0,2,1]]
 m.add(v,f,uv,sm,'closed_exact_leaf_with_distinct_physical_face_profile')
def pull(m,a,tier):
 # A static visible ornamental fixed pull pair, no hinge/latch or interactive system. True round cross section and stems.
 n=14 if tier=='Near'else 8;radius=.009;tile=1.4;x=a['pull_x'];y=a['pull_y'];height=.126 if a['type']=='press'else .104
 def cylinder(name,axis,lower,upper,c1,c2,r):
  pts=[(r*math.cos(t*2*math.pi/n),r*math.sin(t*2*math.pi/n))for t in range(n)]
  if axis=='z':xf=lambda z,u,v:(c1+u,c2+v,z)
  else:xf=lambda y,u,v:(c1+u,y,c2+v)
  K.extrude(m,name,pts,lower,upper,xf)
 # Pull fitted within clear original frame. Small rear and front pads use same static mate.
 for side,z,sgn in [('rear',z0,-1),('front',z1,1)]:
  for off in [-height/2,height/2]:
   a0=z-.0004*sgn;a1=z+.029*sgn
   cylinder(side+' closed mounting pedestal '+str(off),'z',min(a0,a1),max(a0,a1),x,y+off,.013)
  cylinder(side+' fixed rounded decorative grip','y',y-height/2-.007,y+height/2+.007,x,z+.029*sgn,radius)
def prefab(a,d):
 id=a['id'];name=a['name'];p='PF_URB_'+name+'_'+id[-3:]+'.tscn'
 s='[gd_scene format=3]\n'
 for role in ['Body','Pull']:s+=f'[ext_resource type="Material" path="res://{R["materials"][a["material"]if role=="Body"else"metal"]["path"]}" id="{role}mat"]\n'
 for tier in ['Near','Far']:
  for role in ['Body','Pull']:s+=f'[ext_resource type="Mesh" path="{d[tier][role]["file"]}" id="{tier}{role}"]\n'
 center=(hi+lo)/2;size=hi-lo
 s+='[sub_resource type="BoxShape3D" id="ClosedLeaf"]\nsize = Vector3('+','.join(map(str,size))+')\n'
 s+=f'[node name="{name}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Static closed decorative game asset. Exact A-DOOR_FRAME-002 receiver. No interaction or live map placement."\n'
 for tier in ['Near','Far']:
  s+=f'[node name="{tier}" type="Node3D" parent="."]\n'
  for role in ['Body','Pull']:
   s+=f'[node name="{role}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{tier}{role}")\nmaterial_override = ExtResource("{role}mat")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 9.0\n'
 s+='[node name="StaticClosedLeaf" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="ClosedLeaf" type="CollisionShape3D" parent="StaticClosedLeaf"]\nposition = Vector3('+','.join(map(str,center))+')\nshape = SubResource("ClosedLeaf")\n'
 return p,s
for a in R['assets']:
 start=time.monotonic();out=B/'work/map001/assets/01'/a['id']/('r1-first-pass-'+a['name'].lower())/'native';out.mkdir(parents=True,exist_ok=False);d={}
 for tier in ['Near','Far']:
  d[tier]={}
  for role,fn in [('Body',leaf),('Pull',pull)]:
   m=K.Mesh(role);fn(m,a,tier);file='SM_URB_'+a['name']+tier+role+'_'+a['id'][-3:]+'.obj';d[tier][role]=obj(m,out/file)
 pr,s=prefab(a,d);(out/pr).write_text(s);report={'recipe':a,'roles':d,'prefab':pr,'prefab_sha256':sha(out/pr),'generation_seconds':time.monotonic()-start};(out/'geometry.json').write_text(json.dumps(report,indent=2)+'\n');print(a['id'],a['name'],report['generation_seconds'],[(t,sum(x['triangles']for x in d[t].values()))for t in d],flush=True)
