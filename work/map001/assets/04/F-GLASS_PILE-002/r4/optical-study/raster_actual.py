"""CPU diagnostic, not Godot pixels. Rasterizes the exact original native OBJ positions/UVs/normals at a registered Blender source camera. Evaluates bounded one-sample screen displacement and authored tint on the real Blender Concrete040 backplate. Direct/environment lighting, baked AgX plate and normal filter are approximate; a target GPU is mandatory for appearance sign-off."""
from pathlib import Path
import json,math,sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
P=Path(__file__).resolve().parents[1];OUT=P/'optical-study';D=P/'production';NAMES={'AmberHeel':'Amber','SeafoamFinish':'Seafoam','OliveShoulder':'Olive','FlintPanel':'Flint','HoneyFoot':'Amber'}
spec={'Amber':(3.25,[43,170,430]),'Seafoam':(2.85,[162,32,79]),'Olive':(2.2,[124,65,265]),'Flint':(1.92,[24,8,16])}
srgb=lambda c:np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,0)**(1/2.4)-.055);lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
norm=lambda a:a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def geom(path):
 v=[];uv=[];ns=[];fs=[]
 for line in path.read_text().splitlines():
  if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
  elif line.startswith('vt '):uv.append(list(map(float,line.split()[1:])))
  elif line.startswith('vn '):ns.append(list(map(float,line.split()[1:])))
  elif line.startswith('f '):fs.append([[int(q)-1 for q in ss.split('/')]for ss in line.split()[1:]])
 return np.array(v),np.array(uv),np.array(ns),np.array(fs)
