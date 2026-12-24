from pathlib import Path
import tempfile,subprocess,os,shutil,json
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parents[1];P=D/'production';E=D/'proof';scene='F-FABRIC_SCRAP-003.tscn';v=[];uv=[];fac=[];g=''
rows=[]; maps=[Image.open(next((P/'textures').glob('*'+s+'.png'))).convert(mode) for s,mode in [('BaseColor','RGB'),('NormalGL','RGB'),('Roughness','L')]]
for pf in sorted((P/'meshes').glob('*Near_*.obj')):
 v=[];uv=[];fac=[];g=''
 for line in pf.read_text().splitlines():
  a=line.split()
  if not a:continue
  if line.startswith('# yarn '):g=a[-1]
  elif a[0]=='v':v.append(list(map(float,a[1:4])))
  elif a[0]=='vt':uv.append(list(map(float,a[1:3])))
  elif a[0]=='f':
   idx,tu,_=zip(*[[int(s)-1 for s in w.split('/')] for w in a[1:]]);fac.append((g,idx,tu))
 v=np.array(v);uv=np.array(uv);groups={}
 for g,ix,tu in fac:
  avg=uv[list(tu)].mean(0);cx=avg[0]*512;cy=(1-avg[1])*512
  if min(abs(cx-round(cx)),abs(cy-round(cy)))<.12:continue
  x,y=int(cx),int(cy);rgb=maps[0].getpixel((x,y));n=maps[1].getpixel((x,y));r=maps[2].getpixel((x,y))
  groups.setdefault(g,[]).append((x,y,{'label':g,'part':'NearWarp' if '_warp' in pf.stem else 'NearWeft','source_rgb8':list(rgb),'normal_rgb8':list(n),'roughness8':r,'center_m':list(v[list(ix)].mean(0))}))
 for j,(nm,xs) in enumerate(sorted(groups.items())):
  bucket=sorted(xs,key=lambda row:(row[0],row[1]));rows.append(bucket[int((len(bucket)-1)*(.15+.7*((j*.438)%1)))][2])
with tempfile.TemporaryDirectory(prefix='webbing-channel-') as temp:
 T=Path(temp);proj=T/'host';dest=proj/'imported'/'webbing';dest.mkdir(parents=True)
 for n in ('materials','meshes','textures'):shutil.copytree(P/n,dest/n)
 shutil.copy(P/scene,dest/scene);(proj/'project.godot').write_text((P/'project.godot').read_text().replace('res://'+scene,'res://imported/webbing/'+scene));points=T/'points.json';points.write_text(json.dumps(rows));env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(T/'cfg'),XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'))
 for cmd in [['godot','--headless','--editor','--path',str(proj),'--import'],['godot','--headless','--path',str(proj),'--script',str(D/'author/channel_readback.gd'),'--',str(points),str(E/'registered-texels.json')]]:
  r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=90);print(r.stdout[-240:],r.stderr[-420:]);assert r.returncode==0 and 'ERROR:' not in r.stderr
