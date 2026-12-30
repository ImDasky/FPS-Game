"""Read-only causal source role diagnosis of the 15 actual held measured gates.
No changed threshold, no source/scene/geometry edit, no automatic acceptance."""
from pathlib import Path
import json,sys,hashlib,numpy as np,ast
d,q=map(lambda p:Path(p).resolve(),sys.argv[1:]);j=json.loads((d/'native-geometry-manifest.json').read_text());report=json.loads((q/'evidence/actual-inner-source-contact.json').read_text())
assert report['status']=='HOLD'and len(report['actual_source_failures'])==15
g=q/'tests/prove_actual_inner_source_contacts.py';tree=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['local','get','ray']],type_ignores=[]),str(g),'exec'))
def hits(prefix,p,dd,length):
 out=[]
 for o in j['objects']:
  if 'EyeAcross'not in o['selected_views']or not o['path'].startswith(prefix+'/'):continue
  for m,mat in o['parts']:
   v=np.fromfile(d/(m+'.xyz'),'<f4').reshape(-1,3).astype(float);ix=np.fromfile(d/(m+'.idx'),'<i4').reshape(-1,3);t=np.asarray(o['world'][:3]).T
   t0=local(v@t.T+np.asarray(o['world'][3]));a=ray(t0[ix],p,dd,length)
   if a is not None:
    out.append((np.linalg.norm(a-np.asarray(p)),{"role":o['path'],"native_surface":m,"source_surface_index":j['meshes'][m]['surface'],"actual_source_resource":j['meshes'][m]['resource'],"actual_material":j['materials'][mat]['resource'],"hit_original_room_local":a.tolist()}))
 return min(out,key=lambda a:a[0])[1]if out else None
rows=[]
for x in [1.98,1.99,1.999,2.,2.001,2.01,2.02]:
 outer=hits('ExistingFrontage/Street',[x,.25,.492],[0,-1,0],.42)
 rr=[hits('InnerRoom/'+n,[x,.25,-.222],[0,-1,0],.42)for n in ['Rowan04','Rowan02','Rowan24','Rowan22']]
 rr=[y for y in rr if y is not None];r=max(rr,key=lambda k:k['hit_original_room_local'][1])if rr else None
 rows.append({"actual_original_station_local_x":x,"street_visible_surface":outer,"interior_visible_surface":r})
contacts=[]
for f in report['actual_source_failures']:
 if 'partition'not in f:continue
 n=f['partition'];u,v=f['local_core']
 zoff={'InnerRearA':-4,'InnerRearB':-4,'InnerSideA':0,'InnerSideB':-2}[n]
 def perform(off):
  x,z=(off,zoff-u)if n.startswith('InnerSide')else(u+(2 if n=='InnerRearB'else 0),zoff+off)
  a=hits('InnerRoom/'+n,[x,3.12,z],[0,-1,0],.3);b=hits('InnerRoom/MerrinCeiling',[x,2.85,z],[0,1,0],.38)
  return {"actual_local_partition_thickness_station":off,"actual_wall_source_top":a,"actual_ceiling_source_underside":b,"actual_visible_gap_mm":None if a is None or b is None else (b['hit_original_room_local'][1]-a['hit_original_room_local'][1])*1000}
 contacts.append({"partition":n,"local_u":u,"failed_station":perform(v),"adjacent_original_perimeter_control":perform(.04)})
out={"scope":"Actual source hit role diagnosis only. Original frozen native/source gate failures remain; the existing joint depth and small soffit reveal are not converted to accepted proof.","original_strict_source_receipt_sha256":hashlib.sha256((q/'evidence/actual-inner-source-contact.json').read_bytes()).hexdigest(),"actual_source_joint_profile":rows,"actual_original_ceiling_contact_role_diagnostics":contacts}
(q/'evidence/actual-source-contact-failure-causes.json').write_text(json.dumps(out,indent=2)+'\n')
print('exact joint center roles',rows[3]);print('first ceiling actual role',contacts[0]);print('14 original failed contacts attributed, no acceptance changes')
