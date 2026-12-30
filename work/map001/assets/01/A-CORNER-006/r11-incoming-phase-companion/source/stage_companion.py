"""Stage exact previous source host in a new directory; inherit actual original corner and override only two plaster mesh resources."""
from pathlib import Path
import json,hashlib,shutil,sys
D=Path(__file__).resolve().parents[1];N=D/'native';stock,host=map(Path,sys.argv[1:]);assert not host.exists();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();lk=json.loads((D/'source/existing-stock-lock.json').read_text());assert all(sha(stock/p)==e['sha256']for p,e in lk['files'].items())
for p in stock.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(stock)
 if '.godot'in q.parts or p.suffix=='.log':continue
 f=host/q;f.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,f)
j=json.loads((N/'geometry.json').read_text())
s='''[gd_scene format=3]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CORNER-006/Brackenwell/PF_URB_BrackenwellReentrantDadoCorner_006.tscn" id="base"]
'''
for tier in ['Near','Far']:s+=f'[ext_resource type="Mesh" path="{j["roles"]["PlasterIncomingPhase"+tier]["file"]}" id="{tier}"]\n'
s+='''[node name="BrackenwellIncomingPhaseCompanion006" instance=ExtResource("base")]
metadata/usage = "Original existing Brackenwell inherited; only incoming-phase plaster near/far companion mesh references override. No new physical core, wood or collision source. Static fictional modular artifact."
'''
for tier in ['Near','Far']:s+=f'[node name="Plaster" parent="{tier}" index="0"]\nmesh = ExtResource("{tier}")\n'
pf='PF_URB_BrackenwellIncomingPhaseCompanion_006.tscn';(N/pf).write_text(s);dst=host/'assets/map001/architecture/A-CORNER-006/BrackenwellIncomingPhase';dst.mkdir(parents=True,exist_ok=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.import','.tscn']:shutil.copy2(p,dst/p.name)
old=host/'PF_BriarwellShortWingFullPerimeterExactBasisCorrected001.tscn';s=old.read_text();base='res://assets/map001/architecture/A-CORNER-006/Brackenwell/PF_URB_BrackenwellReentrantDadoCorner_006.tscn';comp='res://assets/map001/architecture/A-CORNER-006/BrackenwellIncomingPhase/'+pf;assert s.count(base)==1
s=s.replace(base,comp).replace('[node name="BriarwellShortWingFullPerimeterDiagnostic001"','[node name="BriarwellShortWingPhaseCorrectedDiagnostic001"').replace('4m closed perimeter geometric contact fixture, two phases each 1.5m, four already held corner candidates, exact old floor/roof; intentionally no door/access; no playable or integrated room.','4m closed same exact geometry contact fixture, two phases each 1.5m, four incoming-phase plaster-only inherited companions; intentionally no door/access; no gameplay or integrated room.')
f='PF_BriarwellShortWingPhaseCorrectedDiagnostic001.tscn';(D/'fixtures'/f).write_text(s);(host/f).write_text(s);print('staged',len(lk['files']),'unchanged exact previous source files, two new companion mesh refs only')
