from pathlib import Path
import json,hashlib,sys,shutil,importlib.util,re
import numpy as np
B,Kp=map(lambda p:Path(p).resolve(),sys.argv[1:]);H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/beam-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K)
a=R['assets'][2];id=a['id'];n=a['name'];runtime=n+'R11';old=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';src=old.parent.parent/('r11-first-pass-'+n.lower())/'native';src.mkdir(parents=True);dst=H/'assets/map001/architecture'/id/runtime;dst.mkdir(parents=True);g=json.loads((old/'geometry.json').read_text())
bot=.0001;top=.1828;q=[(-.150,bot),(.150,bot),(.150,.020),(.142,.026),(.035,.026),(.027,.030),(.024,.039),(.024,.145),(.027,.153),(.035,.157),(.142,.157),(.150,.163),(.150,top),(-.150,top),(-.150,.163),(-.142,.157),(-.035,.157),(-.027,.153),(-.024,.145),(-.024,.039),(-.027,.030),(-.035,.026),(-.142,.026),(-.150,.020)]
for k in ['Near','Far']:
 pp=q if k=='Near'else[q[i]for i in [0,1,2,3,4,6,7,9,10,11,12,13,14,15,16,18,19,21,22,23]]
 m=K.Mesh(k);t=K.Mesh('temp');K.extrude(t,'original_I_core_exact_new_interior_plate_seat',pp,.018,3.982,lambda z,x,y:(x,y,z));m.add(t.v,t.f,np.asarray(t.uv)*1.4/.064,t.sm,'true_I_profile_ends_mate_interior_18mm_plate_planes')
 oldrec=g['roles'][k];u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);p=src/oldrec['file']
 with p.open('w')as f:
  f.write('# Original I profile game art core physically terminates at exact interior end-plate planes; metre scale.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  prev=None
  for fa,fb,sm in zip(m.f,ix.reshape(-1,3),m.sm):
   if sm!=prev:f.write('s '+(str(sm)if sm else'off')+'\n');prev=sm
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(fa,fb))+'\n')
 oldrec.update({'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c});shutil.copy2(p,dst/p.name)
# Exact original end plate source body; no change.
pl=g['roles']['Plates'];shutil.copy2(old/pl['file'],src/pl['file']);shutil.copy2(old/pl['file'],dst/pl['file'])
fn=g['prefab'];shutil.copy2(old/fn,src/fn);shutil.copy2(old/fn,dst/fn);g['runtime_name']=runtime;g['scope']='Original I profile exact X/Y source sections. Near/Far actual core z0.018..3.982; separate unchanged physical plates z0..0.018 and3.982..4.0. Removes coplanar exterior end caps/overlapping 18mm core volumes. True metric UV extrusion retained. No runtime source alias.';(src/'geometry.json').write_text(json.dumps(g,indent=2)+'\n')
# Separate active combined fixture still preserves R1 and prior A005-only R1.1 scene.
f=(H/'PF_BeamFamilyActualDetachedReceiverR11.tscn').read_text();nf=f.replace('/'+id+'/'+n+'/', '/'+id+'/'+runtime+'/');assert nf!=f;p=H/'PF_BeamFamilyActualDetachedReceiverR11Both.tscn';p.write_text(nf);(D/'fixtures'/p.name).write_text(nf)
e=json.loads((H/'beam-family-expected-r11.json').read_text());e[id]=g;(H/'beam-family-expected-r11-both.json').write_text(json.dumps(e,indent=2)+'\n')
(D/'checks/active-source-revision-006.json').write_text(json.dumps({'scope':g['scope'],'old_core_near_sha':json.loads((old/'geometry.json').read_text())['roles']['Near']['sha256'],'new_core_near_sha':g['roles']['Near']['sha256'],'old_unchanged_plate_sha':pl['sha256']},indent=2)+'\n')
