"""Sample face centroids on both skins and match transported source PNG texels to the
actual in-engine imported arrays and texture Images, not to a Blender screenshot."""
from pathlib import Path
import tempfile,sys,subprocess,os,json,shutil,math
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parents[1];P=D/'production';out=D/'proof'
vs=[];uv=[];faces=[]
for line in next((P/'meshes').glob('*Near.obj')).open():
 a=line.split()
 if a[0]=='v':vs.append(list(map(float,a[1:4])))
 elif a[0]=='vt':uv.append(list(map(float,a[1:3])))
 elif a[0]=='f':
  ii=list(zip(*[tuple(int(x)-1 for x in s.split('/')) for s in a[1:]]));faces.append(ii[:2])
vs=np.array(vs);uv=np.array(uv)
raw=Image.open(next((P/'textures').glob('*BaseColor.png'))).convert('RGB');rough=Image.open(next((P/'textures').glob('*Roughness.png'))).convert('L');normal=Image.open(next((P/'textures').glob('*NormalGL.png'))).convert('RGB')
pool={}
for inds,ui in faces:
 vv=uv[list(ui)].mean(0);px=vv[0]*1024;py=(1-vv[1])*1024
 # steer away from roundoff at an exact pixel boundary.
 if abs(px-round(px))<.11 or abs(py-round(py))<.11:continue
 x,y=int(px),int(py);rgb=raw.getpixel((x,y));g=rgb[1];wet=y>350 and y<510 and vv[0]<.37
 if y<505:tag='dark_print' if g<125 else 'mid_print' if g<180 else 'wetted_stock' if wet else 'clean_stock'
 elif y>520:tag='back_unprinted'
 else:continue
 if x<45 or x>970:continue
 n=normal.getpixel((x,y));roughv=rough.getpixel((x,y))
 pool.setdefault(tag,[]).append((int(x),int(y),{'label':tag,'center_m':list(vs[list(inds)].mean(0)),'source_RGB_xy':[x,y],'source_rgb8':list(rgb),'normal_rgb8':list(n),'roughness8':roughv}))
rows=[]
for name,count in [('dark_print',6),('mid_print',2),('wetted_stock',3),('clean_stock',2),('back_unprinted',3)]:
 bucket=sorted(pool[name]);sel=np.linspace(.11,.88,count)
 for a in sel:rows.append(bucket[int(a*(len(bucket)-1))][2])
with tempfile.TemporaryDirectory(prefix='transfer-channels-') as TD:
 t=Path(TD);proj=t/'host';dest=proj/'imported/ticket';dest.mkdir(parents=True)
 for q in ('meshes','textures','materials'):shutil.copytree(P/q,dest/q)
 for f in P.glob('*.tscn'):shutil.copy(f,dest/f.name)
 config=(P/'project.godot').read_text().replace('res://F-PAPER','res://imported/ticket/F-PAPER');(proj/'project.godot').write_text(config);points=t/'points.json';points.write_text(json.dumps(rows))
 env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(t/'config'),XDG_CACHE_HOME=str(t/'cache'),XDG_DATA_HOME=str(t/'data'))
 for c in [['godot','--headless','--editor','--path',str(proj),'--import'],['godot','--headless','--path',str(proj),'--script',str(D/'author/channel_readback.gd'),'--',str(points),str(out/'native-registered-texels.json')]]:
  r=subprocess.run(c,capture_output=True,env=env,text=True,timeout=100);print(r.stdout[-400:],r.stderr[-1200:]);assert r.returncode==0 and 'ERROR:' not in r.stderr
