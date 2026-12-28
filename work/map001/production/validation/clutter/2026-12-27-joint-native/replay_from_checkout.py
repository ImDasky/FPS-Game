"""Read-only joint Godot 4.8 validation. Uses actual bytes from your repository working tree or existing Git object store. Does not fetch, expose credentials or edit the repo; all engine imports happen in a temporary directory."""
from pathlib import Path
import json,hashlib,tempfile,re,shutil,subprocess,sys,os,collections,posixpath,argparse
D=Path(__file__).resolve().parent; parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--profile',choices=['raw','normalized','all'],default='all');args=parser.parse_args();OUT=args.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
required=json.loads((D/'expected-runtime-source.json').read_text())['versions'];archived=tempfile.TemporaryDirectory(prefix='verified_git_clutter_inputs_');tmp=Path(archived.name);asset_rows={}
for name,revision in required.items():
 result=[]
 for row in revision['files']:
  p=args.repo/row['path'];h=row['sha256'];g=row['git_blob'];size=row['bytes']
  if p.is_file() and p.stat().st_size==size and hashlib.sha256(p.read_bytes()).hexdigest()==h:
   src=p
  else:
   src=tmp/g
   if not src.exists():
    cp=subprocess.run(['git','-C',str(args.repo),'cat-file','blob',g],capture_output=True)
    if cp.returncode:raise RuntimeError('Missing exact ordinary Git input '+row['path']+' at '+revision['pin']+'; no network fallback is attempted.')
    src.write_bytes(cp.stdout)
  v=src.read_bytes()
  if len(v)!=size or hashlib.sha256(v).hexdigest()!=h or hashlib.sha1(b'blob '+str(size).encode()+b'\0'+v).hexdigest()!=g:raise RuntimeError('Expected original input digest does not match '+row['path'])
  result.append((row['path'],src,h,g))
 asset_rows[name]=result
def resolve(f,p,root):
 if p.startswith('res://'):return 'res://'+posixpath.normpath(p[6:])
 return 'res://'+posixpath.normpath((f.parent.relative_to(root)/p).as_posix())
def info(scene,root):
 s=scene.read_text();lookup={}
 for line in re.findall(r'(?m)^\[ext_resource [^\]]+\]',s):
  m=re.search(r'path="([^"]+)"',line);i=re.search(r'id="([^"]+)"',line)
  if m and i:lookup[i[1]]=resolve(scene,m[1],root)
 roles=[]
 for node,body in re.findall(r'(?ms)^\[node ([^\]]+)\]\s*\n(.*?)(?=^\[|\Z)',s):
  ty=re.search(r'type="([^"]+)"',node)
  if not ty or ty[1]!='MeshInstance3D':continue
  nm=re.search(r'name="([^"]+)"',node)[1];par=re.search(r'parent="([^"]+)"',node)
  key=(par[1]+'/'if par and par[1]!='.'else'')+nm
  mesh=re.search(r'(?m)^mesh\s*=\s*ExtResource\("([^"]+)"\)',body);mat=re.search(r'(?m)^material_override\s*=\s*ExtResource\("([^"]+)"\)',body)
  roles.append(dict(node=key,mesh=lookup[mesh[1]] if mesh else'',material=lookup[mat[1]]if mat else''))
 return {'scene':'res://'+scene.relative_to(root).as_posix(),'roles':roles}
