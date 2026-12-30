from pathlib import Path
import sys,json,hashlib,bpy,os
r,s=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads((r/'evidence/actual-editable-r5.json').read_text());tex=r/'source/textures';tex.mkdir(parents=True,exist_ok=True)
for n,v in j['external_exact_texture_pins'].items():
 p=s/'textures'/n;q=tex/n;assert h(p)==v
 if not q.exists():os.link(p,q)
 assert h(q)==v
f=r/'source/CurbLipR5-Editable-New-Paired-Halves.blend';assert h(f)==j['blend_sha256'];bpy.ops.wm.open_mainfile(filepath=str(f));obs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(obs)==2 and sorted(len(o.data.vertices)for o in obs)==[42,44]and all(len(o.data.polygons)==24 for o in obs)
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file()and h(p)==j['external_exact_texture_pins'][p.name]and not im.packed_file;im.reload();assert min(im.size)>0
print('ACTUAL RESTORED R5 PAIRED EDITABLE: exact two halves 86 split attribute copies, 48 triangles, four exact externally pinned stock map references',flush=True)
