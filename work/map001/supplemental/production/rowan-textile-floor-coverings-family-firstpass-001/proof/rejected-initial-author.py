"""Three original compact unsupported-mechanism-free textile floor coverings.
Metric closed thick geometry, physical hems/bundled fringe/bound cord and ribs.
Exact existing Poly Haven-backed opaque linen and original rubber-foot role."""
from pathlib import Path
import numpy as np,math,json,hashlib,time
from collections import defaultdict
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host';REPEAT=(.270708139,.271299988)
def textile(name,kind,role='linen',**x):return {'name':name,'kind':kind,'role':role,**x}
P1=[textile('ContinuousWovenRunner','runner')]
# Real individual bundle group tassels at both ends, not a texture alpha border.
for side in [-1,1]:
 for k in range(32):
  x=-.339+.678*k/31
  L=.030+.006*math.sin((k%5)*.92)+.0035*math.cos(k*.74+side)
  P1.append(textile(('Front' if side>0 else 'Rear')+'FringeBundle%02d'%k,'fringe',side=side,cx=x,L=L,k=k))
P2=[textile('ClosedCircularWovenCore','round'),textile('InnerPhysicalCordBinding','cord',radius=.765,y=.0082,tube=.0027),textile('OuterPhysicalCordBinding','cord',radius=.776,y=.0082,tube=.0031)]
P3=[textile('ContinuousRubberBacking','backing','rubber'),textile('ContinuousRibbedWovenFace','ribmat')]
# Deterministic receiver sample locations predeclared; exclude only outer raised
# trim/fringe, include original floor tile seam z=0 and all four sampled quadrants.
def rect_points(x,z,nx,ny):return [[float(a),float(b)] for a in np.linspace(-x,x,nx) for b in np.linspace(-z,z,ny)]
pts2=[[0.,0.]]+[[float(r*math.cos(t)),float(r*math.sin(t))]for r in [.12,.24,.36,.48,.60,.70] for t in np.linspace(0,2*math.pi,16,endpoint=False)]
PROPS={
'C-RUG_CARPET-001':{'name':'BrookhollowFlatwovenHallRunner','purpose':'Long narrow hallway flatwoven textile runner: physical thickened edge hem, softly lifted corner geometry and 64 individually modeled cloth fringe bundle groups at both short ends. No duplicate rectangular flat card or real slip-safety claims.','components':P1,'joins':[('ContinuousWovenRunner',c['name'])for c in P1[1:]],'lod':5.8,'receiver_samples':rect_points(.277,.93,11,17),'physical_detail':'flat runner enlarged hem + distinct protruding fringes','edge_test':[[-.339,1.087],[-.339,-1.087],[.339,1.087],[.339,-1.087]]},
'C-RUG_CARPET-002':{'name':'DenswickRoundBoundAreaRug','purpose':'Circular woven living/dining area textile rug with physically round cut silhouette, actual two independent continuous raised cord bindings seated into neighboring outer bands; no fictitious braid or copied rectangular runner.','components':P2,'joins':[('ClosedCircularWovenCore','InnerPhysicalCordBinding'),('ClosedCircularWovenCore','OuterPhysicalCordBinding')],'lod':6.0,'receiver_samples':pts2,'physical_detail':'raised two separate physical concentric cord bound edges','edge_test':[[.765,0],[-.765,0],[0,.776],[0,-.776]]},
'C-RUG_CARPET-003':{'name':'MerewickRibbedIndoorEntryMat','purpose':'Compact clipped-soft-corner indoor entry textile mat: actual shallow raised woven transverse ribs and grooves, true separate rubber-foot-role solid backing inset seam, physically modeled thickness. Distinct use/silhouette, no real slip-safety certification.','components':P3,'joins':[('ContinuousRubberBacking','ContinuousRibbedWovenFace')],'lod':5.0,'receiver_samples':rect_points(.292,.185,11,9),'physical_detail':'solid rubber backing and real 34mm-pitch raised transverse linen ribs','edge_test':[[0,0],[0,.017],[0,.034],[0,.051]]},
}
def smooth_samples(n):
 return sorted(set([float(x) for x in np.linspace(-1,1,n+1)]+[-.987,-.963,-.927,.927,.963,.987]))
