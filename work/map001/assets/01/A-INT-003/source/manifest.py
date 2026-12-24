"""Record original deliverables; all paths relative to asset root. No source scan, rerender, cache, synthetic placeholder or prior package counted twice."""
from pathlib import Path
import json,hashlib,sys
d=Path(sys.argv[1]).resolve();mode=sys.argv[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return {'path':p.relative_to(d).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
src=sorted(f for f in (d/'source').rglob('*') if f.is_file() and '__pycache__' not in f.parts)
groups={'native_runtime':[get(f) for f in src if 'native' in f.relative_to(d).parts],'editable_source_and_docs':[get(d/'BRIEF.md')]+[get(f) for f in src if 'native' not in f.relative_to(d).parts],'technical_receipts':[get(d/'receipt/native-freeze.json')]+[get(f) for f in sorted((d/'verified').glob('*')) if f.is_file() and f.name!='preview-origins.json']}
if mode=='complete':
 groups['actual_visuals']=[get(f) for f in sorted((d/'preview').glob('*')) if f.suffix.lower() in ('.webp','.png')]
 groups['technical_receipts'].append(get(d/'verified/preview-origins.json'))
 assert sum(x['path'].endswith('.png') for x in groups['actual_visuals'])>=14
 assert any(x['path'].endswith('actual-service-room-alcove.webp') for x in groups['actual_visuals'])
counts={k:{'files':len(v),'bytes':sum(x['bytes'] for x in v)} for k,v in groups.items()}
j={'asset_id':'A-INT-003','human_name':'Recessed service-room partition with cast logbook sill','map':'Map001 / Urban Conflict 001','category':'A interior wall module','assigned_agent':'01 architecture','phase':'VALIDATING; autonomous detached work; not accepted in a playable full game, not a second count for the optional assembly','repository_destination':'work/map001/assets/01/A-INT-003 on production/map001/integration only','capture_destination':'work/map001/production/previews/A-INT-003','countable_if_approved':1,'shared_sources':'Unmodified K-PLASTER-001 and K-CONCRETE-001 plus the optional, prior A-DOOR_FRAME-002 combine fixture. Exact SHA/authorized Library sources and remount paths are recorded in three source locks; the original large image/source packages not duplicated.','acceptance_limit':'Independent art rubric, actual large shared source availability at project mount, true Godot framebuffer, actual base-game placement and target performance are separate conditions. Original published 2K textures have zero imported mips in this host, not silently changed here.','files':groups,'counts':counts}
dest=d/'receipt'/('alcove-full-delivery-manifest.json' if mode=='complete' else 'alcove-source-and-native-receipts.json');dest.write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n');print(counts);print(get(dest))
