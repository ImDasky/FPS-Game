"""Choose non-mark-heavy unmodified existing donor UV patches, avoiding duplicate neighboring visible source regions.
This quantitative colored-region occupancy test is NOT optical art review. The original texture remains byte-identical."""
from pathlib import Path
import numpy as np,math,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter
R=Path(__file__).resolve().parents[1];reg=json.loads((R/'registered-stock.json').read_text());q=reg['TEX_URB_Stone_Plinth_001_BaseColor.png'];p=R/'production'/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
a=np.asarray(Image.open(p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS),float)/255.;rr,g,b=a.transpose(2,0,1);den=np.maximum(rr,g)+1e-6
# Isolate unusual strongly yellow/green marks; quantification does not infer biological identity.
mark=((np.minimum(rr,g)-b)/den>.30)&(abs(rr-g)<.09)&(a.max(2)>.25)
sm=gaussian_filter(mark.astype(float),2.0,mode='wrap')
PI=math.pi;N=10;PITCH=.86
defs=[dict(y0=.054,y1=.208,ri=.350,ro=.512,phase=0.,gap=.0058),dict(y0=.216,y1=.370,ri=.350,ro=.512,phase=.5,gap=.0063),dict(y0=.377,y1=.459,ri=.313,ro=.539,phase=.25,gap=.0055)]
def edge(i,c):return 2*PI/N*(i+c['phase'])+.012*math.sin(i*2*PI/N*3+c['phase']*2)
def coords(c,i,off,high=True):
 a=edge(i,c)+c['gap']/(2*c['ro']);b=edge(i+1,c)-c['gap']/(2*c['ro'])
 u=np.linspace(a*.5/PITCH+off[0],b*.5/PITCH+off[0],42 if high else 35)
 sy=np.linspace(c['y0']/PITCH+off[1],c['y1']/PITCH+off[1],24 if high else 20)
 ty=np.linspace(c['ri']/PITCH+off[1]+.41,c['ro']/PITCH+off[1]+.41,24 if high else 20)
 return u,sy,ty
def info(c,i,off):
 u,v,t=coords(c,i,off)
 jj=lambda x:np.floor((1-x)%1*512).astype(int)
 ii=lambda x:np.floor(x%1*512).astype(int)
 outer=sm[np.ix_(jj(v),ii(u))];top=sm[np.ix_(jj(t),ii(u))]
 uv,vv,_=coords(c,i,off,False);gset=set((np.floor(uv%1*64).astype(int)[None,:]+64*np.floor(vv%1*64).astype(int)[:,None]).reshape(-1).tolist())
 return (float(outer.mean()),float(top.mean()),float(max(outer.max(),top.max())),gset)
def overlap(a,b):return len(a&b)/max(1,min(len(a),len(b)))
out=[];selected={};before=[]
# Continuous source map coordinates; no texture edit; candidate offset grid chosen for each actual angular and vertical domain.
cands=[(u/20.,v/20.)for u in range(20)for v in range(20)]
for ci,c in enumerate(defs):
 for i in range(N):
  old=((.173*i+.113*ci)%1,(.271*i+.219*ci)%1)
  prev=[]
  if i>0:prev.append(selected[(ci,i-1)][3])
  if i==N-1:prev.append(selected[(ci,0)][3])
  if ci>0:
   prev.extend(selected[(ci-1,k%N)][3]for k in (i-1,i,i+1))
  opts=[]
  for u,v in cands:
   stats=info(c,i,(u,v));cost=1100*(stats[0]+stats[1]*.60)+.25*stats[2]+sum(overlap(stats[3],x)*.85 for x in prev)
   # Equal candidates resolved via stable offset-distance preference rather than a random source edit.
   cost+=.001*(abs(u-old[0])+abs(v-old[1]))
   opts.append((cost,u,v,stats))
  j,u,v,s=min(opts,key=lambda x:x[0]);ob=info(c,i,old);selected[(ci,i)]=s;before.append(ob)
  out.append({'course':ci,'block':i,'old_offset':old,'new_offset':[u,v],'r1_outer_mark_score':ob[0],'r1_top_mark_score':ob[1],'r2_outer_mark_score':s[0],'r2_top_mark_score':s[1],'r2_neighbor_region_overlaps':[overlap(s[3],x)for x in prev]})
r1=sum(q['r1_outer_mark_score']+.6*q['r1_top_mark_score'] for q in out);r2=sum(q['r2_outer_mark_score']+.6*q['r2_top_mark_score'] for q in out)
assert r2<r1*.40,(r1,r2)
d={'scope':'Actual exact existing 512-sampled photographic BaseColor source for strongly saturated yellow/green rare mark occupancy; source texture unchanged. UV offset changes per block, height UV uses same offsets. Numerical region avoidance is not a visual proof of eliminated repetition.','source_sha256':q['sha256'],'r1_weighted_marker_occupancy':r1,'r2_weighted_marker_occupancy':r2,'relative_reduction':1-r2/max(r1,1e-12),'rows':out}
(R/'proof/uv-source-region-selection.json').write_text(json.dumps(d,indent=2)+'\n')
print('ROOKERY_UV_SOURCE',r1,r2,'reduction',d['relative_reduction'],'max neighbor share',max((max(q['r2_neighbor_region_overlaps'],default=0)for q in out)))