def shell_grid(c,lod):
 k=c['kind'];near=lod=='Near'
 if k=='fringe':U=np.linspace(-1,1,5 if near else 3);W=np.linspace(0,1,7 if near else 4)
 elif k=='runner':U=smooth_samples(20 if near else 12);W=smooth_samples(58 if near else 32)
 elif k=='ribmat':U=smooth_samples(20 if near else 12);W=smooth_samples(86 if near else 54)
 else:U=smooth_samples(16 if near else 10);W=smooth_samples(20 if near else 12)
 ny,nx=len(W)-1,len(U)-1;a=[];b=[]
 for zt in W:
  for xt in U:
   if k=='runner':
    x=.36*xt;z=1.075*zt;curl=.004*(max(0,(abs(xt)-.79)/.21)**2)*(max(0,(abs(zt)-.90)/.10)**2)
    edge=max(math.exp(-((1-abs(xt))/.050)**2),math.exp(-((1-abs(zt))/.014)**2))
    bot=curl;top=bot+.0055+.0023*edge
   elif k=='fringe':
    taper=1-.26*zt;x=c['cx']+.0048*xt*taper+.0019*math.sin(zt*math.pi*.9+c['k']*.43)*zt
    z=c['side']*(1.069+c['L']*zt);bot=.001*math.sin(zt*math.pi*.5)**2;top=bot+.0017+.0006*math.sin(math.pi*zt)**2
   else:
    w,d=(.380,.245) if k=='backing' else (.376,.241)
    # Smooth clipped corners, injective plane mapping. True physical edge rather
    # than alpha clipping; separate seam reveals the existing dry backing.
    fx=max(0,(abs(xt)-.78)/.22);fz=max(0,(abs(zt)-.78)/.22)
    x=w*xt*(1-.075*fx**2*fz**2);z=d*zt*(1-.075*fx**2*fz**2)
    if k=='backing':bot=0.;top=.0028
    else:
     bot=.00255
     edge=max(math.exp(-((1-abs(xt))/.048)**2),math.exp(-((1-abs(zt))/.061)**2))
     envelope=max(0,min(1,(1-abs(zt))/.11))*max(0,min(1,(1-abs(xt))/.09))
     rib=max(0.,math.cos(2*math.pi*z/.034))**2
     top=.0062+.00365*rib*envelope+.0015*edge
   a.append((x,top,z));b.append((x,bot,z))
 V=np.array(a+b);Q=len(a);F=[];UV=[]
 minmax=(V.min(0),V.max(0));ext=np.maximum(minmax[1]-minmax[0],1e-9)
 def face_uv(i):
  x,y,z=V[i]
  if c['role']=='linen':return (x/REPEAT[0],z/REPEAT[1])
  # Exact existing original Sella fitting atlas third band, authored rubber foot role.
  aa=(V[i]-minmax[0])/ext;return (.04+.92*aa[0],(2+.04+.92*aa[2])/3)
 def tri(row,u):F.append(row);UV.append(u)
 def quad(q,u):
  tri(q[:3],u[:3]);tri([q[0],q[2],q[3]],[u[0],u[2],u[3]])
 for j in range(ny):
  for i in range(nx):
   q=j*(nx+1)+i;fr=[q,q+1,q+nx+2,q+nx+1]
   quad(fr,[face_uv(a)for a in fr]);br=[a+Q for a in fr[::-1]];quad(br,[face_uv(a)for a in br])
 boundary=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,ny+1)]+[ny*(nx+1)+i for i in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(ny-1,0,-1)]
 arc=0.;perim=sum(np.linalg.norm(V[e]-V[boundary[(i+1)%len(boundary)]])for i,e in enumerate(boundary))
 for i,x in enumerate(boundary):
  y=boundary[(i+1)%len(boundary)];l=np.linalg.norm(V[y]-V[x]);q=[x,y,y+Q,x+Q]
  tx=np.linalg.norm(V[x]-V[x+Q]);ty=np.linalg.norm(V[y]-V[y+Q])
  if c['role']=='linen':uv=[(arc/REPEAT[0],tx/REPEAT[1]),((arc+l)/REPEAT[0],ty/REPEAT[1]),((arc+l)/REPEAT[0],0),(arc/REPEAT[0],0)]
  else:
   u0=.04+.92*arc/perim;u1=.04+.92*(arc+l)/perim;uv=[(u0,.975),(u1,.975),(u1,.677),(u0,.677)]
  quad(q,uv);arc+=l
 return V,F,UV
