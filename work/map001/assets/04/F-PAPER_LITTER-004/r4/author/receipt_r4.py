from pathlib import Path
import json,hashlib,sys
P=Path(__file__).resolve().parents[1];E=P/'proof';stage=sys.argv[1];assert stage in ('core','review')
def pin(q):return {'path':str(q.relative_to(P)),'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size}
files=[P/'README.md',*[q for q in (P/'author').rglob('*') if q.is_file() and '__pycache__' not in q.parts],*[q for q in (P/'production').rglob('*') if q.is_file() and '.godot' not in q.parts]]
files.extend(E/n for n in ['source-build.json','native-rehomed.json','native-cold-run.json','revision-scope.json','native-registered-texels.json','geometry-independent.json','punch-measure.json','lod-fit.json'])
if stage=='review':
 files.extend(q for q in (P/'previews').iterdir() if q.is_file());files.extend(q for q in [E/'camera-ledger.json',E/'r3-to-r4-screen.json',E/'review-note.json'] if q.is_file())
disposition='VALIDATING; independent art review pending'
if (E/'review-note.json').exists():disposition=json.loads((E/'review-note.json').read_text()).get('status',disposition)
rec={'asset':'F-PAPER_LITTER-004','revision':'R4','parent_R3_candidate_git':'bbb530aef9921cd6dc3169a37f64d7fe69c85759','source_kind':'Original authoring Python, human-editable native Wavefront OBJ commercial-environment art, Godot-native portable scene; no binary re-encoding','disposition':disposition,'previously_integrated':False,'runtime_geometry':'Near 2808; far 596; 33/33 resource/profile checks plus independent topology and texture tests. No claim of native game render or GPU performance.','verification':'16/16 native registered source-backed samples; eight remapped UV negatives rejected; all 1,500 protected positions, normals and UVs stayed unchanged; two exposed tear profiles and partially convex bare paper rim.','inventory':[pin(q) for q in sorted(set(files))]}
p=E/('r4-'+stage+'-manifest.json');p.write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n');print('COUNT',len(files),'SHA',hashlib.sha256(p.read_bytes()).hexdigest(),p)