def replay(label,members,mode='original'):
 with tempfile.TemporaryDirectory(prefix='five_clutter_'+label+'_')as dirname:
  T=Path(dirname);(T/'project.godot').write_text('config_version=5\n[application]\nconfig/name="clutter verified Git runtime compatibility"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');home=T/'home';home.mkdir();env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),XDG_CONFIG_HOME=str(home/'config'))
  files={};hashes={};uids=collections.defaultdict(list);nbytes=0;original_values={};frozen_change=[];repair=D/'uid-correction';pins=json.load(open(repair/'source/actual-new-uid-pins.json')) if mode!='original' else{}
  for key in members:
   for target,p,h,g in asset_rows[key]:
    b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==h and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==g,target
    is_mallow_meta='/F-DAMAGED_CARDBOARD-003/' in target and target.endswith('.png.import')
    if is_mallow_meta:original_values[target]=b
    if mode=='capture-normalized' and is_mallow_meta and '/r2/' in target:
     text=b.decode();mt=re.search(r'(?m)^uid="[^"]+"$',text);assert mt
     b=(text[:mt.start()]+('uid="'+pins[Path(target).name]+'"')+text[mt.end():]).encode()
    elif mode=='frozen-repair' and is_mallow_meta:
     fixed=(repair/'normalized'/target).read_bytes();assert fixed!=b;frozen_change.append({'path':target,'input_sha256':h,'output_sha256':hashlib.sha256(fixed).hexdigest()});b=fixed
    dest=T/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);files[target]=dest;nbytes+=len(b);hashes[target]=hashlib.sha256(b).hexdigest()
    if target.endswith('.import'):
     m=re.search(r'(?m)^uid="([^"]+)"',b.decode()); 
     if m:uids[m[1]].append(target)
  idx={'assets':[],'pngs':[],'referenced_paths':[]};refs=set()
  for target,dest in files.items():
   if target.endswith('.tscn'):idx['assets'].append(info(dest,T))
   if target.endswith('.png'):idx['pngs'].append('res://'+target)
   if target.endswith(('.tscn','.tres')):
    for line in re.findall(r'(?m)^\[ext_resource [^\]]+\]',dest.read_text()):
     m=re.search(r'path="([^"]+)"',line)
     if m:refs.add(resolve(dest,m[1],T))
  idx['referenced_paths']=sorted(refs);assert all(str(k).startswith('res://') and (T/k[6:]).exists()for k in refs),[r for r in refs if not(T/r[6:]).exists()]
  (T/'project-index.json').write_text(json.dumps(idx));shutil.copy2(D/'check.gd',T/'check.gd')
  cold=subprocess.run(['godot','--headless','--path',str(T),'--editor','--import','--quit'],capture_output=True,text=True,env=env,timeout=240);comb=(cold.stdout+'\n'+cold.stderr)
  (OUT/(label+'-import.log')).write_text(comb.replace(dirname,'<temporary-detached-host>'));warn=[r[:250]for r in comb.splitlines()if any(v in r for v in ('ERROR:','WARNING:'))]
  rr=subprocess.run(['godot','--headless','--path',str(T),'--script','res://check.gd'],capture_output=True,text=True,env=env,timeout=180);testlog=(rr.stdout+'\n'+rr.stderr);(OUT/(label+'-checks.log')).write_text(testlog.replace(dirname,'<temporary-detached-host>'));q=next((v for v in rr.stdout.splitlines()if v.startswith('JOINT_NATIVE ')),None);native=json.loads(q.removeprefix('JOINT_NATIVE '))if q else{'failed':['no native result'], 'stderr':rr.stderr[-1400:]}
  changes={f:hashlib.sha256(p.read_bytes()).hexdigest()for f,p in files.items()if hashlib.sha256(p.read_bytes()).hexdigest()!=hashes[f]}
  final={'profile':label,'mode':mode,'intentionally_applied_overlay':frozen_change,'source_index':'expected-runtime-source.json','versions':members,'input_files':len(files),'input_bytes':nbytes,'tracked_import_metadata_before_cold':sum(f.endswith('.import')for f in files),'duplicate_input_uid_groups':{k:v for k,v in uids.items()if len(v)>1},'cold_returncode':cold.returncode,'cold_warnings_errors':warn,'tracked_files_rewritten_only_in_temporary_import':changes,'runtime_returncode':rr.returncode,'native':native}
  (OUT/(label+'-receipt.json')).write_text(json.dumps(final,indent=2)+'\n');print(label, len(files),nbytes, len(final['duplicate_input_uid_groups']),len(changes),cold.returncode,rr.returncode,native.get('instantiated'),native.get('mesh_role_total'),len(native.get('actual_textures',[])),native['failed'][:3],warn[:3],flush=True)
latest=['Harrow','Halden','Bracken','MallowLatest','ComberR4'];all9=['Harrow','Halden','BrackenR1','Bracken','MallowEarly','MallowLatest','ComberEarly','ComberR3','ComberR4']
if args.profile in ('raw','all'):replay('latest-five',latest);replay('nine-retained',all9)
if args.profile in ('normalized','all'):replay('latest-five-normalized',latest,'frozen-repair');replay('nine-retained-normalized',all9,'frozen-repair')