def round_shell(c,lod):
 # Finite radial sections with true physical single closed textile thickness;
 # both circular poles physically modeled, no mirrored one-sided polygon.
 rr=[0,.075,.15,.23,.32,.41,.50,.58,.65,.705,.735,.750,.762,.772,.780]
 if lod=='Far':rr=[0,.15,.32,.50,.65,.735,.750,.772,.780]
 N=144 if lod=='Near' else 72;V=[];rings=[];F=[];UV=[];role='linen'
 for top in [True,False]:
  for r in rr:
   ids=[]
   for i in range(N if r else 1):
    t=i*2*math.pi/N;y=(.0067+.00165*math.exp(-((r-.770)/.014)**2)) if top else 0.
    ids.append(len(V));V.append((r*math.cos(t),y,r*math.sin(t)))
   rings.append(ids)
 V=np.asarray(V);count=len(rr)
 def uv(i):return (V[i,0]/REPEAT[0],V[i,2]/REPEAT[1])
 def face(q,u=None):F.append(q);UV.append(u if u is not None else [uv(i) for i in q])
 def band(a,b):
  if len(a)==1:
   for i in range(N):face([a[0],b[i],b[(i+1)%N]])
  else:
   for i in range(N):
    j=(i+1)%N;face([a[i],b[i],b[j]]);face([a[i],b[j],a[j]])
 for i in range(count-1):band(rings[i],rings[i+1]);band(rings[count+i],rings[count+i+1])
 a=rings[count-1];b=rings[-1];circ=2*math.pi*rr[-1];th=float(V[a[0],1])
 for i in range(N):
  j=(i+1)%N;uv0=i*circ/N/REPEAT[0];uv1=(i+1)*circ/N/REPEAT[0];ty=th/REPEAT[1]
  face([a[i],a[j],b[j]],[(uv0,ty),(uv1,ty),(uv1,0)]);face([a[i],b[j],b[i]],[(uv0,ty),(uv1,0),(uv0,0)])
 return V,F,UV
def cord_mesh(c,lod):
 N=180 if lod=='Near' else 96;M=12 if lod=='Near' else 8;r=c['radius'];tube=c['tube'];V=[];F=[];U=[]
 for i in range(N):
  t=2*math.pi*i/N
  for j in range(M):
   a=2*math.pi*j/M;rad=r+tube*math.cos(a);V.append((rad*math.cos(t),c['y']+tube*math.sin(a),rad*math.sin(t)))
 for i in range(N):
  for j in range(M):
   n=(i+1)%N;k=(j+1)%M;z=[i*M+j,n*M+j,n*M+k,i*M+k]
   def uv(a,b):return (a/N*r*2*math.pi/REPEAT[0],b/M*tube*2*math.pi/REPEAT[1])
   q=[uv(i,j),uv(i+1,j),uv(i+1,j+1),uv(i,j+1)]
   F.extend([z[:3],[z[0],z[2],z[3]]]);U.extend([q[:3],[q[0],q[2],q[3]]])
 return np.asarray(V),F,U
def geom(c,lod):
 if c['kind']=='round':v,F,U=round_shell(c,lod)
 elif c['kind']=='cord':v,F,U=cord_mesh(c,lod)
 else:v,F,U=shell_grid(c,lod)
 edges=defaultdict(list)
 for i,row in enumerate(F):
  for x,y in zip(row,np.roll(row,-1)):edges[tuple(sorted((x,y)))].append((i,x<y))
 assert all(len(z)==2 for z in edges.values()),c['name']
 parity={0:False};stack=[0]
 while stack:
  i=stack.pop()
  for x,y in zip(F[i],np.roll(F[i],-1)):
   q=edges[tuple(sorted((x,y)))];j,b=q[0]if q[0][0]!=i else q[1];t=parity[i]^((x<y)==b)
   if j in parity:assert parity[j]==t
   else:parity[j]=t;stack.append(j)
 assert len(parity)==len(F)
 for i,b in parity.items():
  if b:F[i]=F[i][::-1];U[i]=U[i][::-1]
 f=np.array(F);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];U=[q[::-1]for q in U];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(n,axis=1);assert ar.min()>1e-12,(c['name'],ar.min())
 uv=np.asarray(U);ua=np.abs(np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]));assert ua.min()>1e-14,(c['name'],ua.min())
 e=len(v)-len(edges)+len(f);assert e==(0 if c['kind']=='cord'else 2)and vol>1e-12,(c['name'],e,vol)
 n/=ar[:,None];adj=defaultdict(list)
 for j,q in enumerate(f):
  for i in q:adj[i].append(j)
 return v,f,n,adj,U,{'component':c['name'],'role':c['role'],'Euler':e,'closed_edges':len(edges),'triangles':len(f),'vertices':len(v),'bounds':[v.min(0).tolist(),v.max(0).tolist()],'actual_min_source_uv_area2':float(ua.min()),'volume_m3':float(vol)}
