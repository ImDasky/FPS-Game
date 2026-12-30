"""Open the released-for-review mixed source (same exact R1 geometry, independently editable R1.1 finish library). Use blender -P source/open_lindenfold_r11.py -- ABSOLUTE_ASSET_ROOT. Never overwrites the original."""
from pathlib import Path
import sys,bpy,json,hashlib
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();reg=json.loads((r/'production/Lindenfold-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=r/'source/Lindenfold-Editable.blend';mfile=r/'source/Lindenfold-R11-Cast-Finishes.blend';assert sha(base)==reg['source_reopened']['sha256'];bpy.ops.wm.open_mainfile(filepath=str(base));roles=['CoverFace','OuterCasting','LeafRelief'];raw={k:bpy.data.materials[k]for k in roles}
with bpy.data.libraries.load(str(mfile),link=True)as (a,b):
 assert all(n in a.materials for n in roles)
 b.materials=roles[:]
finish={m.name:m for m in b.materials};swaps={}
for col in [c for c in bpy.data.collections if c.name.startswith('Actual ')]:
 for o in col.objects:
  if o.type!='MESH':continue
  for s in o.material_slots:
   for n in roles:
    if s.material==raw[n]:s.material=finish[n];swaps[o.name]=n;break
assert len(swaps)==6,swaps
tex={};scores={}
for n,mat in finish.items():
 chan={}
 for k in mat.node_tree.nodes:
  if k.type!='TEX_IMAGE' or k.image is None:continue
  im=k.image;p=Path(bpy.path.abspath(im.filepath,library=im.library));assert p.is_file()and im.packed_file is None,(im.name,p);im.reload();assert min(im.size)>0;tex[p.name]=sha(p);chan[k.label]=[p.name,int(im.size[0]),int(im.size[1])]
 assert chan['NormalGL'][0]=='Lindenfold_cast_normal.jpg' and chan['Roughness'][0]=='Lindenfold_cast_rough.jpg'and chan['BaseColor'][0]=='Lindenfold_cast_base.jpg';scores[n]=chan
if '--proof' in sys.argv:
 (r/'evidence/source-r11-reopen.json').write_text(json.dumps({'scope':'Actual local native Blender geometry opened, exact linked R11 material source loaded from its own saved .blend file afresh. No modified copy of the base editable geometry is necessary.','geometry_sha256':sha(base),'finish_library_sha256':sha(mfile),'actual_roles_rebound_per_tier':swaps,'exact_image_readback_sha256':tex,'actual_resolved_channels':scores},indent=2)+'\n')
print('LINDENFOLD ACTUAL CONTINUATION SOURCE REOPEN',len(swaps),len(tex),flush=True)
