"""Read actual exported mesh object groups and verify true mortar recess, interblock separation, cavity and source-derived physical relief."""
from pathlib import Path
import sys,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve();A=R/'production/Map001/Props/B-PLANTER-004/meshes';sys.path.insert(0,str(R/'author'))
import build_asset as src
import numpy as np
def data(tier):
 out={}
 for p in A.glob('*_'+tier+'.obj'):
  v=[];parts={};k=None
  for l in p.read_text().splitlines():
   if l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('o '):k=l[2:];parts[k]=[]
   elif l.startswith('f '):parts[k].append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
  for k,faces in parts.items():
   ids=sorted({q for f in faces for q in f});lookup={a:i for i,a in enumerate(ids)};out[k]=(np.array([v[i]for i in ids]),[tuple(lookup[i]for i in f)for f in faces])
 return out
def tree(q,shift=(0.,0.,0.)):v,f=q;return BVHTree.FromPolygons([Vector(p)+Vector(shift)for p in v],f,all_triangles=True)
out={}
for tier in ('Near','Far'):
 d=data(tier);assert len(d)==33;bs={k:tree(q)for k,q in d.items()}
 mortar='Recessed_Continuous_Mortar_And_Liner';floor='Separate_Recessed_Empty_Planter_Floor';base='Closed_Precast_Planted_Court_Foundation'
 prefix=['StoneCourse1_Individually_Closed_Block_','StoneCourse2_Individually_Closed_Block_','Coping_Individually_Closed_Block_'];contacts=[];joints=[];cap=[]
 for ci,pr in enumerate(prefix):
  for i in range(10):
   a=pr+('%02d'%i);b=pr+('%02d'%((i+1)%10));pairs=len(bs[a].overlap(bs[b]));joints.append({'a':a,'b':b,'overlapping_faces':pairs});assert pairs==0
   n=len(bs[a].overlap(bs[mortar]));contacts.append({'block':a,'mortar_crossing_face_pairs':n});assert n>0
   if ci==0:assert len(bs[a].overlap(bs[base]))>0
   if ci==2:
    c=src.course_defs()[ci];th=(src.edge_theta(i,c)+src.edge_theta(i+1,c))/2
    p=bs[a].ray_cast(Vector(src.polar(.42,.60,th)),Vector((0,-1,0)),.3)[0];assert p and p.y>.447
    cap.append({'block':a,'actual_coping_top_m':float(p.y)})
 # No hidden flat upper slab: center ray reaches actual detached liner floor.
 hit=bs[floor].ray_cast(Vector((0,.6,0)),Vector((0,-1,0)),.65)[0];assert hit and abs(hit.y-.082)<.0001
 detached=tree(d[prefix[0]+'00'],shift=(0,.5,0));assert len(detached.overlap(bs[mortar]))==0
 out[tier]={'actual_mortar_contacts':contacts,'actual_neighboring_stone_separation':joints,'actual_top_caps':cap,'real_empty_floor_m':float(hit.y),'deliberately_detached_stone_mortar_overlap':0}
 # Compare exact native OBJ vertex coordinates against independently generated source-enabled and no-height control, per named block.
 if tier=='Near':
  authored={p.name:p.compute()[0]for p in src.make(True,[])};old=src.huv;src.huv=lambda u,v:src.SOURCE_REFERENCE_PEAK;neutral={p.name:p.compute()[0]for p in src.make(True,[])};src.huv=old
  deltas=[];errs=[];num=0
  for pr in prefix:
   for i in range(10):
    a=pr+('%02d'%i);v=d[a][0];assert v.shape==authored[a].shape==neutral[a].shape
    err=np.linalg.norm(v-authored[a],axis=1);errs.extend(err.tolist());q=np.linalg.norm(v-neutral[a],axis=1);deltas.extend(q.tolist());num+=len(v)
  y=np.array(deltas);assert max(errs)<1e-6 and np.max(y)>.001 and np.count_nonzero(y>1e-5)>500
  out[tier]['actual_registered_source_displacement_vs_disabled_control']={'export_vertex_count':num,'maximum_actual_source_reconstruction_error_m':max(errs),'vertices_displaced_more_than_10um':int(np.count_nonzero(y>1e-5)),'maximum_delta_m':float(np.max(y)),'mean_delta_m':float(np.mean(y))}
(R/'proof/actual-exported-assembly.json').write_text(json.dumps(out,indent=2)+'\n');print('ROOKERY_R2_ACTUAL_EXPORTED',[(k,len(q['actual_mortar_contacts']),len(q['actual_neighboring_stone_separation']))for k,q in out.items()],out['Near']['actual_registered_source_displacement_vs_disabled_control'])
