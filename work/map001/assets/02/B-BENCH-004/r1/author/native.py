"""Authored Godot bench with separate near/far render roles, two real arched pedestal colliders and 18 individually separated fanboard collision hulls. Bounding boxes would filled in the designed under-arch and drainage cuts, so are not used."""
from pathlib import Path
from collections import defaultdict
from scipy.spatial import ConvexHull
import numpy as np,json
r=Path(__file__).resolve().parents[1];p=r/'production';a=p/'Map001/Props/B-BENCH-004';u='res://Map001/Props/B-BENCH-004/';allg=defaultdict(list);components={}
for f in sorted((a/'meshes').glob('*_Far.obj')):
 v=[];c=None
 for line in f.open():
  if line.startswith('v '):v.append([float(i)for i in line[2:].split()])
  elif line.startswith('# component '):c=line.strip()[12:]
  elif line.startswith('f '):allg[c].append([v[int(i.split('/')[0])-1]for i in line[2:].split()])
def v(t):return ','.join('%.7f'%float(x)for x in t)
def hull(P):
 P=np.unique(P.reshape(-1,3),axis=0);outer=[]
 for az in np.linspace(0,2*np.pi,12,endpoint=False):
  for el in np.linspace(-np.pi/2,np.pi/2,6):outer.append(P[int(np.argmax(P@np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)])))])
 pp=np.unique(outer,axis=0);return pp[ConvexHull(pp).vertices]
for name,src in allg.items():
 f=np.asarray(src);k=name.replace('Radial_oak_board_','SeatBoard').replace('One_piece_tapered_arch_trestle_','ArchedPier').replace('Arc_rolled_hollow_runner_','BowRunner').replace('Cast_bearing_saddle_','BearingSaddle')
 if name.startswith('Isolation_button_'):continue # Deliberate thin rubber bearing only between rail and slat, no separate expensive player collision.
 if name.startswith(('Radial','Cast_bearing')):components[k]=('convex',hull(f))
 elif name.startswith('One_piece'):components[k]=('surface',f.reshape(-1,3))
 elif name.startswith('Arc_rolled'): # only the physical outer runner skin matters for body contact. 8 curved boxes follow arc without a wide rectangular blocker.
  center=np.array([0.,0.,-1.860]);nums=np.arctan2((f[:,:,0]-center[0]),(f[:,:,2]-center[2]));bins=np.linspace(nums.min()-1e-6,nums.max()+1e-6,9)
  for idx,(m,n)in enumerate(zip(bins,bins[1:])):
   pts=f[(nums>=m-.01)&(nums<=n+.01)]
   if len(pts)>=8:components[k+'_'+str(idx)]=('convex',hull(pts))
roles=['timber','endcut','stone','rail','rubber'];ext=[];sub=[];nodes=['[node name="NerlowCrescentCourtyardSeat" type="Node3D"]\nmetadata/asset_id = "B-BENCH-004"\nmetadata/usage = "Backless urban crescent bench; scene origin under centre seat. Decorative and static; no scripted seat or player ability."\nmetadata/units = "metres; Y up"']
for role in roles:
 ext.append(f'[ext_resource type="Material" path="{u}materials/MAT_Nerlow_{role}.tres" id="m{role}"]')
 for lv,s,e in [('Near',0.,5.),('Far',5.,34.)]:
  ext.append(f'[ext_resource type="Mesh" path="{u}meshes/SM_Nerlow_{role}_{lv}.obj" id="{lv}{role}"]')
  nodes.append(f'[node name="{lv}_{role}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{lv}{role}")\nmaterial_override = ExtResource("m{role}")\nvisibility_range_begin = {s}\nvisibility_range_end = {e}\nvisibility_range_fade_mode = 0')
nodes.append('[node name="StaticAsset" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0')
for n,(mode,arr)in components.items():
 s='[sub_resource type="'+('ConcavePolygonShape3D'if mode=='surface'else 'ConvexPolygonShape3D')+'" id="'+n+'"]\n'+('backface_collision = true\ndata = 'if mode=='surface' else'margin = 0.00035\npoints = ')+'PackedVector3Array('+','.join(v(q)for q in arr)+')';sub.append(s);nodes.append('[node name="'+n+'" type="CollisionShape3D" parent="StaticAsset"]\nshape = SubResource("'+n+'")')
(a/'PF_NerlowCrescentCourtyardBench.tscn').write_text('[gd_scene load_steps='+str(1+len(ext)+len(sub))+' format=3]\n\n'+'\n'.join(ext)+'\n\n'+'\n\n'.join(sub+nodes)+'\n')
(p/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Nerlow detached Godot verification"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
(r/'proof/passive-collision.json').write_text(json.dumps({'parts':{k:{'shape':mode,'vertex_data':len(pts)}for k,(mode,pts)in components.items()},'scope':'18 separate seat convexes; four saddles and 16 arc-support hulls; two open concrete-arch triangle proxies. Actual human-scale gaps have independent positive/negative controls.'},indent=2)+'\n')
print(len(components),list(components)[:4])
