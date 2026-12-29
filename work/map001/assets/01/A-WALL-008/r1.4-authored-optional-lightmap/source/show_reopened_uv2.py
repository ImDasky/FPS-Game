"""Human-inspectable atlas evidence of the two actually reopened Godot resources. Geometry/UV diagram
only; it is NOT a photograph, a new surface texture, or a baked-lighting/frame-time result."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys,collections,json
a,out=map(Path,sys.argv[1:]);canvas=Image.new('RGB',(1140,526),(236,236,230));d=ImageDraw.Draw(canvas);face=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
d.text((29,18),'Wicklow Court  /  secondary lightmap coordinates',fill=(31,41,41),font=bold);d.text((30,51),'Reopened Godot 4.8 resources. These are editable-source charts, not a light bake or a beauty render.',fill=(62,71,73),font=small)
colours=[(103,145,153),(190,132,99),(141,159,120),(148,143,167),(183,162,119),(108,152,148)];ev={}
for r,(nm,w,h,N,text) in enumerate([('RakedHeadstoneCourse',512,256,22452,'Three individually cut head stones'),('SegmentedStoneDoorReveals',512,384,8808,'Two jambs, six separate ashlar units')]):
 uv=np.fromfile(a/(nm+'.uv2'),'<f4').reshape(-1,2)*[w,h];idx=np.fromfile(a/(nm+'.ids'),'<i4').reshape(-1,3);assert len(idx)==N
 # Identify each actual connected chart by shared exact emitted UV coordinates, independent of the intended grid.
 coords,ib=np.unique(uv,axis=0,return_inverse=True);fi=ib[idx];parent=np.arange(len(coords));size=np.ones(len(coords))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return int(x)
 def union(x,y):
  x,y=find(x),find(y)
  if x==y:return
  if size[x]<size[y]:x,y=y,x
  parent[y]=x;size[x]+=size[y]
 for t in fi:
  union(t[0],t[1]);union(t[1],t[2])
 ids=np.array([find(t[0]) for t in fi]);comps=list(np.unique(ids));expected=9 if r==0 else 18;assert len(comps)==expected,(len(comps),expected);ev[nm]={'connected_positive_area_islands':len(comps),'faces':N}
 im=Image.new('RGB',(w*2,h*2),(43,49,48));dr=ImageDraw.Draw(im);pts=np.rint(uv*2).astype(int)
 for cid in comps:
  subset=np.where(ids==cid)[0];cent=uv[idx[subset].ravel()].mean(0);colour=colours[min(5,int(cent[0]/166)+(3 if r==1 and cent[1]>192 else 0))]
  for t in idx[subset]:
   pp=[tuple(p) for p in pts[t]];dr.polygon(pp,fill=colour,outline=tuple(int(k*.74) for k in colour))
 x=30 if r==0 else 594;im=im.resize((w,h),Image.Resampling.LANCZOS);d.text((x,82),text,font=face,fill=(30,43,43));d.text((x,107),f'{N:,} source triangles  ·  {len(comps)} non-overlapping islands  ·  {w} × {h} px',font=small,fill=(61,75,77));canvas.paste(im,(x,133))
out.parent.mkdir(parents=True,exist_ok=True);canvas.save(out);out.with_suffix('.json').write_text(json.dumps({'scope':'Actual secondary-UV debug from reread authored native meshes, no frame or lighting claim.','observed':ev},indent=2)+'\n')
