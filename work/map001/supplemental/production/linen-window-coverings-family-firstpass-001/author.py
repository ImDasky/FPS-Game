"""Original passive window-covering family. Physical thick cloth pleats, separate
rounded rods, actual low-profile slats. Existing exact linen source role + original
Sella wooden joinery/fitting map; no donor downloads or operative mechanics."""
from pathlib import Path
import math,numpy as np,hashlib,json,time,os,importlib.util
from collections import defaultdict
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
# Existing original project-owned shared bevel/board construction helper. Only its
# pure make() geometry and source grain conventions are reused. No asset mesh copied.
helper=Path(os.environ.get('SELLA_STORAGE_SOURCE_HELPER',str(ROOT.parent/'sella-shelving-family-firstpass/author.py')))
if not helper.exists():helper=ROOT.parent/'sella-storage-furniture-family-firstpass-001/author.py'
if not helper.exists():helper=ROOT/'original-sella-helper.py'
HELPER_SHA=hashlib.sha256(helper.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('furniture_helper',helper);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
REPEAT=(.270708139,.271299988)
def rect(n,c,d,ax,grain,role='wood',r=.002,b=.0008,rot=0):
 q=old.rect(n,c,d,ax,grain,r,b,role);q['rot']=rot;return q
def tube(n,role,c,ax,rows,loop=False):
 return {'name':n,'kind':'tube','role':role,'center':c,'axis':ax,'profile':rows,'loop':loop,'grain':ax}
def curtain_x(u,v,side):
 outer=-.681-.025*(1-v);inner=-.365+.047*(1-v);x=outer+(inner-outer)*u
 return x if side<0 else -x
def curtain_xyz(u,v,side):
 x=curtain_x(u,v,side);y=.065+1.495*v
 amp=.012+.037*(1-v)**.75
 z=.101+amp*math.sin(2*math.pi*5*u+.37*(1-v)+.1*side)
 # Sewn hem is a real slight turn at the bottom rather than random noise.
 z+=.004*math.exp(-(v/.032)**2)
 return np.array([x,y,z])
def cloth(n,kind,**kw):return {'name':n,'kind':kind,'role':'linen','grain':1,**kw}
C=[];CJ=[]
# Hardware actual wall-local brackets (z=0 contact), original fitting atlas.
C.append(tube('MainCurtainRod','fitting',(0,1.62,.101),0,[(-.737,0),(-.737,.010),(-.735,.012),(.735,.012),(.737,.010),(.737,0)]))
for i,x in enumerate([-.637,.637]):
 C.extend([rect('RodWallPlate'+str(i),(x,1.62,.009),(.040,.048,.018),2,1,'fitting',.006,.001),
  rect('RodBracketStem'+str(i),(x,1.62,.056),(.016,.018,.096),2,2,'fitting',.004,.0009)])
 CJ.extend([('RodWallPlate'+str(i),'RodBracketStem'+str(i)),('RodBracketStem'+str(i),'MainCurtainRod')])
for side,tag in [(-1,'Left'),(1,'Right')]:
 C.append(cloth(tag+'PhysicallyPleatedCurtain','curtain',side=side))
 for i,u in enumerate([.125,.375,.625,.875]):
  point=curtain_xyz(u,1,side);x=point[0]
  sl=tag+'RodSleeve'+str(i);tb=tag+'SewnTab'+str(i)
  # Annular real closed thick ring, inner hole actually accommodates the inert rod.
  ring=[(-.015,.0112),(-.015,.0155),(-.012,.017),(.012,.017),(.015,.0155),(.015,.0112)]
  C.append(tube(sl,'linen',(x,1.62,.101),0,ring,True))
  C.append(cloth(tb,'tab',side=side,u=u,cx=x,z0=float(point[2])))
  CJ.extend([('MainCurtainRod',sl),(sl,tb),(tb,tag+'PhysicallyPleatedCurtain')])
R=[
 rect('RomanTopHousing',(0,1.574,.061),(1.212,.044,.066),1,0,'wood',.004,.0013),
 rect('RomanWeightedLowerReturn',(0,.785,.092),(1.180,.018,.022),1,0,'wood',.003,.0009),
 cloth('RomanContinuousFoldedLinen','roman')
]
RJ=[('RomanTopHousing','RomanContinuousFoldedLinen'),('RomanWeightedLowerReturn','RomanContinuousFoldedLinen')]
for i,x in enumerate([-.49,.49]):
 R.append(rect('RomanMountPad'+str(i),(x,1.574,.020),(.050,.038,.040),2,1,'fitting',.005,.001))
 RJ.append(('RomanMountPad'+str(i),'RomanTopHousing'))
V=[
 rect('VenetianHeadHousing',(0,1.587,.085),(1.184,.052,.090),1,0,'wood',.004,.0014),
 rect('VenetianBaseWeight',(0,.284,.10),(1.142,.027,.071),1,0,'wood',.004,.0012)
]
VJ=[]
for i,x in enumerate([-.499,.499]):
 V.append(rect('VenetianWallPad'+str(i),(x,1.587,.022),(.046,.048,.044),2,1,'fitting',.005,.001))
 VJ.append(('VenetianWallPad'+str(i),'VenetianHeadHousing'))
# Static slat tilt: not a functional rolling mechanism. Deliberately distinct open
# light gaps and real physical thickness/chamfer, preserve exact source grain along X.
levels=[.345+i*.066 for i in range(18)]
for i,y in enumerate(levels):
 n='IndependentTimberSlat%02d'%i
 V.append(rect(n,(0,y,.10),(1.120,.0048,.056),1,0,'wood',.0011,.00045,math.radians(24)))
 for side in range(2):
  for face in ['Back','Front']:VJ.append((n,'LadderRibbon'+str(side)+face))
for i,x in enumerate([-.410,.410]):
 for tag,z in [('Back',.0745),('Front',.1255)]:
  k='LadderRibbon'+str(i)+tag
  V.append(rect(k,(x,.937,z),(.010,1.306,.0035),2,1,'linen',.0012,.00045))
  VJ.extend([(k,'VenetianHeadHousing'),(k,'VenetianBaseWeight')])
PROPS={
 'C-CURTAIN_BLIND-001':{'name':'MarleighPairedPleatedLinenCurtains','purpose':'Pair of open heavy woven linen curtain leaves, measured physical fabric thickness with thickened lower/side hems; independent sewn tabs and actual annular rod sleeves; wall-mounted passive rod. No cloth simulation or operating curtain system.','components':C,'joins':CJ,'lod':6.5,'wall_seat':[[-.637,1.62],[.637,1.62]],'open_rays':[[0,.75],[0,1.25],[.10,.40]],'closed_rays':[[-.50,.80],[.50,.80],[-.52,.45],[.52,.45]],'slat_levels':[]},
 'C-CURTAIN_BLIND-002':{'name':'ElwickPartiallyRaisedRomanShade','purpose':'Partially raised single heavy opaque linen Roman shade with genuine continuous horizontal lower folds, weighted lower rail, and fixed timber housing. Not paired draped curtains or movable gameplay system.','components':R,'joins':RJ,'lod':6.0,'wall_seat':[[-.49,1.574],[.49,1.574]],'open_rays':[[0,.40],[.30,.60],[-.30,.55]],'closed_rays':[[0,.90],[.20,1.10],[-.25,1.37]],'slat_levels':[]},
 'C-CURTAIN_BLIND-003':{'name':'HollwickTimberVenetianBlind','purpose':'Fixed partly open original timber Venetian blind with eighteen separately modeled tilted beveled slats, four physical ladder ribbons, bottom weight and passive head housing. True open gaps; no functional winding or gameplay mechanism.','components':V,'joins':VJ,'lod':6.0,'wall_seat':[[-.499,1.587],[.499,1.587]],'open_rays':[[0,(a+b)/2] for a,b in zip(levels,levels[1:])],'closed_rays':[[0,y] for y in levels],'slat_levels':levels},
}
def cloth_xyz(c,u,v):
 k=c['kind']
 if k=='curtain':return curtain_xyz(u,v,c['side'])
 if k=='tab':
  x=c['cx']+(u-.5)*.026;y=1.549+v*.057;z=(1-v)*c['z0']+v*.101
  return np.array([x,y,z])
 # Horizontal curved folds concentrated in the raised lower portion. Straight
 # weighted lower edge; no invented repetitive high frequency fabric noise.
 x=(u-.5)*1.176;y=.781+v*.781
 taper=(1-math.exp(-(v/.070)**2))*math.exp(-(v/.43)**4)
 z=.092-.040*v+.033*taper*math.sin(2*math.pi*(v*6.8)+.20)
 return np.array([x,y,z])
def cloth_mesh(c,lod):
 kind=c['kind'];nx,ny=({'curtain':(52,30),'roman':(36,58),'tab':(5,5)}[kind] if lod=='Near' else {'curtain':(40,24),'roman':(18,29),'tab':(3,3)}[kind])
 a=np.empty((ny+1,nx+1,3))
 for j in range(ny+1):
  for i in range(nx+1):a[j,i]=cloth_xyz(c,i/nx,j/ny)
 # Physical two skins offset on a true normal field, thicker actual sewn edges.
 du=np.gradient(a,axis=1);dv=np.gradient(a,axis=0);n=np.cross(du,dv);n/=np.linalg.norm(n,axis=-1,keepdims=True)
 Y,X=np.mgrid[0:ny+1,0:nx+1];hem=np.maximum(np.exp(-(np.minimum(X,nx-X)/1.09)**2),np.exp(-(np.minimum(Y,ny-Y)/1.12)**2))
 thick=.0014+.0019*hem
 if kind=='tab':thick[:]=.0026
 front=a+n*thick[:,:,None]*.5;back=a-n*thick[:,:,None]*.5
 vertices=np.concatenate([front.reshape(-1,3),back.reshape(-1,3)])
 Q=(nx+1)*(ny+1);f=[];uv=[];l0=np.zeros((ny+1,nx+1));l1=l0.copy()
 l0[:,1:]=np.cumsum(np.linalg.norm(a[:,1:]-a[:,:-1],axis=2),axis=1)/REPEAT[0]
 l1[1:,:]=np.cumsum(np.linalg.norm(a[1:,:]-a[:-1,:],axis=2),axis=0)/REPEAT[1]
 coords=np.stack([l0,l1],axis=-1).reshape(-1,2)
 def tri(q,uu):f.append(q);uv.append(uu)
 def quad(q,uu):
  tri(q[:3],uu[:3]);tri([q[0],q[2],q[3]],[uu[0],uu[2],uu[3]])
 for j in range(ny):
  for i in range(nx):
   p=j*(nx+1)+i;fr=[p,p+1,p+nx+2,p+nx+1]
   quad(fr,[coords[k] for k in fr]);br=[k+Q for k in fr[::-1]];quad(br,[coords[k-Q] for k in br])
 boundary=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,ny+1)]+[ny*(nx+1)+i for i in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(ny-1,0,-1)]
 arc=0.
 for i,b in enumerate(boundary):
  e=boundary[(i+1)%len(boundary)];nxt=arc+np.linalg.norm(vertices[e]-vertices[b])/REPEAT[0]
  face=[b,e,e+Q,b+Q]
  u=[(arc,0),(nxt,0),(nxt,float(np.linalg.norm(vertices[e+Q]-vertices[e])/REPEAT[1])),(arc,float(np.linalg.norm(vertices[b+Q]-vertices[b])/REPEAT[1]))]
  quad(face,u);arc=nxt
 # Ensure one globally oriented shell from the actual boundary traversal. Reorient
 # consistently using adjacency parity (cloth front/side possible orientation sign).
 edges=defaultdict(list)
 for i,row in enumerate(f):
  for x,y in zip(row,np.roll(row,-1)):edges[tuple(sorted((x,y)))].append((i,x<y))
 assert all(len(q)==2 for q in edges.values()),c['name']
 parity={0:False};stack=[0]
 while stack:
  i=stack.pop()
  for x,y in zip(f[i],np.roll(f[i],-1)):
   q=edges[tuple(sorted((x,y)))];j,b=q[0] if q[0][0]!=i else q[1];v=parity[i]^((x<y)==b)
   if j in parity:assert parity[j]==v
   else:parity[j]=v;stack.append(j)
 assert len(parity)==len(f)
 for i,flip in parity.items():
  if flip:f[i]=f[i][::-1];uv[i]=uv[i][::-1]
 return vertices,np.asarray(f),uv
