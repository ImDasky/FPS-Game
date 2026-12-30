from pathlib import Path
import sys,hashlib,json,bpy,os
r,s=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);reg=json.loads((r/'production/Brackendale-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=r/'source/textures';d.mkdir(exist_ok=True,parents=True)
for n,p in reg['original_material_map_pins'].items():
 f=s/'textures'/n;assert sha(f)==p['sha256'];q=d/n
 if not q.exists():os.link(f,q)
 assert sha(q)==p['sha256']
f=r/'source/Brackendale-Editable.blend';assert sha(f)==reg['actual_editable_reopened']['sha256'];bpy.ops.wm.open_mainfile(filepath=str(f));actual={}
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file()and not im.packed_file;im.reload();assert min(im.size)>0;actual[p.name]=sha(p);assert actual[p.name]==reg['original_material_map_pins'][p.name]['sha256']
for tier,q in reg['actual_native_tiers'].items():
 f=r/'production'/('Brackendale-'+tier+'.glb');assert sha(f)==q['native_sha256'];o=bpy.data.objects['Brackendale'+tier];o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==q['actual_triangles']
print('Verified actual rejected source, two geometry tiers, four original material maps',actual,flush=True)
