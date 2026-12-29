"""Apply exactly one change to the source-archived R1 generator. Use exact existing donors, copy only changed mesh bodies and dimensions.
Usage: python generate_kingswell_r11.py <brick source> <plaster source>
"""
from pathlib import Path
import sys,hashlib,json,tempfile,subprocess,os,shutil
D=Path(__file__).resolve().parents[1];R=D.parent/'r1-kingswell';old=R/'native';out=D/'native'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=R/'source/form_kingswell.py';assert sha(src)=='e12232af080df9ad80a9b051ebe603fe624334ffd0f1b707860d71c316898ed2'
s=src.read_text();a="lo=[l,y0,q-d],hi=[h,y1,q]";b="lo=[xmax-d,y0,l],hi=[xmax,y1,h]"
assert s.count(a)==1 and s.count(b)==1
s=s.replace(a,"lo=[l,y0,q-(.065 if soldier and i==len(fs)-1 else d)],hi=[h,y1,q]").replace(b,"lo=[xmax-(.065 if soldier and i==len(ss)-1 else d),y0,l],hi=[xmax,y1,h]")
with tempfile.TemporaryDirectory(prefix='kingswell-r11-',dir=D) as tmp:
 t=Path(tmp);script=t/'form_corrected.py';script.write_text(s);n=t/'native';env=dict(os.environ,PYTHONPATH=str(R/'source'))
 subprocess.run([sys.executable,str(script),sys.argv[1],sys.argv[2],str(n)],env=env,check=True)
 oldj=json.loads((old/'source-dimensions.json').read_text());newj=json.loads((n/'source-dimensions.json').read_text())
 unchanged={}
 for k in oldj['roles']:
  a=old/oldj['roles'][k]['file'];b=n/newj['roles'][k]['file']
  if k in ['BrickNear','BrickFar']:
   assert sha(a)!=sha(b);shutil.copy2(b,out/b.name)
  else:
   assert a.read_bytes()==b.read_bytes(),k;unchanged[k]={'path':a.name,'sha256':sha(a)}
 newj['revision']='R1.1 source-backed physical nearest soldier depth correction'
 newj['R1_unchanged_source_meshes']=unchanged
 newj['R1_original_generator_sha256']=sha(src)
 newj['correction']='Only nearest perpendicular soldier Front_33_5 and Side_33_5 now physically 65mm facing depth. Same source extents, back support, visible facade, registered materials, other 155 bricks, mortar and collision.'
 (out/'source-dimensions.json').write_text(json.dumps(newj,indent=2)+'\n')
 print(unchanged)
