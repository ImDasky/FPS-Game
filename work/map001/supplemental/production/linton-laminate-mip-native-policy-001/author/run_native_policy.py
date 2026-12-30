"""Three independent cold native hosts: exact current canonical original baseline; three missing Linton sidecars candidate; roughness mip-disabled actual negative. Source bodies and current normal sidecar unchanged. No visual/GPU/performance claim."""
from pathlib import Path
import os,json,hashlib,subprocess,tempfile,time
P=Path(__file__).resolve().parents[1];pins=json.load(open(P/'author/exact-staging-pins.json'))['pins'];witness=json.load(open(P/'author/current-canonical-witness.json'));sha=lambda b:hashlib.sha256(b).hexdigest()
roots={k:Path(os.environ['LINTON_STOCK_'+k.upper()])for k in ['wood','table','worktop']}
role_map={'base':'Map001/Props/C-TABLE-006/textures/Linton_WarmIvory_RegisteredPressedLaminate_BaseColor.png','roughness':'Map001/Props/C-TABLE-006/textures/Linton_Laminate_ActualRegisteredRoughness.png','ao':'Map001/Props/C-TABLE-006/textures/Linton_Laminate_ActualRegisteredAO.png','normal':'Map001/Props/C-TABLE-005/textures/Elsen_PressedSheet_NormalGL.png'}
normal=witness['exact_current_normal_sidecar_body'].encode();assert hashlib.sha1(b'blob '+str(len(normal)).encode()+b'\0'+normal).hexdigest()==witness['sidecar_status'][3]['sha']
def stage(mode):
 host=Path(tempfile.mkdtemp(prefix='linton-mip-'+mode+'-'));home=host/'home';home.mkdir();res=host/'report';res.mkdir()
 (host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Linton and Ashwick actual native shared laminate policy test"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for row in pins:
  raw=(roots[row['role']]/row['runtime_path']).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];f=host/row['runtime_path'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
 for role in ['base','roughness','ao']:
  target=(host/role_map[role]).with_suffix('.png.import')
  assert not target.exists(),(mode,'source baseline explicitly canonical missing',target)
  if mode!='baseline':
   s=(P/'candidate_sidecars'/Path(str(role_map[role])+'.import').name).read_text()
   if mode=='roughness-negative' and role=='roughness':s=s.replace('mipmaps/generate=true','mipmaps/generate=false')
   target.write_text(s)
 normalpath=(host/role_map['normal']).with_suffix('.png.import');assert not normalpath.exists();normalpath.write_bytes(normal)
 (host/'probe.gd').write_bytes((P/'author/native_probe.gd').read_bytes())
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),MIP_REPORT_DIR=str(res),GODOT_SILENCE_ROOT_WARNING='1')
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=180);import_s=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-3000:])
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://probe.gd'],env=env,capture_output=True,text=True,timeout=120);probe_s=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-3000:]);print(mode,'actual native',import_s,probe_s,r.stdout[-2000:],flush=True)
 d=json.load(open(res/'native.json'));d.update({'mode':mode,'actual_cold_import_seconds':import_s,'actual_native_probe_seconds':probe_s})
 for role,path in role_map.items():
  r0=next(r for r in pins if r['runtime_path']==path);f=host/path
  assert len(f.read_bytes())==r0['bytes'] and sha(f.read_bytes())==r0['sha256']
  d['textures'][role]['source_sha256']=r0['sha256'];d['textures'][role]['native_raw_sha256']=sha((res/(role+'-native-raw.bin')).read_bytes());d['textures'][role]['source_raw_sha256']=sha((res/(role+'-source-raw.bin')).read_bytes());meta=f.with_suffix('.png.import')
  d['textures'][role]['actual_import_sidecar_sha256']=sha(meta.read_bytes())
  if role=='normal':assert meta.read_bytes()==normal
 for row in pins:
  f=host/row['runtime_path']
  # Prior source-sidecar UID may be stabilized by fresh importer; actual raw-body source always intact.
  if not f.name.endswith('.import'):assert len(f.read_bytes())==row['bytes'] and sha(f.read_bytes())==row['sha256'],(mode,row['runtime_path'])
 (res/'probe-summary.json').write_text(json.dumps(d,indent=2)+'\n')
 return host,d
base,baseline=stage('baseline')
for role in ['base','roughness','ao']:
 raw=(base/role_map[role]).with_suffix('.png.import').read_text()
 assert 'compress/mode=0' in raw and 'mipmaps/generate=false'in raw
 # Canonical source-sidecar candidate: explicitly lossless, appropriate nonnormal role, preserve all other settings incl source UID and channels.
 cand=raw.replace('mipmaps/generate=false','mipmaps/generate=true').replace('compress/normal_map=0','compress/normal_map=2').replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
 assert cand!=raw and 'compress/mode=0'in cand
 (P/'candidate_sidecars'/Path(str(role_map[role])+'.import').name).write_text(cand)
candidate,cand=stage('candidate')
negative,neg=stage('roughness-negative')
out=Path(os.environ['LINTON_MIP_HOSTS']);out.write_text(json.dumps({'baseline':str(base),'candidate':str(candidate),'roughness_negative':str(negative)},indent=2)+'\n')
(P/'proof/actual-native-three-cold-imports.json').write_text(json.dumps({'scope':'Exact current canonical normal sidecar baseline and current missing Linton 3 sidecars, proposed lossless mip-only nonnormal policies for 3 roles, actual roughness negative. No source material/data changes; no optical/performance acceptance.','current_canonical_source_pins':witness['source_witnesses'],'actual_canonical_sidecar_status':witness['sidecar_status'],'baseline':baseline,'candidate':cand,'roughness_negative':neg},indent=2)+'\n')
