"""Bounded artistic palette-only candidate on exact previous Wood092 maps and unchanged geometry, scene, original wall and receiver. Not a claim of measured age or source scan change."""
from pathlib import Path
import sys,hashlib,re,json
D=Path(__file__).resolve().parents[1];R=D.parent/'r1-aldwych';H=Path(sys.argv[1]);base='assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/';rev=base+'MutedStain/'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==s,p
 else:p.write_bytes(s)
m=R/'native/MAT_URB_AldwychStainedWood092_001.tres';s=m.read_text();assert s.count('Color(0.51, 0.42, 0.32, 1)')==1 and s.count('roughness = 0.94')==1
s=s.replace('Color(0.51, 0.42, 0.32, 1)','Color(0.31, 0.43, 0.50, 1)').replace('roughness = 0.94','roughness = 1.0').replace('soft satin brown exterior timber stain','muted neutral-brown exterior timber stain')
mt='MAT_URB_AldwychMutedTimberStain_001.tres';put(D/'native'/mt,s.encode());put(H/rev/mt,s.encode())
p=R/'native/PF_URB_AldwychStationaryLouvrePair_001.tscn';t=p.read_text();t=t.replace(m.name,mt)
t=re.sub(r'(path=")(SM_URB_Aldwych[^"]+\.obj")',r'\g<1>res://'+base+r'\g<2>',t)
pref='PF_URB_AldwychStationaryMutedPair_001.tscn';put(D/'native'/pref,t.encode());put(H/rev/pref,t.encode())
f=R/'fixtures/PF_AldwychActualRidgemereReceiver_001.tscn';v=f.read_text().replace(base+p.name,rev+pref);fx='PF_AldwychMutedActualRidgemereReceiver_001.tscn';put(D/'fixtures'/fx,v.encode());put(H/fx,v.encode())
print('palette material only',sha(m),sha(D/'native'/mt))
