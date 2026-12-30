from pathlib import Path
import sys,json,hashlib,bpy,os
r,s=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);j=json.loads((r/'production/Alderwick-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();t=r/'source/textures';t.mkdir(exist_ok=True,parents=True)
for n,p in j['stone_source_pins'].items():
 a=s/'textures'/n;b=t/n;assert sha(a)==p['sha256']
 if not b.exists():os.link(a,b)
 assert sha(b)==p['sha256']
f=r/'source/Alderwick-Editable.blend';assert sha(f)==j['source_reopen']['sha256'];bpy.ops.wm.open_mainfile(filepath=str(f));actual={}
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file();im.reload();assert min(im.size)>0 and not im.packed_file;actual[p.name]=sha(p)
assert actual==j['source_reopen']['images']
for t in ['Near','Far']:
 p=r/'production'/('Alderwick-'+t+'.glb');assert sha(p)==j['native_tiers'][t]['sha256']
print('ALDERWICK EXACT REOPEN',len(actual),'source images, actual original editable model, both native export hashes',flush=True)
