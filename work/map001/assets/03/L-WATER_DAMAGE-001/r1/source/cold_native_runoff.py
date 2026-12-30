from pathlib import Path
import subprocess,os,shutil,tempfile,hashlib,json,zipfile
from PIL import Image
r=Path(__file__).resolve().parents[1];a=r.parent;T=a/'narrow-seam-r1';C=a/'repair-mortar-r2/receiver';j=json.loads((a.parent/'published-since-fdad222.json').read_text());q=json.loads((a.parent/'tree-fdad222-lane-03.json').read_text());rows=[]
known={v['path']:v['sha']for v in j+q}
archive=a/'Map001-Tavernell-K-CONCRETE-007-R1-Actual-Cast-Joint-Source.zip'
archive_sha=hashlib.sha256(archive.read_bytes()).hexdigest()
assert archive_sha=='f07df07e436a0f6dd4414123d325864355d5fe435f9acb0c768e5600c4ac302d'
assert os.getxattr(archive,'user.library-file-id').decode()=='libfile_19406c8cc3748191a53100b89b61919f'
archive_members={}
with zipfile.ZipFile(archive)as z:
 assert z.testzip()is None
 for name in z.namelist():
  if name.startswith('production/') and not name.endswith('/'):archive_members[name]=hashlib.sha256(z.read(name)).hexdigest()

for folder,loc,filter in [(T/'production','K-CONCRETE-007/r1/production/',lambda p:p.suffix in ['.obj','.png','.jpg','.tres','.tscn']),(C,'K-CONCRETE-001/revision/production/textures/',lambda p:p.suffix=='.png')]:
 for p in folder.iterdir():
  if p.is_file() and filter(p):
   b=p.read_bytes();s=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();dst='work/map001/assets/03/'+loc+p.name
   dg=hashlib.sha256(b).hexdigest()
   if known.get(dst)==s:storage='ACTUAL_PREVIOUS_ORDINARY_BLOB_INDEX_MATCH'
   else:
    assert folder==T/'production' and archive_members.get('production/'+p.name)==dg,(dst,s,known.get(dst))
    storage='EXACT_PRIOR_PRIVATE_ARCHIVE_MEMBER_ONLY_UNVERIFIED_CANONICAL_PATH'
   rows.append({'repository_destination':dst,'git_blob':s,'sha256':dg,'bytes':len(b),'source_custody':storage})
(r/'evidence/actual-existing-receiver-blob-readback.json').write_text(json.dumps({'scope':'Ordinary indexed path matches are distinguished from exact local prior private archive members. Tavernell canonical wall depends on archive-backed unverified current Git paths; held, not represented as published. No stock copies delivered.','prior_archive':{'library_id':'libfile_19406c8cc3748191a53100b89b61919f','sha256':archive_sha,'bytes':archive.stat().st_size},'files':rows},indent=2)+'\n')
results=[]
for i,rel in enumerate(['canonical/actual/urbanwall','independent/deep/vertical/assetkit']):
 with tempfile.TemporaryDirectory(prefix='linmere-cold-native-')as td:
  root=Path(td);base=root/rel;p=base/'L-WATER_DAMAGE-001/r1/production';shutil.copytree(r/'production',p);shutil.copytree(T/'production',base/'K-CONCRETE-007/r1/production');shutil.copytree(C,base/'K-CONCRETE-001/revision/production/textures')
  hashes={k:hashlib.sha256(Image.open(p/n).convert(m).tobytes()).hexdigest()for k,n,m in [('rgba','TEX_Linmere_ActualPaleRunoff_AlbedoAlpha.png','RGBA'),('orm','TEX_Linmere_ActualPaleRunoff_ORM.png','RGB')]}
  (root/'expected.json').write_text(json.dumps(hashes));shutil.copyfile(r/'source/verify_native_runoff.gd',root/'verify.gd');(root/'project.godot').write_text('[application]\nconfig/name="Linmere true vertical residue native"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(x):return subprocess.run(['godot','--headless','--path',str(root),*x],capture_output=True,text=True,env=env,timeout=120)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
  for imp in p.glob('*.png.import'):
   imp.write_text(imp.read_text().replace('process/fix_alpha_border=true','process/fix_alpha_border=false').replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
   if i==0:shutil.copyfile(imp,r/'production'/imp.name)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-2500:]
  g=go(['--quit-after','90','-s','res://verify.gd','--','res://'+rel]);log=g.stdout+g.stderr;print(log[:2500],flush=True);(r/'evidence'/f'native-host-{i+1}.log').write_text(log);assert (root/'linmere-result.json').exists(),log[:2500];results.append(json.loads((root/'linmere-result.json').read_text()));(r/'evidence/actual-native-vertical-runoff-hosts.json').write_text(json.dumps({'hosts':results,'scope':'Native resource, transform, real same geometry and actual texture bytes/shader binding checked on two independent relocated Godot 4.8 GL compatibility diagnostic hosts. No GPU pixel claim.'},indent=2)+'\n');assert g.returncode==0,log[:2000]
