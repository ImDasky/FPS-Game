"""Read Godot's actual imported vertex/index buffers, directly evaluate 3480 photo-station intersections, and compare equally sampled real PlaneMesh flat negative. No physics cook, no source OBJ approximation, no GUI/renderer claim. Native temporary physics-collider test remains separate, failed, and preserved."""
from pathlib import Path
import tempfile,subprocess,os,json,shutil,numpy as np
from scipy.spatial import cKDTree
r=Path(__file__).resolve().parents[1];e=r/'evidence';mesh={}
raw=json.loads((e/'actual-registered-native-grout-probes.json').read_text())
with tempfile.TemporaryDirectory(prefix='bramridge-true-draw-readback-')as td:
 t=Path(td);folder='actual/engine/drawbramridge';shutil.copytree(r/'production',t/folder);shutil.copyfile(r/'source/extract_native_draw_arrays.gd',t/'dump.gd');(t/'project.godot').write_text('[application]\nconfig/name="Bramridge native mesh arrays"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(t/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def go(a):
  p=subprocess.run(['godot','--headless','--path',str(t),*a],capture_output=True,text=True,timeout=120,env=env);assert p.returncode==0,(p.stdout+p.stderr)[-2000:];return(p.stdout+p.stderr)
 go(['--editor','--import','--quit']); output=go(['-s','res://dump.gd','--','res://'+folder]); print(output[-350:],flush=True)
 for f in sorted((t/'draw').glob('*.vertices')):
  v=np.fromfile(f,dtype='<f4').astype(float).reshape(-1,3);I=np.fromfile(f.with_suffix('.indices'),dtype='<i4').reshape(-1,3);faces=v[I] if len(I)else v.reshape(-1,3,3)
  if f.stem=='NativeFlat':faces+=np.array([1.13,0,1.13])
  faces*=1000.;q=faces[...,::2];A=q[:,0]-q[:,2];B=q[:,1]-q[:,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];assert np.all(abs(det)>1e-8);mesh[f.stem]=[faces,q,A,B,det,cKDTree(q.mean(1)),q.min(1),q.max(1)]
def ray(name,pt):
 f,q,A,B,det,tree,mn,mx=mesh[name];inds=np.atleast_1d(tree.query(pt,k=min(42,len(f)))[1])
 for step in [0,1]:
  delta=pt-q[inds,2];u=(delta[:,0]*B[inds,1]-delta[:,1]*B[inds,0])/det[inds];v=(A[inds,0]*delta[:,1]-A[inds,1]*delta[:,0])/det[inds];w=1-u-v;keep=np.flatnonzero((u>=-2e-6)&(v>=-2e-6)&(w>=-2e-6))
  if len(keep):
   h=keep[0];j=inds[h];return float(u[h]*f[j,0,1]+v[h]*f[j,1,1]+w[h]*f[j,2,1])
  inds=np.flatnonzero(np.all(mn<=pt+.0005,axis=1)&np.all(mx>=pt-.0005,axis=1))
 raise ValueError((name,pt.tolist()))
out={'method':'Godot Mesh.surface_get_arrays actual imported float32 positions and int32 indices read back in a disposable independently located Godot 4.8 project. Direct barycentric intersection and actual native PlaneMesh control. Diagnostic physics-engine cooked concave mesh failure retained separately. The product does not install these meshes as gameplay colliders.','native_engine_log':output.strip(),'readback_mesh_count':len(mesh),'rows':[],'results':{}}
for group in ['rows','rejected_actual_source']:
 rows=raw[group];s={}
 for k,p in enumerate(rows):
  q=np.array(p['coordinates_mm']);rec={'source_group':group,'index':k,'axis':p['axis'],'joint':p['joint_index'],'along_mm':p['actual_along_mm'],'target_mm':p['actual_source_true_grout_recess_mm']}
  for tier in ['Near','Far','NativeFlat']:
   z=[]
   for pt in q:
    ix,iz=np.minimum(np.floor(pt/565).astype(int),3);name=tier if tier=='NativeFlat'else f'Tile{ix}{iz}{tier}';z.append(ray(name,pt))
   rec[tier]=[float(np.mean(z[1:])-z[0]),float(min(z[1:])-z[0])]
  out['rows'].append(rec)
 for tier in ['Near','Far','NativeFlat']:
  records=[a for a in out['rows']if a['source_group']==group]; measured=np.array([a[tier][0]for a in records]);both=np.array([a[tier][1]for a in records]);target=np.array([a['target_mm']for a in records]);s[tier]={'stations':len(measured),'points':3*len(measured),'positive_count':int((measured>0).sum()),'significant_both_source_threshold_count':int(((measured>.3)&(both>.1)).sum()),'p05_p50_p95_measured_recess_mm':np.percentile(measured,[5,50,95]).tolist(),'p95_absolute_source_error_mm':float(np.percentile(abs(measured-target),95))}
  if group=='rows'and tier in ['Near','Far']:
   src=np.array([p['actual_emitted_native_recess_mm'][tier]for p in rows]);s[tier]['largest_difference_from_independent_source_OBJ_recess_mm']=float(max(abs(measured-src)));assert max(abs(measured-src))<.001
 assert s['NativeFlat']['positive_count']==0;out['results'][group]=s
assert out['readback_mesh_count']==33 and len(out['rows'])==580 and out['results']['rows']['Near']['positive_count']==537
(e/'actual-godot-render-input-relief-probes.json').write_text(json.dumps(out,separators=(',',':'))+'\n');print(json.dumps(out['results']),flush=True)
