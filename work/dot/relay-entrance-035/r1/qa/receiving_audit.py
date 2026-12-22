"""Read-only independent native Blender checks for a matched source-built Relay pair.
CLI: blender -b --disable-autoexec -P receiving_audit.py -- STOCK.blend CANDIDATE.blend ARCHIVED-proof.json
Only RAM is modified. The saved packed files are not overwritten.
"""
from pathlib import Path
import bpy, hashlib, struct, sys, json
from mathutils import Vector
from collections import Counter
args=sys.argv[sys.argv.index('--')+1:]
assert len(args)==3
proof=Path(args[2]).read_bytes()
assert hashlib.sha256(proof).hexdigest()=='a28068605142ef16d4b054386ae13d32a941f6cd3ac41b995cc0e29df57b8bc0'
expected=json.loads(proof)['placement']
def read(file):
 p=Path(file);hsh=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
 bpy.ops.wm.open_mainfile(filepath=str(p))
 s=bpy.context.scene;assert s.name=='Relay • Contact' and len(bpy.data.scenes)==1
 nonpacked=[i.name for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE' and not i.packed_file];assert not nonpacked and not bpy.data.libraries
 panel=bpy.data.objects['05 / Tie-hole concrete.001']
 screen=s.objects['Relay / Low screen'];u0=screen.location.x
 cases={};routes={}
 def ray(a,b,extra=0.,places=4):
  a,b=Vector(a),Vector(b);d=b-a
  hit,p,n,fi,o,mat=s.ray_cast(bpy.context.evaluated_depsgraph_get(),a,d.normalized(),distance=d.length+extra)
  return [o.name,[round(float(z),places) for z in p]] if hit else None
 for name,dx in [('right',1.47),('left',-1.47),('obstruction',0)]:
  screen.location.x=dx;bpy.context.view_layer.update()
  allr=[]
  for x in (-.6,-.4,-.2,0,.2,.4,.6):
   for z in (.15,.48,.85,1.02,1.63,1.95):
    lo=(x,-9,z);hi=(x,3.1,z)
    allr += [ray(lo,hi),ray(hi,lo)]
  sv={str(x):[ray((x,-6.4,z),(0,.7,z)) for z in (1.02,1.63)] for x in (-1.46,1.46)}
  cases[name]={'tested':len(allr),'blocked':sum(r is not None for r in allr),'first':next((r for r in allr if r is not None),None),'views':sv}
  routes[name]=allr
 screen.location.x=u0;bpy.context.view_layer.update()
 views={};grids={}
 for name,eye in [('archived_Detail',(.624,-1.783,1.48)),('Entry',(-.49,-8.42,1.63)),('positive_right',(3.20,-1.30,1.55))]:
  readings=[ray(eye,(x,-.1115,z),.12,6) for z in (1.112,1.13,1.16,1.18,1.20,1.23,1.248) for x in (2.705,2.713,2.721,2.728)]
  grids[name]=readings;views[name]={'first_hits':dict(Counter(r[0] if r else 'miss' for r in readings)),'host_hits':sum(r is not None and r[0]==panel.name for r in readings)}
 return {'sha256':hsh,'cases':cases,'routes':routes,'views':views,'grids':grids,'scene_objects':len(s.objects),'packed_file_images':len([i for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE']),'external_libraries':len(bpy.data.libraries),'screen_restored':u0}
b=read(args[0]);c=read(args[1])
audit={'blender':bpy.app.version_string,'core_handoff':'pinned private main be942a2dde57232413cd92770fc3d3f1032d11c0, source-rebuilt receiver NOT byte-identical archived LFS','verified_archived_proof_sha256':hashlib.sha256(proof).hexdigest(),'archived_relay_sha256':'743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526','control':{k:b[k] for k in ('sha256','scene_objects','packed_file_images','external_libraries','views')},'candidate':{k:c[k] for k in ('sha256','scene_objects','packed_file_images','external_libraries','views')},'placement':c['cases'],'all_252_results_equal':b['routes']==c['routes'],'base_agrees_archived_summary':b['cases']==expected,'candidate_agrees_archived_summary':c['cases']==expected,'visibility':{}}
for k in b['grids']:
 vals0=b['grids'][k];vals1=c['grids'][k];ds=[1000*(Vector(x[1])-Vector(y[1])).length for x,y in zip(vals0,vals1) if x and y]
 audit['visibility'][k]={'matched_rays':len(ds),'host_identity_changed':sum(x[0]!=y[0] for x,y in zip(vals0,vals1) if x and y),'surface_motion_above_0_05mm':sum(d>.05 for d in ds),'max_change_mm':round(max(ds),4)}
print('RECEIVER_QA',json.dumps(audit,sort_keys=True))
assert b['cases']==c['cases']==expected and b['routes']==c['routes']
assert audit['visibility']['archived_Detail']['max_change_mm']<.005 and c['views']['archived_Detail']['host_hits']==0
assert audit['visibility']['positive_right']['surface_motion_above_0_05mm']>2 and c['views']['positive_right']['host_hits']==28
assert b['sha256']!=audit['archived_relay_sha256'] and b['sha256']!=c['sha256']
print('Independent reopened receiver gate PASS; geometry placement only. No LFS equivalence, runtime or human acceptance.')
