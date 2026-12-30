# Independent CPU metric shape occupancy audit, not actual GPU or generated preview.
import numpy as np, scipy.ndimage as ndi, json, hashlib, re
from pathlib import Path
d=Path(__file__).resolve().parent
host=d.parents[4]
# Actual source policy and source shape numeric anchors. This independent Boolean contour
# evaluation avoids reusing signed feather functions in the rendering source.
pre=json.loads((d/'predeclared-symbol-family-gates.json').read_text())
new=host/'work/map001/assets/03/shared-road-paint-symbol-family-draft01/SH_URB_RoadPaintSymbolFamily_Draft01.gdshader'
old=host/'work/map001/assets/03/shared-road-paint-draft02/SH_URB_RoadPaintBoundReceiver_Draft02.gdshader'
s=new.read_text(); o=old.read_text()
check=[]
def gate(n,p,f=None):check.append(dict(check=n,passed=bool(p),fact=f))
gate('original vertex/anchor and prior crossing/arrow helpers unchanged bytes',s.split('void vertex(){')[1].split('float parking_corner_signed')[0]==o.split('void vertex(){')[1].split('void fragment(){')[0])
gate('same painted coating roughness/AO/normal fragment mix exact',s.split('    float mask=')[1]==o.split('    float mask=')[1])
gate('same canonical binder actual referenced',all('shared-road-paint-draft02/DraftRoadReceiverLocalBind.gd' in p.read_text() for p in host.glob('work/map001/assets/03/L-ROAD_MARKING-00[345]/draft01-symbol-family/native/*.tscn')))
# Independent analytic shape source geometry with Boolean rectangles/rings, and projected
# capsule occupancy from drawing dimensions frozen in predeclared record and actual shader.
def rect(x,y,x0,x1,y0,y1):return (x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)
def shape(x,y,kind):
 if kind==2:
  a=abs(x)
  return rect(a,y,.905,.995,-.85,-.36)|rect(a,y,.615,.995,-.85,-.76)
 if kind==3:
  outer=rect(x,y,-.92,.92,-.66,.66);inner=rect(x,y,-.84,.84,-.58,.58)
  lines=np.zeros(np.broadcast(x,y).shape,dtype=bool)
  for c in [-.9,-.45,0,.45,.9]:lines|=abs(x-y-c)<=.035*np.sqrt(2)
  return outer&(~inner|lines)
 # vector drawing: circles vs original authored independent edge strokes
 a=(np.hypot(x+.48,y+.18)>=.208)&(np.hypot(x+.48,y+.18)<=.272)
 b=(np.hypot(x-.48,y+.18)>=.208)&(np.hypot(x-.48,y+.18)<=.272)
 verts=[(-.48,-.18),(-.02,-.18),(-.18,.23),(.29,.21),(.48,-.18),(.24,.39),(.38,.39),(-.27,.27),(-.09,.27),(-.18,.27)]
 pairs=[(0,1),(0,2),(2,1),(2,3),(1,3),(3,4),(3,5),(5,6),(7,8),(2,9)]
 z=a|b
 for i,j in pairs:
  ax,ay=verts[i];bx,by=verts[j];dx=bx-ax;dy=by-ay
  tm=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1)
  z|=(x-ax-tm*dx)**2+(y-ay-tm*dy)**2<=.024**2
 return z
# Exact source anchors independently checked against actual source file, not just source metadata.
anchors=['vec2(0.95,-0.605),vec2(0.045,0.245)','vec2(0.805,-0.805),vec2(0.19,0.045)','vec2(0.92,0.66)','vec2(0.84,0.58)','stripe=d*0.7071067811865476-0.035','vec2(-0.48,-0.18), front=vec2(0.48,-0.18)','vec2(-0.02,-0.18), saddle=vec2(-0.18,0.23), stem=vec2(0.29,0.21)','abs(length(p-rear)-0.24),abs(length(p-front)-0.24))-0.032']
gate('frozen independently evaluated shape dimensions present actual shader',all(a in s for a in anchors),anchors)
p=np.arange(-1.25+.001,1.25,.002);x,y=np.meshgrid(p,p)
masks={};obs={}
for name,k in [('parking',2),('hatch',3),('cycle',4)]:
 m=shape(x,y,k);masks[name]=m
 g=pre['shape_gates'][name]
 area=float(m.sum())*.002**2; comp=int(ndi.label(m)[1])
 pos=[bool(shape(a,b,k)) for a,b in g['positive']];neg=[bool(shape(a,b,k)) for a,b in g['negative']]
 gate(name+' actual source contour metric area range',g['area_m2'][0]<=area<=g['area_m2'][1],area)
 gate(name+' distinct connected-component expectation',comp==g['components'],comp)
 gate(name+' positive/negative role samples',all(pos) and not any(neg),[pos,neg])
 ys,xs=np.nonzero(m)
 obs[name]={'samples':int(m.size),'ink_samples':int(m.sum()),'area_m2':area,'components':comp,'bounds_m':[float(p[xs.min()]),float(p[ys.min()]),float(p[xs.max()]),float(p[ys.max()])]}
for a,b in [('parking','hatch'),('parking','cycle'),('hatch','cycle')]:
 iou=float((masks[a]&masks[b]).sum())/float((masks[a]|masks[b]).sum())
 gate('distinct shape overlap '+a+' vs '+b,iou<pre['pairwise_max_IoU'],iou)
result={'scope':'Independent Boolean metric source geometry, 2mm lattice and role probes; no native GPU/visual/approval','shader_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'observations':obs,'checks':check,'passed_count':sum(i['passed'] for i in check),'total':len(check)}
out=d/'actual-independent-symbol-math.json';out.write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL SYMBOL SOURCE MATH',result['passed_count'],'/',result['total'],obs)
for c in check:
 if not c['passed']:print('FAIL',c)
raise SystemExit(0 if result['passed_count']==result['total'] else 1)
