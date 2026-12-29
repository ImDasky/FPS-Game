"""Independent real written OBJ position/ray projection, actual positive versus smooth geometry control.
Native will compare same frozen, registered sample coordinates against actual imported mesh, not procedural height formula.
"""
from pathlib import Path
import numpy as np,json
p=Path(__file__).resolve().parents[1]
def read(f):
 v=[];faces=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):v.append([float(i)*1000 for i in l.split()[1:]])
  elif l.startswith('f '):faces.append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 return np.array(v)[np.array(faces)]
def make_projector(V):
 a,b,c=np.moveaxis(V,1,0);A=a[:,[0,2]];U=b[:,[0,2]]-A;W=c[:,[0,2]]-A;den=U[:,0]*W[:,1]-U[:,1]*W[:,0];valid=abs(den)>1e-9;den=np.where(valid,den,1)
 def get(xz):
  q=np.array(xz)-A;u=(q[:,0]*W[:,1]-q[:,1]*W[:,0])/den;v=(U[:,0]*q[:,1]-U[:,1]*q[:,0])/den
  I=valid&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
  if not I.any():return None
  y=a[:,1]+u*(b[:,1]-a[:,1])+v*(c[:,1]-a[:,1]);y=y[I];return [float(y.min()),float(y.max())]
 return get
coords=[]
for x in [-180,-155,-130,-100,-70,-40,0,30,60,90,115]:
 for z in [-110,-85,-60,-35,-10,15,40,65,90,110]:coords.append(('body_fold',[x+.173,z+.137]))
for x in [-226,-224.4,-222,-219]:
 for z in [-58,-33,-8,17,42]:coords.append(('base_sealed_lip',[x+.087,z+.12]))
for x in [178,199,211,221,233,240]:
 for z in [12,22,32,42,52]:coords.append(('closed_twist',[x+.173,z+.137]))
res={}
for k in ['Near','Far']:
 A=make_projector(read(p/'production/meshes'/f'SM_URB_Brindle_{k}.obj'));C=make_projector(read(p/'proof/controls'/f'SM_URB_Brindle_Smooth{k}.obj'))
 rows=[];support=[]
 for slot,pt in coords:
  a=A(pt);c=C(pt)
  if a is None and c is None:continue
  rows.append({'kind':slot,'xz_mm':pt,'actual_y_minmax_mm':a,'smooth_control_y_minmax_mm':c,'actual_minus_control_top_mm':a[1]-c[1]if a and c else None})
 # Noncollinear actual physical grade support points across the broad collapsed body.
 for xy in [[-125.2,-30.4],[-80.3,45.1],[15.8,-30.1],[65.6,26.9],[-190.2,-8.1]]:
  a=A(xy);assert a and abs(a[0])<.035,(k,xy,a);support.append({'xz_mm':xy,'y_mm':a[0]})
 folds=[r['actual_minus_control_top_mm']for r in rows if r['kind']=='body_fold'and r['actual_minus_control_top_mm'] is not None]
 seams=[r['actual_minus_control_top_mm']for r in rows if r['kind']=='base_sealed_lip'and r['actual_minus_control_top_mm'] is not None]
 twist=[r for r in rows if r['kind']=='closed_twist'and ((r['actual_minus_control_top_mm'] is not None and abs(r['actual_minus_control_top_mm'])>2)or (r['actual_y_minmax_mm'] is None)!=(r['smooth_control_y_minmax_mm'] is None))]
 assert sum(abs(f)>2 for f in folds)>=10 and min(folds)<-2 and max(folds)>2
 assert max(seams)>1.1 and len(twist)>=3
 res[k]={'stations':rows,'supports':support,'body_fold_top_mm_range':[min(folds),max(folds)],'body_abs_delta_gt_2mm_count':int(sum(abs(f)>2 for f in folds)),'actual_seal_ridge_top_delta_mm_max':max(seams),'closed_twist_different_profile_stations':len(twist)}
 print(k,len(rows),res[k]['body_fold_top_mm_range'],res[k]['body_abs_delta_gt_2mm_count'],max(seams),len(twist))
(p/'proof/actual-source-probes.json').write_text(json.dumps({'scope':'Actual saved positive/control mesh triangle analytic vertical projections in mm; not authored formula. Actual native test will measure same registered rays. Controls have original broad volume and no macro folds/twist/seam ridge.','tiers':res},indent=2)+'\n')
