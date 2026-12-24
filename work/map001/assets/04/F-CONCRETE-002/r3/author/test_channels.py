from pathlib import Path
import tempfile,subprocess,os,shutil,json
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parents[1];P=D/'production';E=D/'proof';scene='F-CONCRETE-002.tscn';v=[];uv=[];fac=[];g=''
for l in next((P/'meshes').glob('*Near.obj')).open():
 a=l.split()
 if l.startswith('# chart'):g=a[-1]
 elif a[0]=='v':v.append(list(map(float,a[1:])))
 elif a[0]=='vt':uv.append(list(map(float,a[1:3])))
 elif a[0]=='f':
  idx,tu,_=zip(*[[int(s)-1 for s in w.split('/')] for w in a[1:]]);fac.append((g,idx,tu))
v=np.array(v);uv=np.array(uv);maps=[Image.open(next((P/'textures').glob('*'+s+'.png'))).convert(m) for (s,m) in [('BaseColor','RGB'),('NormalGL','RGB'),('Roughness','L'),('AO','L')]]
groups={}
for g,ix,tu in fac:
 if g=='labelrim':continue
 avg=uv[list(tu)].mean(0);cx=avg[0]*512;cy=(1-avg[1])*512
 if min(abs(cx-round(cx)),abs(cy-round(cy)))<.095:continue
 x,y=int(cx),int(cy);rgb=maps[0].getpixel((x,y));n=maps[1].getpixel((x,y));r=maps[2].getpixel((x,y))
 group=g;ao=maps[3].getpixel((x,y));groups.setdefault(group,[]).append((x,y,{'label':group,'source_rgb8':list(rgb),'normal_rgb8':list(n),'roughness8':r,'ao8':ao,'center_m':list(v[list(ix)].mean(0))}))
rows=[]
for nm in ('top','front','back','right','left','bottom'):
 bucket=sorted(groups[nm],key=lambda row:(row[0],row[1]));center=[bucket[int((len(bucket)-1)*q)] for q in (.14,.48,.80)]
 extremes=sorted(bucket,key=lambda z:sum(z[2]['source_rgb8']));center.extend([extremes[len(extremes)//32],extremes[-max(1,len(extremes)//32)]])
 rows.extend(z[2] for z in center)
with tempfile.TemporaryDirectory(prefix='fragment-channel-') as temp:
 T=Path(temp);proj=T/'host';dest=proj/'imported'/'precast';dest.mkdir(parents=True)
 for n in ('materials','meshes','textures'):shutil.copytree(P/n,dest/n)
 shutil.copy(P/scene,dest/scene);(proj/'project.godot').write_text((P/'project.godot').read_text().replace('res://'+scene,'res://imported/precast/'+scene));points=T/'points.json';points.write_text(json.dumps(rows));env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(T/'cfg'),XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'))
 for cmd in [['godot','--headless','--editor','--path',str(proj),'--import'],['godot','--headless','--path',str(proj),'--script',str(D/'author/channel_readback.gd'),'--',str(points),str(E/'registered-texels.json')]]:
  r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=90);print(r.stdout[-240:],r.stderr[-420:]);assert r.returncode==0 and 'ERROR:' not in r.stderr
