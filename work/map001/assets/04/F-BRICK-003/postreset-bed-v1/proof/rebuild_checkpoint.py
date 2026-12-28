from pathlib import Path
import os,sys,json,shutil,tempfile,subprocess,hashlib
P=Path(__file__).resolve().parents[1];O=Path(os.environ.get('BRACKEN_ORIGINAL',str(P.parent/('r2'if(P.parent/'r2/production').is_dir()else'Bracken')/'production')))
def compare(p,q):
 h=lambda r:hashlib.sha256(r.read_bytes()).hexdigest()
 return {'sha256':h(q),'expected':h(p),'match':h(q)==h(p),'bytes':q.stat().st_size}
rows={}
with tempfile.TemporaryDirectory(prefix='bracken_body_replay_') as tmp:
 T=Path(tmp);(T/'author').mkdir();(T/'proof').mkdir();shutil.copy2(P/'author/form.py',T/'author/form.py')
 subprocess.run([sys.executable,'-B',str(T/'author/form.py')],check=True,stdout=subprocess.DEVNULL)
 for name in ('Near_Body','Far_Body','Near_Glaze','Far_Glaze'):
  # These shared glaze outputs are diagnostic reconstruction only; the native scene resolves original R2 resources.
  original=(O if 'Glaze' in name else P/'production')/'meshes'/(name+'.obj')
  rows[name]=compare(original,T/'production/meshes'/(name+'.obj'))
 for n in ('new-bed-design-Near.json','new-bed-design-Far.json','mesh-receipt.json'):
  rows[n]=compare(P/'proof'/n,T/'proof'/n)
with tempfile.TemporaryDirectory(prefix='bracken_old_cap_control_')as tmp:
 T=Path(tmp);(T/'author').mkdir();(T/'proof').mkdir()
 for n in ('author/form.py','proof/flat_control.py'):shutil.copy2(O.parent/n,T/n)
 subprocess.run([sys.executable,'-B',str(T/'proof/flat_control.py')],check=True,stdout=subprocess.DEVNULL)
 shutil.copytree(T/'proof/flat-mesh',P/'proof/flat-mesh',dirs_exist_ok=True)
assert all(v['match']for v in rows.values());(P/'proof/actual-clean-rebuild.json').write_text(json.dumps(rows,indent=2)+'\n');print('7/7 clean rebuild plus genuine R2 flat diagnostic regenerated')
