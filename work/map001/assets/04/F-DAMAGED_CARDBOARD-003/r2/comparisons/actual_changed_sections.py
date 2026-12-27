"""Measure the true stored, rounded-to-eight-decimal OBJ triangles from both deliveries at 4 bad/healthy locations. Only scoped, clean-backed readout, not a visual grade or a replacement for rendering."""
from pathlib import Path
import numpy as np, json, hashlib
P=Path(__file__).resolve().parents[1];old=P.parent/'Mallow';d={}
def pars(p):
 v=[];f=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append([float(t) for t in l[2:].split()])
  if l.startswith('f '):f.append([int(t.split('/')[0])-1 for t in l[2:].split()])
 v=np.asarray(v);f=np.asarray(f);q=v[f];return q[:,0],q[:,1]-q[:,0],q[:,2]-q[:,0]
def yy(mesh,x,z):
 a,e,h=mesh;det=e[:,0]*h[:,2]-e[:,2]*h[:,0];dx=x-a[:,0];dz=z-a[:,2];dd=np.where(abs(det)>1e-14,det,1);u=(dx*h[:,2]-dz*h[:,0])/dd;v=(e[:,0]*dz-e[:,2]*dx)/dd;valid=(abs(det)>1e-14)&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001);return a[:,1][valid]+e[:,1][valid]*u[valid]+h[:,1][valid]*v[valid]
base=lambda x:float(np.interp(x,[-.205,-.185,-.16,-.140,-.113,-.089,-.065,-.05,.045,.15,.207],[.014,.008,.017,.0175,.021,.006,.0008,0,0,.003,.012]))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for tier in ['Near','Far']:
 parts=[]
 for title,xlo,xhi in [('left_damage',-.152,-.147),('middle_damage',-.133,-.128),('right_damage',-.108,-.103),('untouched_neighbour',-.09,-.083)]:
  read={}
  for label,p in [('old',old),('revised',P)]:
   tri=pars(p/f'production/meshes/{tier}_Core.obj');heights=[]
   for x in np.linspace(xlo,xhi,24):
    q=yy(tri,x,base(x)+.00165-.109);heights.extend(q.tolist())
   assert heights;read[label]={'max_y_mm':max(heights)*1000,'min_y_mm':min(heights)*1000,'span_mm':(max(heights)-min(heights))*1000,'hits':len(heights)}
  parts.append({'name':title,'old_vs_new':read,'crest_change_mm':read['revised']['max_y_mm']-read['old']['max_y_mm']})
 d[tier]=parts
st=[];pold=old/'production';pnew=P/'production'
for q in sorted(pold.rglob('*')):
 if not q.is_file()or q.name.endswith('.b64part'):continue
 r=q.relative_to(pold);oo=sha(q);nn=sha(pnew/r);st.append({'path':str(r),'original':oo,'revised':nn,'same':oo==nn})
out={'scope':'Actual immutable OBJ intersections and production SHA pairs for original damaged edge vs localized geometric revision. Native reimport/render are separate checks, and normal correction should preserve the original physical ear fold.','sweeps':d,'unchanged_files':[x for x in st if x['same']],'modified_files':[x for x in st if not x['same']]};(P/'comparisons/registered-cross-sections.json').write_text(json.dumps(out,indent=2)+'\n');print([(tier,[(s['name'],round(s['crest_change_mm'],3)) for s in d[tier]])for tier in d]);print('changed',[s['path']for s in st if not s['same']])
