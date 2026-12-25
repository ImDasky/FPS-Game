"""Explicit delta from the hash-locked R5 source package. Never duplicate unchanged runtime meshes or count twice."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
old,new=map(Path,sys.argv[1:3]);f5=old/'receipt/loggia-native-source-manifest.json';qh=hashlib.sha256(f5.read_bytes()).hexdigest();assert qh=='f90d083c3c6872ee71e1f9773582691986bb877913d8cc30b7759b76364b4e1b'
def row(f):return {'path':str(f.relative_to(new)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def material(f):return f.is_file() and f.suffix not in {'.blend','.blend1'} and f.name!='manifest.py'
sf=[f for f in (new/'source').rglob('*') if material(f)];same=[];delta=[]
for f in sorted(sf):
 r=row(f);of=old/r['path']
 if of.exists() and of.read_bytes()==f.read_bytes():same.append(r)
 else:delta.append(r)
d=new/'receipt/r6';vr=new/'preview/r6';primary=vr/'10-actual-raking-textureless-cast-flutes.png';im=Image.open(primary);im.save(primary.with_suffix('.webp'),quality=92,method=6)
receipt_names=['native-assembly.json','native-solids-metric.json','physical-witnesses.json','editable-cold-open.json','actual-both-terminal-profile-comparison.json','lod-sampling.json','native.log','import.log']
o={'asset_id':'A-BALCONY-002','revision':'R6 targeted cast flute terminations; same candidate, not additional baseline','base_manifest_path':'A-BALCONY-002/receipt/loggia-native-source-manifest.json','base_manifest_sha256':qh,'status':'VALIDATING. No separate numeric scoped art pass, native graphical/live game or hardware acceptance at freeze.','instructions':'Overlay exact changed source files on the R5 native/source tree; all other pinned sources are byte-for-byte identical. Detached observed sibling R6 reviews belong to 002, not separate inventory. Do not commit .blend as a REST blob.','files':{'changed_source':delta,'unchanged_exact_source_from_r5':same,'actual_technical_checks':[row(d/n) for n in receipt_names],'actual_raking_clay':[row(primary),row(primary.with_suffix('.webp'))]},'lfs_only_editable_binary':row(new/'source/Inset_Loggia_4m_002.blend'),'tech':{'native_checks':448,'native_failures':0,'near_tris':17580,'far_tris':4640,'near_detailed_apron_lod_switch_m':7,'other_lod_switch_m':13,'non_apron_meshes_byte_exact':10,'native_visual_frame_exists':False},'pending':['same-angle source material close','independent review of radial crown and larger asset','target graphical receiving scene and hardware performance','Ben asynchronous review']}
f=new/'receipt/r6-source-delta.json';f.write_text(json.dumps(o,indent=2)+'\n');print(row(f),[(k,len(v)) for k,v in o['files'].items()],o['lfs_only_editable_binary'])
