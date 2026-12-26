"""Validate exact per-corner *face* normal transfer against actual Godot and actual Blender importer."""
from pathlib import Path
import numpy as np,os,subprocess,tempfile,shutil,json,hashlib
P=Path(__file__).resolve().parents[1]
def obj(path):
 v=[];n=[];f=[]
 for row in path.read_text().splitlines():
  if row.startswith('v '):v.append(list(map(float,row.split()[1:])))
  if row.startswith('vn '):n.append(list(map(float,row.split()[1:])))
  if row.startswith('f '):f.append([[int(z)-1 for z in x.split('/')] for x in row.split()[1:]])
 f=np.asarray(f);return np.concatenate((np.asarray(v)[f[:,:,0]],np.asarray(n)[f[:,:,2]]),axis=-1)
def keyed(x):return tuple(tuple(v) for v in sorted(x.tolist()))
def audit(src,act):
 from scipy.spatial import cKDTree
 # Human-readable OBJ decimals sometimes lie exactly on a 1-micrometre round boundary.
 # Match the actual metric positions to exact original vertices first, then match unordered indexed triangles.
 pv,rev=np.unique(src[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
 K=rev.reshape(-1,3);av=act[:,:,:3].reshape(-1,3);d,ix=cKDTree(pv).query(av,k=1)
 ka=ix.reshape(-1,3);mp={tuple(sorted(t.tolist())):i for i,t in enumerate(K)}
 if len(mp)!=len(K):raise ValueError('duplicate face registry')
 dots=[];bad=0;neg=[]
 for tri,t in enumerate(ka):
  orig=mp.get(tuple(sorted(t.tolist())))
  if orig is None:bad+=1;continue
  match={int(pos):i for i,pos in enumerate(K[orig])}
  n=src[orig,[match[int(p)] for p in t],3:];a=act[tri,:,3:]
  n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);a=a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12)
  dots.extend((a*n).sum(axis=1));neg.extend((a*np.roll(n,1,axis=0)).sum(axis=1))
 deg=np.rad2deg(np.arccos(np.clip(dots,-1,1)));wrong=np.rad2deg(np.arccos(np.clip(neg,-1,1)))
 return {'maximum_vertex_spatial_pairing_distance_mm':float(d.max()*1000),'p95_vertex_spatial_pairing_distance_mm':float(np.percentile(d,95)*1000),'corners':len(dots),'unmatched_faces':bad,'max_degrees':round(float(deg.max()),6),'p95_degrees':round(float(np.percentile(deg,95)),6),'over_0p15_degrees':int((deg>.15).sum()),'deliberate_rotated_corner_order_over_2_degrees':int((wrong>2).sum())}
with tempfile.TemporaryDirectory(prefix='map001_corner_04_') as td:
 home=Path(td)/'home'; [q.mkdir(parents=True,exist_ok=True) for q in (home/'data',home/'cache',home/'config')];t=Path(td)
 env=dict(os.environ,HOME=str(home),XDG_CACHE_HOME=str(home/'cache'),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'))
 (t/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Harrow corner data"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 shutil.copytree(P/'production',t/'work/map001/assets/04/F-DAMAGED_CARDBOARD-002/r4/production');shutil.copy(P/'proof/normal_transfer.gd',t)
 for arg in [['--editor','--import','--quit'],['--script','res://normal_transfer.gd']]:
  r=subprocess.run(['godot','--headless','--path',str(t)]+arg,env=env,text=True,capture_output=True,timeout=100)
  if r.returncode or 'ERROR:' in r.stderr:print(r.stderr[-1700:]);raise SystemExit(2)
 native=Path(next(s.split(' ',1)[1] for s in r.stdout.splitlines() if s.startswith('CORNER_WITNESS ')))
 blender=t/'blender';r=subprocess.run(['blender','-b','-t','1','-noaudio','-P',str(P/'proof/blender_corner.py'),'--',str(P/'production'),str(blender)],env=env,capture_output=True,text=True,timeout=100)
 if r.returncode or 'Traceback' in r.stderr+r.stdout:print((r.stderr+r.stdout)[-1500:]);raise SystemExit(3)
 rec={}
 for k,root in [('Godot_4_8',native),('Blender_4_3_2',blender)]:
  rec[k]={}
  for f in sorted(root.glob('*.validation')):
   src=obj(P/'production'/'meshes'/f.name.replace('.validation','.obj'))
   act=np.fromfile(f,dtype='<f4').reshape(-1,3,6).astype(np.float64);rec[k][f.stem]=audit(src,act)
 print({k:[sum(row['corners'] for row in a.values()),sum(row['unmatched_faces'] for row in a.values()),max(row['max_degrees'] for row in a.values()),sum(row['deliberate_rotated_corner_order_over_2_degrees'] for row in a.values())] for k,a in rec.items()})
 (P/'proof'/'actual-face-corner-transfer.json').write_text(json.dumps({'basis':'Face matched by three original vertex identities, Euclidean nearest match with actual metric residual reported. Compare corner normals at the same original OBJ vertex/face for every actual imported triangle, incl cut seams. 3-way cyclic corner order used as wrong control.','results':rec},indent=2)+'\n')
