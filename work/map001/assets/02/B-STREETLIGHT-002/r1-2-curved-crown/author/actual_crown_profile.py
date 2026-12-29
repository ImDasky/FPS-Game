"""Inspect actual old/new exported lathe ring positions. Original control-point and unaffected mesh proof; no shader-based claims."""
import numpy as np,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];old=R.parent/'larkwell-r11';D='production/Map001/Props/B-STREETLIGHT-002/meshes'
def groups(path):
 out={};vs=[];name=''
 for line in path.read_text().splitlines():
  if line.startswith('o '):name=line[2:];out[name]=([],[],len(vs))
  elif line.startswith('v '):
   p=tuple(map(float,line.split()[1:]));vs.append(p);out[name][0].append(p)
  elif line.startswith('f '):out[name][1].append(tuple(int(w.split('/')[0])-1-out[name][2]for w in line.split()[1:]))
 return {k:(v,f)for k,(v,f,_)in out.items()}
def curve(obj):
 pts=obj[0]
 start=next(i for i,(x,y,z) in enumerate(pts) if abs(x)<1e-7 and abs(y-.868)<1e-7 and abs(z-.133)<1e-7)
 a=np.array([[z,y] for x,y,z in pts[start:]if abs(x)<1e-7 and (z>1e-7 or abs(y-.964)<1e-7)])
 assert np.all(np.diff(a[:,0])<0) and np.all(np.diff(a[:,1])>0)
 ang=np.degrees(np.arctan2(np.diff(a[:,1]),-np.diff(a[:,0])));turn=np.abs(np.diff(ang))
 return a,turn
A=old/D;B=R/D
ga=groups(A/'SM_Larkwell_cast_Near.obj');gb=groups(B/'SM_Larkwell_cast_Near.obj');name='Shaped_Hollow_Underside_Canopy'
pa,ta=curve(ga[name]);pb,tb=curve(gb[name])
assert all(ga[n]==gb[n] for n in ga if n!=name)
errors=[float(np.linalg.norm(pb-q,axis=1).min())for q in pa];assert max(errors)<1e-7
other=[]
for p in sorted(B.glob('*.obj')):
 if p.name=='SM_Larkwell_cast_Near.obj':continue
 assert p.read_bytes()==(A/p.name).read_bytes();other.append(p.name)
out={'scope':'Direct actual exported OBJ crown ring vertices and angular changes; all original crown control points present, all other objects and seven other mesh-role files unchanged. No cosmetic surface normal substitute.','old_profile_points':len(pa),'new_profile_points':len(pb),'old_max_adjacent_profile_turn_deg':float(ta.max()),'new_max_adjacent_profile_turn_deg':float(tb.max()),'original_control_points_max_error_m':max(errors),'other_same_role_components_unchanged':[k for k in ga if k!=name],'other_mesh_role_files_byte_identical':other,'old_crown_tris':len(ga[name][1]),'new_crown_tris':len(gb[name][1])}
assert out['new_max_adjacent_profile_turn_deg']<out['old_max_adjacent_profile_turn_deg']
(R/'proof/actual-crown-curvature.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
