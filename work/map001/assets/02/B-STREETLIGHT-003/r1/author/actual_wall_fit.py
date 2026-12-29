"""Original prior wall mesh direct ray samples at actual wall plate footprint. No visual wall asset copy."""
from pathlib import Path
import sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();H=Path(sys.argv[sys.argv.index('--')+2]).resolve()
rows=json.loads((R/'proof/registered-wall-visual-stock.json').read_text());loc=H/'assets/map001/architecture/A-WALL-008'
for q in rows['mesh_bodies']:
 p=loc/q['filename'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob']
for q in rows['material_bodies']:
 p=H/q['filename']if q['filename'].endswith('.tres')else H/'textures'/q['filename'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob']
p=loc/rows['mesh_bodies'][0]['filename'];vs=[];fs=[]
for l in p.read_text().splitlines():
 if l.startswith('v '):vs.append(Vector(tuple(map(float,l.split()[1:]))))
 elif l.startswith('f '):fs.append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
s=BVHTree.FromPolygons(vs,fs,all_triangles=True);samples=[]
for x in (-.05,-.021,.019,.052):
 for y in (-.079,-.027,.026,.078):
  hit,normal,idx,t=s.ray_cast(Vector((2+x,2.69+y,.60)),Vector((0,0,-1)),.60);assert hit is not None
  samples.append({'x':2+x,'y':2.69+y,'actual_registered_visual_wall_z':float(hit.z),'native_mount_plane_z':.25,'signed_visual_wall_to_pad_difference_m':float(.25-hit.z)})
out={'scope':'Exact selected original registered previous wall source bodies, independent triangle ray witness on actual Near shell, local native fixture placed at x2,y2.69,z.25. Actual receiver visual fit only, not real bracket engineering or complete original wall native rendering.','samples':samples,'max_abs_gap_or_overlap_m':max(abs(q['signed_visual_wall_to_pad_difference_m'])for q in samples),'relocated_plus40mm_control_min_visual_gap_m':min(.04+q['signed_visual_wall_to_pad_difference_m']for q in samples)}
(R/'proof/actual-wall-visual-fit.json').write_text(json.dumps(out,indent=2)+'\n');print('ACTUAL_WALL_VISUAL',len(samples),'max absolute gap/overlap',out['max_abs_gap_or_overlap_m'],'m; shifted negative min gap',out['relocated_plus40mm_control_min_visual_gap_m'],flush=True)
