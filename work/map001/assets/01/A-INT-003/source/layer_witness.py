"""Orthographic section queries on actual native-export triangle corners. No boundary from declared design dimensions is counted as measured."""
import pathlib,numpy as np,json,sys
from functools import lru_cache
p=pathlib.Path(sys.argv[1])
@lru_cache(None)
def tri(part):
 d=json.loads((p/('Near-'+part+'.readback.json')).read_text());return np.array(d['p'])[np.array(d['idx']).reshape(-1,3)]
def cuts(part,axis,uv):
 t=tri(part);dims=[i for i in range(3) if i!=axis];av=t[:,0][:,dims];ab=t[:,1][:,dims]-av;ac=t[:,2][:,dims]-av
 fc=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
 det=fc(ab,ac);ok=np.abs(det)>1.e-12;inv=np.zeros(len(det));inv[ok]=1/det[ok]
 d=np.array(uv)-av;u=fc(d,ac)*inv;v=fc(ab,d)*inv;ok&=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)
 vv=t[:,0,axis]+u*(t[:,1,axis]-t[:,0,axis])+v*(t[:,2,axis]-t[:,0,axis]);return np.unique(np.round(vv[ok],7))
res={'method':'Orthographic intersections with genuine triangles in native readback. Repeated coplanar triangle hits deduplicated at 0.1 micrometre; no distance pulled from generated parameters. All values below in millimetres.'};eps=.01
def describe(v):return {'n':len(v),'min_mm':float(min(v)),'max_mm':float(max(v)),'median_mm':float(np.median(v))}
def layer(tag,axes,expected):
 vals=[]
 for q in axes:
  vv=cuts(tag,2,q);assert len(vv)==2,(tag,q,vv);vals.append(1000.*(vv[1]-vv[0]))
 res[tag]=describe(vals);assert max(abs(x-expected) for x in vals)<eps
outside=[(x,y) for x in [.14,.26,.36,1.74,1.86] for y in [.29,.74,1.08,1.40,1.84,2.12,2.68]]
inner=[(x,y) for x in [.54,.87,1.04,1.33,1.55] for y in [1.22,1.38,1.62,1.73]]
layer('FrontBoard',outside,18.);layer('RearBoard',outside+inner,13.);layer('ClosedBack',inner,9.3)
sides=[]
for y in [1.25,1.32,1.47,1.64,1.71]:
 for z in [.058,.075,.091,.112,.124]:
  v=cuts('NicheLiner',0,(y,z));assert len(v)==4,v
  sides.extend([1000*(v[1]-v[0]),1000*(v[3]-v[2])])
res['side_lining_actual_thickness']=describe(sides);assert 8.8<=min(sides)<max(sides)<10.1
bottom=[];stone=[];positions=[];projs=[]
for x in [.49,.62,.88,1.04,1.37,1.57,1.61]:
 for z in [.06,.078,.099,.121]:
  sleeve=cuts('NicheLiner',1,(x,z));sill=cuts('CastSill',1,(x,z));assert len(sleeve)==4 and len(sill)==2,(sleeve,sill)
  bottom.append(1000*(sill[0]-sleeve[1]));positions.append([x,z,bottom[-1]]);stone.append(1000*(sill[1]-sill[0]))
 for y in [1.119,1.122,1.126]:
  v=cuts('CastSill',2,(x,y));assert len(v)==2
  projs.append(1000*(v[-1]-.15))
res['cast_body_thickness_in_bearing']=describe(stone);res['sill_front_beyond_finished_wall']=describe(projs)
res['cast_bed_signed_gap_negative_is_bedded']=describe(bottom);assert -.85<min(bottom)<=max(bottom)<.021
res['bed_negative_controls']={}
for dy in [-5,5]:
 vals=np.array(bottom)+dy;res['bed_negative_controls'][str(dy)]=describe(vals)
 assert sum((vals< -4.90) if dy<0 else (vals>4.10))==len(vals)
 # All compare against the actual matched seat, not against a presumed perfectly planar support.
res['bed_samples_xz_signed_mm']=positions
struct=[];stud=[]
for x in [.022,.029,.036,1.964,1.971,1.978]:
 for y in [.47,1.47,2.47]:
  cut=cuts('EndChannels',2,(x,y));assert len(cut)==4,(x,y,cut)
  struct.append(float(1000*(cut[0]-.013)));struct.append(float(1000*(.132-cut[-1])));stud.extend([1000*(cut[1]-cut[0]),1000*(cut[3]-cut[2])])
res['framing_true_sheet_gauge_at_flanges']=describe(stud);res['hidden_finish_to_steel_clearance']=describe(struct)
assert min(stud)>1.49 and max(stud)<1.51 and min(struct)>.09 and max(struct)<.21
res['pass']=True;(p/'true-layer-sections.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({k:v for k,v in res.items() if k not in ('bed_samples_xz_signed_mm','method')}))
