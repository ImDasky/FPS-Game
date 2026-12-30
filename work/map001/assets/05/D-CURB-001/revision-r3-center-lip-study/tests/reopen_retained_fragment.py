from pathlib import Path
import sys,json,hashlib,bpy,os
r,s=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads((r/'evidence/actual-editable-fragment.json').read_text());tex=r/'source/textures';tex.mkdir(parents=True,exist_ok=True)
for n,v in j['exact_external_texture_pins'].items():
 p=s/'textures'/n;q=tex/n;assert h(p)==v
 if not q.exists():os.link(p,q)
 assert h(q)==v
f=r/'source/CurbLip-R3-Editable-Isolated-Component.blend';assert h(f)==j['blend_sha256'];bpy.ops.wm.open_mainfile(filepath=str(f));o=bpy.data.objects['R3 exact corrected central mortar'];assert len(o.data.vertices)==42 and len(o.data.polygons)==24
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file()and h(p)==j['exact_external_texture_pins'][p.name] and not im.packed_file;im.reload();assert min(im.size)>0
print('ACTUAL RESTORED EDITABLE COMPONENT 42 native attribute copies, 24 triangles, exact four shared referenced material maps',flush=True)
