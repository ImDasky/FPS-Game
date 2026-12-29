"""Verify actual existing Wicklow near mesh source body and real wall-face samples for Alden assembled visual test; no original wall alteration."""
from pathlib import Path
import hashlib,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();host=Path(sys.argv[sys.argv.index('--')+2]).resolve();tree=R.parents[1]/'tree-fdad222-lane-01.json'
rows=json.loads(tree.read_text());paths={Path(a['path']).name:a for a in rows if '/A-WALL-008/r1.4-assembled/native/'in a['path'] and a['path'].endswith('.obj')}
target=['SM_URB_WicklowSplayedOpeningShell_008.obj','SM_URB_WicklowRakedHeadstoneCourse_008.obj','SM_URB_WicklowSegmentedStoneDoorReveals_008.obj']
folder=host/'assets/map001/architecture/A-WALL-008';m=[]
for n in target:
 f=folder/n;b=f.read_bytes();git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert git==paths[n]['sha'] and len(b)==paths[n]['size'];m.append({'filename':n,'repository_path':paths[n]['path'],'git_blob':git,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
def body(path):
 v=[];fs=[]
 for l in path.read_text().splitlines():
  if l.startswith('v '):v.append(Vector(tuple(map(float,l.split()[1:]))))
  elif l.startswith('f '):
   f=tuple(int(s.split('/')[0])-1 for s in l.split()[1:])
   assert len(f)==3;fs.append(f)
 return BVHTree.FromPolygons(v,fs,all_triangles=True)
s=body(folder/target[0]);samples=[]
for a in (-.73,.73):
 for x in (-.022,.022):
  for y in (-.31,-.11):
   ox=2+a+x;oy=2.9+y;hit,normal,index,t=s.ray_cast(Vector((ox,oy,.6)),Vector((0,0,-1)),.6)
   assert hit is not None
   samples.append({'x':ox,'y':oy,'actual_visual_shell_z':float(hit.z),'mount_plane_z':.25,'visual_wall_to_pad_signed_difference_m':float(.25-hit.z)})
mat_tree=json.loads((R.parents[1]/'tree-fdad222-lane-03.json').read_text());byname={Path(a['path']).name:a for a in mat_tree if ('/K-PLASTER-001/production/'in a['path']or '/K-STONE-001/production/'in a['path'])}
materials=[]
for fam in ['Plaster_Painted','Stone_Plinth']:
 names=['MAT_URB_'+fam+'_001.tres']+['TEX_URB_'+fam+'_001_'+x+'.png'for x in ['BaseColor','NormalGL','Roughness','AO']]
 for n in names:
  f=host/n if n.endswith('.tres')else host/'textures'/n;b=f.read_bytes();git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert git==byname[n]['sha'];materials.append({'filename':n,'repository_path':byname[n]['path'],'git_blob':git,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
out={'scope':'Actual original selected Wicklow Near shell/stone head/door reveal meshes and original exact registered material input bodies, no fake full wall scene. Physical mount checked directly on actual exported Near visual shell triangles, independent of native collision fixture.','mesh_bodies':m,'material_bodies':materials,'actual_visual_pad_samples':samples,'maximum_absolute_mount_plane_difference_m':max(abs(a['visual_wall_to_pad_signed_difference_m'])for a in samples)}
(R/'proof/actual-wicklow-visual-receiver.json').write_text(json.dumps(out,indent=2)+'\n');print('actual visual pad plane sample gap max m',out['maximum_absolute_mount_plane_difference_m'],'samples',samples,flush=True)
