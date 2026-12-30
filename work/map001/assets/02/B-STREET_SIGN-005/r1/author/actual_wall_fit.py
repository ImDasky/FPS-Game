"""Direct original selected near Wicklow wall triangle contact, not native wall GPU rendering or engineering."""
from pathlib import Path
import sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();H=Path(sys.argv[sys.argv.index('--')+2]).resolve();reg=json.loads((R/'proof/registered-wall-visual-stock.json').read_text());loc=H/'assets/map001/architecture/A-WALL-008'
for q in reg['mesh_bodies']:
 p=loc/q['filename'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob']
for q in reg['material_bodies']:
 p=H/q['filename']if q['filename'].endswith('.tres')else H/'textures'/q['filename'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob']
p=loc/reg['mesh_bodies'][0]['filename'];v=[];f=[]
for l in p.read_text().splitlines():
 if l.startswith('v '):v.append(Vector(tuple(map(float,l.split()[1:]))))
 elif l.startswith('f '):f.append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
b=BVHTree.FromPolygons(v,f,all_triangles=True);rows=[]
for x0 in (0.,):
 for dx in (-.030,-.015,.015,.030):
  for y in (-.11,-.04,.04,.11):
   x=2+x0+dx;yy=2.70+y
   hit,n,i,t=b.ray_cast(Vector((x,yy,.6)),Vector((0,0,-1)),.6)
   assert hit is not None
   rows.append({'world_x':x,'world_y':yy,'actual_wall_triangle_z':float(hit.z),'pad_plane_z':.25,'signed_pad_to_actual_wall_m':float(.25-hit.z)})
out={'scope':'Original selected Wicklow Near visual wall actual mesh triangles sampled at one actual full-width rear contact pad. Center (2,2.70,.25) in metres. No wall source alteration or complete original wall GPU claim.','samples':rows,'maximum_absolute_plane_difference_m':max(abs(q['signed_pad_to_actual_wall_m'])for q in rows),'deliberately_shifted_40mm_min_actual_visual_gap_m':min(.04+q['signed_pad_to_actual_wall_m']for q in rows)}
(R/'proof/actual-wall-visual-seat.json').write_text(json.dumps(out,indent=2)+'\n');print('HAVENCROSS_WALL',len(rows),out['maximum_absolute_plane_difference_m'],out['deliberately_shifted_40mm_min_actual_visual_gap_m'],flush=True)