def tube_mesh(c,lod):
 n=(36 if lod=='Near' else 18);P=c['profile'];ax=c['axis'];ort=[i for i in range(3) if i!=ax];center=np.asarray(c['center']);v=[];rr=[]
 for o,r in P:
  a=[]
  for k in range(n if r>0 else 1):
   t=2*math.pi*k/n;pt=center.copy();pt[ax]+=o;pt[ort[0]]+=r*math.cos(t);pt[ort[1]]+=r*math.sin(t);a.append(len(v));v.append(pt)
  rr.append(a)
 f=[]
 for a,b in list(zip(rr,rr[1:]))+([(rr[-1],rr[0])] if c['loop'] else []):
  if len(a)==1:
   for i in range(n):f.append([a[0],b[(i+1)%n],b[i]])
  elif len(b)==1:
   for i in range(n):f.append([a[i],a[(i+1)%n],b[0]])
  else:
   for i in range(n):j=(i+1)%n;f.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
 return np.asarray(v),np.asarray(f),None
def geom(c,lod):
 if c['kind'] in ['curtain','roman','tab']:v,f,custom=cloth_mesh(c,lod)
 elif c['kind']=='tube':v,f,custom=tube_mesh(c,lod)
 else:
  v,f,n,adj,rec=old.make(c,lod);custom=None
 # Correct closed winding and retain local coordinates for physical source grain UV.
 vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:
  f=f[:,::-1];vol=-vol
  if custom is not None:custom=[q[::-1] for q in custom]
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(n,axis=1);assert ar.min()>1e-12,(c['name'],ar.min())
 n/=ar[:,None];adj=defaultdict(list);edges=defaultdict(list)
 for i,row in enumerate(f):
  for x in row:adj[x].append(i)
  for x,y in zip(row,np.roll(row,-1)):edges[tuple(sorted((x,y)))].append(x<y)
 e=len(v)-len(edges)+len(f);assert vol>1e-12 and all(len(x)==2 and x[0]!=x[1] for x in edges.values()) and e==(0 if c.get('loop') else 2),(c['name'],e)
 R=np.eye(3);pos=v.copy()
 if c.get('rot'):
  t=c['rot'];R=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])
  z=np.array(c['center']);pos=(v-z)@R.T+z
 rec={'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(v),'Euler':e,'closed_edges':len(edges),'volume_m3':float(vol),'bounds':[pos.min(0).tolist(),pos.max(0).tolist()]}
 return pos,v,f,n,adj,R,custom,rec
def write(key,p,lod,role):
 cs=[c for c in p['components'] if c['role']==role];path=HOST/'Map001/Props'/key/'meshes'/f'SM_{p["name"]}_{role}_{lod}.obj';path.parent.mkdir(parents=True,exist_ok=True)
 V=[];UV=[];Ns=[];Faces=[];rec=[]
 for seed,c in enumerate(cs,1):
  pos,v,f,n,adj,R,custom,q=geom(c,lod);off=len(V);V.extend(pos);st=len(Faces);endct=0;mina=1.
  for j,row in enumerate(f):
   dominant=int(np.argmax(abs(n[j])));g=c['grain'];uu=[];corn=[]
   for k,i in enumerate(row):
    a=v[i];ss=n[adj[i]];sm=ss[(ss@n[j])>.75].sum(0);sm/=np.linalg.norm(sm);sm=R@sm
    if custom is not None:u,w=custom[j][k]
    elif role=='wood':
     if dominant!=g:cross=3-dominant-g;u=.097*seed+a[cross]/.8;w=.143*seed+a[g]/.8
     else:
      rem=[h for h in range(3) if h!=g];u=64+(a[rem[0]]-v[:,rem[0]].min())/.095+(seed%5)*.22;w=100+(a[rem[1]]-v[:,rem[1]].min())/.095;endct+=1
    elif role=='linen':
     rem=[h for h in range(3)if h!=dominant];u=a[rem[0]]/REPEAT[0];w=a[rem[1]]/REPEAT[1]
    else:
     rem=[h for h in range(3)if h!=dominant];dt=(a-v.min(0))/np.maximum(v.max(0)-v.min(0),1e-9);u=.04+.92*dt[rem[0]];w=(1+.04+.92*dt[rem[1]])/3
    uu.append((u,w));UV.append((round(float(u),8),round(float(w),8)));Ns.append(tuple(round(float(x),7)for x in sm));corn.append((off+int(i)+1,len(UV)-1,len(Ns)-1))
   ua=abs(np.cross(np.asarray(uu[1])-uu[0],np.asarray(uu[2])-uu[0]));assert ua>1e-14,(c['name'],j,ua);mina=min(mina,ua);Faces.append(corn)
  q.update({'source_cut_end_triangles':endct//3,'min_uv_area2':float(mina),'face_start':st,'face_end':len(Faces)});rec.append(q)
 uvmap={x:i+1 for i,x in enumerate(dict.fromkeys(UV))};nmap={x:i+1 for i,x in enumerate(dict.fromkeys(Ns))}
 fmt=lambda x:' '.join(f'{i:.8f}'.rstrip('0').rstrip('.') if i else '0' for i in x)
 with path.open('w') as o:
  o.write(f'# Original passive window-covering solid cloth and physical structure {role}. Metric.\no {p["name"]}_{role}_{lod}\n')
  for x in V:o.write('v '+fmt(x)+'\n')
  for x in uvmap:o.write('vt '+fmt(x)+'\n')
  for x in nmap:o.write('vn '+fmt(x)+'\n')
  for q in rec:
   o.write('# component: '+q['component']+'\n')
   for row in Faces[q['face_start']:q['face_end']]:o.write('f '+' '.join(f'{i}/{uvmap[UV[k]]}/{nmap[Ns[j]]}'for i,k,j in row)+'\n')
 return {'asset_id':key,'lod':lod,'role':role,'file':str(path.relative_to(HOST)),'triangles':len(Faces),'components':rec,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
def scene(key,p,roles):
 path=HOST/'Map001/Props'/key/f'{key}.tscn';out=[f'[gd_scene load_steps={1+len(roles)*3} format=3]']
 mats={'wood':'../C-TABLE-003/MAT_SellaWood.tres','fitting':'../C-TABLE-003/MAT_SellaFittings.tres','linen':'../../Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres'}
 for role in roles:
  out.append(f'[ext_resource type="Material" path="{mats[role]}" id="m_{role}"]')
  for lod in ('Near','Far'):out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 out +=[f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{key}"','metadata/placement = "Passive decorative wall window dressing, back wall seat Z0, +Z front. No character blocking, animate/open mechanism or real operating design."','metadata/approval = "First-pass held; optical, actual wall receiver, GPU and whole acceptance not verified."']
 for lod in ('Near','Far'):
  for role in roles:
   out +=[f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"] if lod=="Near" else 38.0}']
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for key,p in PROPS.items():
  roles=sorted(set(c['role'] for c in p['components']))
  for lod in ['Near','Far']:
   for role in roles:rows.append(write(key,p,lod,role))
  scene(key,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'existing_source_helper_sha256':HELPER_SHA,'physical_linen_repeat_m':REPEAT,'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{key:{**{a:p[a] for a in ['name','lod','wall_seat','open_rays','closed_rays','slat_levels']},'roles':sorted(set(c['role'] for c in p['components'])),'mesh_results':[{k:r[k] for k in ['lod','role','triangles','components']} for r in rows if r['asset_id']==key]} for key,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['role'],r['triangles'],len(r['components'])) for r in rows])