def write(key,p,lod,role):
 path=HOST/'Map001/Props'/key/'meshes'/f'SM_{p["name"]}_{role}_{lod}.obj';path.parent.mkdir(parents=True,exist_ok=True)
 V=[];U=[];N=[];F=[];rec=[]
 for c in [c for c in p['components']if c['role']==role]:
  v,f,n,adj,uv,q=geom(c,lod);off=len(V);V.extend(v);st=len(F)
  for j,row in enumerate(f):
   corner=[]
   for k,i in enumerate(row):
    nn=n[adj[i]];sm=nn[(nn@n[j])>.76].sum(0);sm/=np.linalg.norm(sm)
    U.append(tuple(round(float(a),8)for a in uv[j][k]));N.append(tuple(round(float(a),7)for a in sm));corner.append((off+int(i)+1,len(U)-1,len(N)-1))
   F.append(corner)
  q.update({'face_start':st,'face_end':len(F)});rec.append(q)
 um={a:i+1 for i,a in enumerate(dict.fromkeys(U))};nm={a:i+1 for i,a in enumerate(dict.fromkeys(N))}
 fmt=lambda a:' '.join(f'{x:.8f}'.rstrip('0').rstrip('.') if x else '0'for x in a)
 with path.open('w')as o:
  o.write(f'# Original metric physical textile floor covering {role} solid geometry.\no {p["name"]}_{role}_{lod}\n')
  for v in V:o.write('v '+fmt(v)+'\n')
  for u in um:o.write('vt '+fmt(u)+'\n')
  for n in nm:o.write('vn '+fmt(n)+'\n')
  for q in rec:
   o.write('# component: '+q['component']+'\n')
   for row in F[q['face_start']:q['face_end']]:o.write('f '+' '.join(f'{i}/{um[U[j]]}/{nm[N[k]]}'for i,j,k in row)+'\n')
 return {'asset_id':key,'lod':lod,'role':role,'file':str(path.relative_to(HOST)),'triangles':len(F),'components':rec,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
def scene(key,p,roles):
 path=HOST/'Map001/Props'/key/f'{key}.tscn';out=[f'[gd_scene load_steps={1+len(roles)*3} format=3]']
 mat={'linen':'../../Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres','rubber':'../C-TABLE-003/MAT_SellaFittings.tres'}
 for r in roles:
  out.append(f'[ext_resource type="Material" path="{mat[r]}" id="m_{r}"]')
  for l in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{r}_{l}.obj" id="{l}_{r}"]')
 out +=[f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{key}"','metadata/placement = "Decorative static nonblocking floor textile, local grade Y=0. Actual exact Rowan sourced near visual floor and original ground datum checked in detached receiver. No gameplay system."','metadata/approval = "Source-first held draft; not visual, actual map performance or AAA approval."']
 for l in ['Near','Far']:
  for r in roles:
   out +=[f'[node name="{l}_{r}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{l}_{r}")',f'material_override = ExtResource("m_{r}")',f'visibility_range_end = {p["lod"] if l=="Near" else 30.0}']
   if l=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for id,p in PROPS.items():
  roles=sorted(set(c['role']for c in p['components']))
  for l in ['Near','Far']:
   for r in roles:rows.append(write(id,p,l,r))
  scene(id,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'existing_linen_physical_repeat_m':REPEAT,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','lod','receiver_samples','physical_detail','edge_test']},'roles':sorted(set(c['role']for c in p['components'])),'mesh_results':[{k:r[k]for k in ['lod','role','triangles','components']}for r in rows if r['asset_id']==id]} for id,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['role'],r['triangles'],len(r['components']))for r in rows])
