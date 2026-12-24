from pathlib import Path
import tempfile,subprocess,os,shutil,json
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parents[1];P=D/'production';E=D/'proof';scene='F-CAN_BOTTLE-002.tscn';v=[];uv=[];fac=[];g=''
for l in next((P/'meshes').glob('*Near.obj')).open():
 a=l.split()
 if l.startswith('# component'):g=a[-1]
 elif a[0]=='v':v.append(list(map(float,a[1:])))
 elif a[0]=='vt':uv.append(list(map(float,a[1:3])))
 elif a[0]=='f':
  idx,tu,_=zip(*[[int(s)-1 for s in w.split('/')] for w in a[1:]]);fac.append((g,idx,tu))
v=np.array(v);uv=np.array(uv);maps=[Image.open(next((P/'textures').glob('*'+s+'.png'))).convert(m) for (s,m) in [('BaseColor','RGB'),('NormalGL','RGB'),('Roughness','L')]]
groups={}
for g,ix,tu in fac:
 if g=='labelrim':continue
 avg=uv[list(tu)].mean(0);cx=avg[0]*512;cy=(1-avg[1])*512
 if min(abs(cx-round(cx)),abs(cy-round(cy)))<.095:continue
 x,y=int(cx),int(cy);rgb=maps[0].getpixel((x,y));n=maps[1].getpixel((x,y));r=maps[2].getpixel((x,y))
 group=('label_ink' if rgb[1]<160 and avg[1]>.595 else ('label_stock' if avg[1]>.595 else 'bare_label_reverse')) if g=='label' else g
 groups.setdefault(group,[]).append((x,y,{'label':group,'source_rgb8':list(rgb),'normal_rgb8':list(n),'roughness8':r,'center_m':list(v[list(ix)].mean(0))}))
rows=[]
for nm,k in [('body',5),('cap',5),('label_ink',4),('label_stock',4),('bare_label_reverse',2)]:
 bucket=sorted(groups[nm],key=lambda row:(row[0],row[1]))
 for x in np.linspace(.12,.87,k):rows.append(bucket[int((len(bucket)-1)*x)][2])
with tempfile.TemporaryDirectory(prefix='bottle-channel-') as temp:
 T=Path(temp);proj=T/'host';dest=proj/'imported'/'bottle';dest.mkdir(parents=True)
 for n in ('materials','meshes','textures'):shutil.copytree(P/n,dest/n)
 shutil.copy(P/scene,dest/scene);(proj/'project.godot').write_text((P/'project.godot').read_text().replace('res://'+scene,'res://imported/bottle/'+scene));points=T/'points.json';points.write_text(json.dumps(rows));env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(T/'cfg'),XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'))
 for cmd in [['godot','--headless','--editor','--path',str(proj),'--import'],['godot','--headless','--path',str(proj),'--script',str(D/'author/channel_readback.gd'),'--',str(points),str(E/'registered-texels.json')]]:
  r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=90);print(r.stdout[-240:],r.stderr[-420:]);assert r.returncode==0 and 'ERROR:' not in r.stderr