def godot(p):return np.array([p[0],p[2],-p[1]])
def run(label,loc,tar,lens):
 platepath=P/f'proof/visual/plate-{label}.png';plate_s=np.asarray(Image.open(platepath).convert('RGB'),dtype=np.float64)/255;plate=lin(plate_s);H,W=plate.shape[:2];eye=godot(loc);target=godot(tar);forward=norm(target-eye);right=norm(np.cross(forward,[0.,1.,0.]));up=norm(np.cross(right,forward))
 def project(P):
  V=P-eye;z=V@forward;xy=np.stack([W/2+W*(V@right)/z*lens/36,H/2-W*(V@up)/z*lens/36],axis=-1);return xy,z
 depth=np.full((H,W),np.inf);nn=np.zeros((H,W,3));uu=np.zeros((H,W,2));pos=np.zeros((H,W,3));obj=np.zeros((H,W),np.uint8)
 for ki,name in enumerate(NAMES,1):
  v,uv,ns,fs=geom(D/f'meshes/Near_{name}.obj');p,z=project(v);pv=v[fs[:,:,0]];f=np.cross(pv[:,1]-pv[:,0],pv[:,2]-pv[:,0]);good=np.einsum('ij,ij->i',f,eye-pv[:,0])>0
  for ids in fs[good]:
   vid=ids[:,0];sv=p[vid];zv=z[vid];x0,y0=np.maximum(0,np.floor(sv.min(axis=0)).astype(int));x1,y1=np.minimum([W,H],np.ceil(sv.max(axis=0)).astype(int)+1)
   if x1<=x0 or y1<=y0:continue
   e=sv[1]-sv[0];g=sv[2]-sv[0];det=e[0]*g[1]-e[1]*g[0]
   if abs(det)<1e-9:continue
   ys,xs=np.mgrid[y0:y1,x0:x1];dx=xs+.5-sv[0,0];dy=ys+.5-sv[0,1];b=(dx*g[1]-dy*g[0])/det;c=(e[0]*dy-e[1]*dx)/det;a=1-b-c;A=np.stack([a,b,c],axis=-1);good=(A.min(axis=-1)>=-.00001);invW=(A/zv).sum(axis=-1);zz=1/np.maximum(1e-12,invW);use=good&(zz<depth[y0:y1,x0:x1]);ii=ys[use];jj=xs[use];aw=A[use]/zv*zz[use,None];depth[ii,jj]=zz[use];nn[ii,jj]=aw@ns[ids[:,2]];uu[ii,jj]=aw@uv[ids[:,1]];pos[ii,jj]=aw@v[vid];obj[ii,jj]=ki
 mask=obj>0;y,x=np.where(mask);ns=norm(nn[mask]);vn=norm(eye-pos[mask]);nv=np.clip((ns*vn).sum(axis=1),0.,1.);fr=.042+.958*(1-nv)**5;masktex=np.array(Image.open(D/'maps/Comber_Control.png').convert('RGB'))/255;texpts=uu[mask];at=lambda image,xx,yy:np.stack([map_coordinates(image[:,:,i],[yy,xx],order=1,mode='nearest',prefilter=False)for i in range(3)],axis=-1)
 resp=at(masktex,texpts[:,0]*511,(1-texpts[:,1])*511);rough,rub,edge=resp.T
 th=np.zeros(len(x),dtype=float)
 for i,nm in enumerate(NAMES,1):
  ind=obj[mask]==i
  if not np.any(ind):continue
  cal=np.asarray(Image.open(D/f'maps/{nm}_WallCaliper.png').convert('L'),dtype=float)/255.
  th[ind]=map_coordinates(cal,[(1-texpts[ind,1])*191,texpts[ind,0]*191],order=1,mode='nearest',prefilter=False)*8.
 absorb=np.array([spec[NAMES[k]][1]for k in NAMES])[obj[mask]-1];eta=1/1.51;I=-vn;dot=np.einsum('ij,ij->i',I,ns);refr=eta*I-(eta*dot+np.sqrt(1-eta*eta*(1-dot*dot)))[:,None]*ns;trav=.001*th*(1+.76*edge)/np.maximum(.48,np.abs(np.sum(ns*refr,axis=1)));into=pos[mask]+refr*trav[:,None];fromXY,_=project(pos[mask]);intoxy,_=project(into);shift=np.clip(intoxy-fromXY,[-.012*W,-.012*H],[.012*W,.012*H])*(1-.54*rub[:,None]);bg=at(plate,x+shift[:,0],y+shift[:,1]);beers=np.exp(-absorb*trav[:,None]);T=beers*(1-fr[:,None]*.82)
 reflect=norm(I-2*np.sum(I*ns,axis=1)[:,None]*ns);env=np.tile([.12,.14,.168],(len(x),1))*(.38+.82*np.maximum(0.,reflect[:,1]))[:,None]
 for lp,watts,sizes,color in [((-.12,.15,.29),9.,(.30,.085),(.80,.88,1.)),((.21,-.12,.17),12.,(.16,.036),(1.,.87,.70)),((-.24,-.20,.20),3.8,(.29,.22),(.79,.88,1.))]:
  L=godot(lp)-pos[mask];dist=np.linalg.norm(L,axis=1);l=norm(L);t1=norm(np.cross(l,[0.,1.,0.]));t2=norm(np.cross(t1,l));cc=np.sum(reflect*l,axis=1);du=np.abs(np.sum(reflect*t1,axis=1))/np.maximum(.12,cc);dv=np.abs(np.sum(reflect*t2,axis=1))/np.maximum(.12,cc);aw=sizes[0]/(2*dist)+rough*.13;ah=sizes[1]/(2*dist)+rough*.12;response=np.exp(-np.minimum(30,((du/aw)**6+(dv/ah)**6)))*(cc>.5);env+=watts*response[:,None]*np.array(color)
 # Coverage optics uses no fabricated cast shadow and a controlled studio reflection estimate; plate itself is an actual color render.
 native_approx=bg*T+fr[:,None]*env+.010*rub[:,None];no_shift=plate[y,x]*T+fr[:,None]*env+.010*rub[:,None]
 def output(rgb,name):
  out=plate_s.copy();out[y,x]=np.clip(srgb(rgb),0,1);Image.fromarray(np.uint8(np.rint(out*255))).save(OUT/(name+'.png'),compress_level=6)
 output(native_approx,label+'-screen-diagnostic');output(no_shift,label+'-matched-zero-shift');steps=np.linalg.norm(shift,axis=1);per={}
 for ki,n in enumerate(NAMES,1):
  m=obj[mask]==ki
  if m.any():per[n]={'actual_covered_pixels':int(m.sum()),'screen_shift_P50_P95_px':list(map(float,np.quantile(steps[m],[.5,.95]))),'mean_RGB_transmission':beers[m].mean(0).tolist()}
 rec={'scope':'Software diagnostic of near optical equations on actual immutable native OBJ geometry and actual same-camera Blender background; studio lighting approximated; PNG backplate tone mapped. No native GPU screenshot or performance claim.','label':label,'covered_pixels':int(mask.sum()),'displacement_over_one_pixel':int((steps>1).sum()),'max_shift_px':float(steps.max()),'per_piece':per};(OUT/(label+'-screen-metrics.json')).write_text(json.dumps(rec,indent=2)+'\n');print(label,rec['covered_pixels'],rec['displacement_over_one_pixel'],rec['max_shift_px'],flush=True)
views={'hero':((.088,-.201,.169),(-.006,.01,.004),51),'alt':((-.139,.142,.116),(-.006,.01,.004),50),'lip':((.06,.10,.05),(.006,.047,.006),70)}
for k in sys.argv[1:] or views:run(k,*views[k])
