"""True R3/R4 OBJ face coordinates + serialized UV checks at the one terminal photographed paper rag."""
from pathlib import Path
import numpy as np,json,sys,hashlib
P=Path(__file__).resolve().parents[1];old=Path(sys.argv[1]).resolve();sys.path.insert(0,str(P/'author'));from form import pos,nor,thick,seam_tear,tip,CUTU,CUTD
H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
def read(p):
 v=[];uv=[];fs=[];us=[];names=[];n=''
 for ln in p.read_text().splitlines():
  if ln.startswith('v '):v.append(list(map(float,ln.split()[1:])))
  if ln.startswith('vt '):uv.append(list(map(float,ln.split()[1:])))
  if ln.startswith('g '):n=ln[2:]
  if ln.startswith('f '):
   data=[tuple(map(int,q.split('/'))) for q in ln.split()[1:]];fs.append([r[0]-1 for r in data]);us.append([r[1]-1 for r in data]);names.append(n)
 v=np.array(v);uv=np.array(uv);fs=np.array(fs);us=np.array(us);names=np.array(names);tx=uv[us];t=tx[:,1]-tx[:,0];b=tx[:,2]-tx[:,0];area=abs(t[:,0]*b[:,1]-t[:,1]*b[:,0]);return v,fs,names,area
G={};rows={}
for host,base in [('R3',old),('R4',P)]:
 G[host]={};rows[host]={}
 for q in sorted((base/'production/meshes').glob('*.obj')):
  v,t,n,a=read(q);rows[host][q.name]={'src_sha256':H(q),'zero_area_uv_faces':int((a<1e-13).sum()),'triangles':len(t)};f=v[t];G[host][q.name]={g:hashlib.sha256(np.ascontiguousarray(f[n==g]).tobytes()).hexdigest() for g in sorted(set(n))}
 if host=='R4':assert not any(z['zero_area_uv_faces'] for z in rows[host].values()),rows
q='Near_Inner.obj';d={}
for host,base in [('R3',old),('R4',P)]:
 v,t,n,_=read(base/'production/meshes'/q);t=v[t[n=='Inner_blank_0']];d[host]=t[(t[:,:,0].max(1)>.043)&(t[:,:,0].min(1)<.14)]
def ray(ts,a,b):
 dv=b-a;e1=ts[:,1]-ts[:,0];e2=ts[:,2]-ts[:,0];p=np.cross(dv,e2);de=(e1*p).sum(1);sel=abs(de)>1e-17;e1=e1[sel];e2=e2[sel];de=de[sel];p=p[sel];tt=a-ts[sel,0];uu=(tt*p).sum(1)/de;q=np.cross(tt,e1);vv=(q*dv).sum(1)/de;lam=(q*e2).sum(1)/de;ok=(uu>=-1e-6)&(vv>=-1e-6)&(uu+vv<=1.000001)&(lam>0)&(lam<1);return int(ok.sum())
tests=[]
for i in range(2,len(CUTU)-2):
 # sample halfway BETWEEN original and measured photographed rim, at subpixel offsets to avoid coincident triangle vertices.
 u=(CUTU[i]*.56+CUTU[i+1]*.44);dd=float(np.interp(u,CUTU,CUTD))
 if abs(dd)<.00047:continue
 t=2-seam_tear(u)/tip(0,u)+.55*dd/tip(0,u);n=nor(0,u,t);p=pos(0,u,t)-n*thick(0,u,t)*.5
 a=p-n*.00090;b=p+n*.00060;hits=[ray(d[k],a,b) for k in ['R3','R4']];tests.append({'r3':hits[0],'r4':hits[1],'scan_deviation_mm':round(dd*1000,4),'pos':round(float(u),6),'direction_agrees':bool((not hits[0] and hits[1]) if dd>0 else (hits[0] and not hits[1]))})
changed={q:[p for p in g if g[p]!=G['R4'][q][p]] for q,g in G['R3'].items()};assert sum(map(len,changed.values()))==1 and changed['Near_Inner.obj']==['Inner_blank_0'],changed
agree=sum(r['direction_agrees'] for r in tests)
s={'scope':'Untextured original OBJ triangle path checks. Other R3 groups compared by actual per-face xyz arrays, not file identity. A small failure is not hidden; these are source rays not Godot pixels.','matched_independent_paper_rays':tests,'ray_count':len(tests),'direction_agreement':agree,'geometry_groups_changed':changed,'uv_metrics_and_mesh_pins':rows,'registered_scan_peak_to_peak_mm':[float(CUTD.min()*1000),float(CUTD.max()*1000)]};(P/'proof/actual-registered-rag-and-UV.json').write_text(json.dumps(s,indent=2)+'\n');print('zero UV R3/R4',*[sum(f['zero_area_uv_faces'] for f in v.values()) for v in rows.values()]);print('geometric signed pair',agree,len(tests),changed)
