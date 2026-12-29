"""Stage optional terminal only and unchanged original camera fixture, no edits to R1 Godot paths."""
from pathlib import Path
import sys,shutil,json,hashlib
D=Path(__file__).resolve().parents[1];R=D.parent/'r1-briarwell';H=Path(sys.argv[1]);N=D/'native';F=D/'fixtures'
ex=json.loads((N/'terminal-r2-dimensions.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/'native/PF_URB_BriarwellWainscotPartition_008.tscn')==ex['R1_exact_main_prefab_sha256'];assert sha(R/'native/MAT_URB_BriarwellWood092Varnish_008.tres')==ex['R1_exact_material_sha256']
r1='res://assets/map001/architecture/A-INT-008/Briarwell/';r2='res://assets/map001/architecture/A-INT-008/BriarwellR2Terminal/'
end='PF_URB_BriarwellOptionalTerminal_R2_008.tscn';s=(R/'native/PF_URB_BriarwellOptionalTerminal_008.tscn').read_text().replace(r1+'SM_URB_BriarwellOptionalReturnWood_008.obj',r2+ex['R2_return_wood_mesh']['file']).replace('BriarwellOptionalTerminalEnd','BriarwellOptionalTerminalEndR2').replace('Extends 12mm beyond x2 snap line','Extends 38mm beyond x2 snap line')
(N/end).write_text(s)
fn='PF_BriarwellR2ActualApartmentReceiver_008.tscn';s=(R/'fixtures/PF_BriarwellActualApartmentReceiver_008.tscn').read_text().replace(r1+'PF_URB_BriarwellOptionalTerminal_008.tscn',r2+end)
(F/fn).write_text(s)
out=H/'assets/map001/architecture/A-INT-008/BriarwellR2Terminal';out.mkdir(exist_ok=True,parents=True)
for f in N.iterdir():
 if f.suffix in ['.obj','.tscn','.import']:shutil.copy2(f,out/f.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'terminal-r2-dimensions.json',H/'briarwell-terminal-r2-expected.json')
print(end,fn)
