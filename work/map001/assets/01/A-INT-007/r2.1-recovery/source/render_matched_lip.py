"""Render the actual R2 source with the separate R2.1 lip present or absent, from unchanged genuine eye/rake cameras.
Usage: ... -- R2_DIR CONFIRMED_PBR_HOST CERAMIC_HOST OUT. Set ALDER_OPTICAL_FIX=1 to display actual new geometry.
The rest of each source scene, including original 30 meshes, camera, lighting and fixed random seed, is identical.
Both arms use the exact native powdercoat scalar metal=0 and 1/8 normal; CPU Cycles optics are not a Godot GPU."""
from pathlib import Path
import os,sys,hashlib
Q=Path(__file__).resolve().parents[1];d=Path(sys.argv[sys.argv.index('--')+1])
p=d/'source/render_alderwick.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='5360eb05cb6b6b59caa439c8fbed8889a33887d131c0e4755c4ab3951ec193b3'
S=p.read_text().replace("True,.22);buf,_=base('Recovered static elastomer',(0.031,.038,.039),0,.78)","True,.0);coat.node_tree.nodes.get('Normal Map').inputs['Strength'].default_value=.125;buf,_=base('Recovered static elastomer',(.023,.025,.024),0,.72)")
if os.environ.get('ALDER_OPTICAL_FIX')=='1':
 S=S.replace("moving=['HemmedLiftoutCarrier','CarrierMortar','NineCarrierTiles'];SHA={}","roles['RolledCarrierLip']=coat;moving=['HemmedLiftoutCarrier','CarrierMortar','NineCarrierTiles','RolledCarrierLip'];SHA={}")
 S=S.replace("for f in sorted((d/'native').glob('*.obj')):","for f in sorted((d/'native').glob('*.obj'))+sorted((Q/'native').glob('*.obj')):")
S=S.replace("'asset':'A-INT-007 R2 recovery'","'asset':'A-INT-007 dedicated R2/R2.1 lining comparison','lip_present':os.environ.get('ALDER_OPTICAL_FIX')=='1'")
exec(compile(S,str(p),'exec'))
