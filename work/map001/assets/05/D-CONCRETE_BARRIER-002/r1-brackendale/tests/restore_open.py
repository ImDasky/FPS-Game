from pathlib import Path
import sys,hashlib,json,bpy
r,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);reg=json.loads((r/'production/Brackendale-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import os
source=r/'source/textures';source.mkdir(exist_ok=True,parents=True)
for n,p in reg['original_material_map_pins'].items():
 a=g/'textures'/n;b=source/n;assert sha(a)==p['sha256']
 if not b.exists():os.link(a,b)
 assert sha(b)==p['sha256']
f=r/'source/Brackendale-Editable.blend';assert sha(f)==reg['actual_editable_reopened']['sha256'];bpy.ops.wm.open_mainfile(filepath=str(f));out={}
for im in bpy.data.images:
 if im.source=='FILE':
  a=Path(bpy.path.abspath(im.filepath));assert a.is_file();im.reload();assert min(im.size)>0 and not im.packed_file;out[a.name]=sha(a);assert out[a.name]==reg['original_material_map_pins'][a.name]['sha256']
for n,p in reg['actual_native_tiers'].items():
 a=r/'production'/('Brackendale-'+n+'.glb');assert sha(a)==p['native_sha256'];o=bpy.data.objects['Brackendale'+n];o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==p['actual_triangles']
print('ACTUAL EDITABLE RECOVERED',len(out),'actual restored source images and three genuine mesh tiers/control',flush=True)
