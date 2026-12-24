from pathlib import Path
import shutil,tempfile,sys,json,os,subprocess
from weave import NW,px,pz,x0,z0,surf
D=Path(__file__).resolve().parents[1];P=D/'production';E=D/'proof';scene='F-FABRIC_SCRAP-003.tscn';logs={}
probes=[]
for i,j in [(1,1),(1,2),(3,6),(4,8),(4,7),(5,3),(7,5),(7,6),(8,2),(9,4),(10,7),(11,3),(11,6),(12,2)]:
 x=x0+i*px;z=z0+j*pz;a=surf(x,z);b=surf(x+px*.5,z+pz*.5);probes.append({'i':i,'j':j,'top_yarn_lane':j if (i+j)%2==0 else NW+i,'over_under_xz_m':[a[0]/1e3,a[2]/1e3],'physical_hole_xz_m':[b[0]/1e3,b[2]/1e3]})
with tempfile.TemporaryDirectory(prefix='map001-wren-webbing-') as folder:
 T=Path(folder);H=T/'host';dest=H/'map/urban_kit/clutter';dest.mkdir(parents=True);qa=H/'qa';qa.mkdir()
 for sub in ('materials','meshes','textures'):shutil.copytree(P/sub,dest/sub)
 shutil.copy(P/scene,dest/scene);[shutil.copy(p,qa/p.name) for p in E.glob('Unturned_*.obj')];shutil.copy(E/'source-plies.json',qa/'source-plies.json');(qa/'probes.json').write_text(json.dumps(probes));(H/'project.godot').write_text((P/'project.godot').read_text().replace('res://'+scene,'res://map/urban_kit/clutter/'+scene))
 env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(T/'cfg'),XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'))
 for tag,c in [('cold-import',['godot','--headless','--editor','--path',str(H),'--import']),('startup',['godot','--headless','--path',str(H),'--quit-after','4']),('native',['godot','--headless','--path',str(H),'--script',str(D/'author/verify_webbing.gd'),'--','res://map/urban_kit/clutter',str(E/'native-readback.json')])]:
  res=subprocess.run(c,env=env,capture_output=True,text=True,timeout=120);txt=(res.stdout+res.stderr).replace(str(T),'$TEMP').replace(str(D),'$ASSET');(E/(tag+'.log')).write_text(txt);logs[tag]={'returncode':res.returncode,'errors':[line for line in txt.splitlines() if 'ERROR:' in line or 'Parse Error:' in line]};print(tag,logs[tag])
(E/'native-run.json').write_text(json.dumps(logs,indent=2)+'\n')
if any(r['returncode'] or r['errors'] for r in logs.values()):sys.exit(1)
