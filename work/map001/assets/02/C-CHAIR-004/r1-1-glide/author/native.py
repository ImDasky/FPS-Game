"""Reusable native Atley static prop. Physical proxy is built from actual component surfaces, not a monolithic solid cube: the center leg, four foot spokes, under-arm gaps, and rear negative space remain legible. No seating/game system added."""
import numpy as np,json
from pathlib import Path
from scipy.spatial import ConvexHull
from contact import unpack
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/C-CHAIR-004';url='res://Map001/Props/C-CHAIR-004/';roles=['cloth','welt','frame','poly','rubber','bright'];d={}
for fn in (A/'meshes').glob('*_Far.obj'):d.update(unpack(fn))
def v(p):return ','.join('%.7f'%x for x in p)
parts={}
def shape(n,pts):
 p=np.unique(np.round(np.asarray(pts),6),axis=0)
 if len(p)<4:return
 # Fixed support directions duplicate true outer points only. This controls collision
 # hull complexity without filing flat facets onto the supplied editable art.
 hs=[]
 for el in np.linspace(-np.pi/2,np.pi/2,7):
  for az in np.linspace(0,2*np.pi,16,endpoint=False):
   k=np.argmax(p@np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]));hs.append(p[k])
 hs=np.unique(hs,axis=0);h=ConvexHull(hs);xs=hs[np.unique(h.simplices)]
 parts[n]=xs
def shell(id,name,ax,breaks):
 pts=d[name].reshape(-1,3)
 for i,(mn,mx)in enumerate(zip(breaks,breaks[1:])):
  a=pts[(pts[:,ax]>=mn)&(pts[:,ax]<=mx)]
  if len(a)>10:shape(id+'_'+str(i),a)
shape('PaddedSeat',np.vstack([d['Tailored_oxblood_saddle_seat'].reshape(-1,3),d['Injection_formed_vaulted_underpan'].reshape(-1,3)]))
for i,(mn,mx) in enumerate([(-.3,-.099),(-.135,.135),(.099,.30)]):
 both=np.vstack([d['Tailored_wrapping_lumbar_and_shoulder_back'].reshape(-1,3),d['Shaped_back_external_shell'].reshape(-1,3)]);shape('CurvedBack_'+str(i),both[(both[:,0]>mn)&(both[:,0]<mx)])
for side in [-1,1]:
 nm=str(side);txt='L'if side==-1 else'R';shape('SeatSupport'+txt,d['Pedestal_receiver_seat_branch_'+nm].reshape(-1,3));shell('RearYoke'+txt,'Rear_shell_yoke_'+nm,1,[.36,.436,.575]);shell('ArmUpright'+txt,'Curved_cantilever_arm_'+nm,1,[.38,.5,.569,.611]);shape('PalmRest'+txt,d['Rounded_molded_palm_rest_'+nm].reshape(-1,3))
for i in range(4):
 shape('Spoke'+str(i),d['Cast_concave_spoke_'+str(i)].reshape(-1,3));shape('CappedFoot'+str(i),d['Quiet_glide_and_captive_stem_'+str(i)].reshape(-1,3))
for k,n in [('Hub','Four_way_die_cast_hub'),('Column','Pedestal_column_stepped_with_collar')]:shape(k,d[n].reshape(-1,3))
ex=[]
for role in roles:
 ex.append(f'[ext_resource type="Material" path="{url}materials/MAT_Atley_{role}.tres" id="m_{role}"]')
 for lv in ['Near','Far']:ex.append(f'[ext_resource type="ArrayMesh" path="{url}meshes/SM_Atley_{role}_{lv}.obj" id="{lv}_{role}"]')
sub=[('[sub_resource type="CylinderShape3D" id="'+k+'"]\nheight = 0.008\nradius = 0.0175' if k.startswith('CappedFoot') else '[sub_resource type="ConvexPolygonShape3D" id="'+k+'"]\nmargin = 0.0007\npoints = PackedVector3Array('+','.join(v(q) for q in pts)+')')for k,pts in parts.items()]
nodes=['[node name="AtleyVisitorChair" type="Node3D"]\nmetadata/asset_id = "C-CHAIR-004"\nmetadata/facing = "+Z"\nmetadata/pivot = "floor-centered under pedestal, metres, Y up."\nmetadata/kind = "Static compact visitor chair; no seats, network or gameplay actions installed."']
for lv in ['Near','Far']:
 for role in roles:nodes.append(f'[node name="{lv}_{role}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{lv}_{role}")\nmaterial_override = ExtResource("m_{role}")\nvisibility_range_begin = {0. if lv=="Near" else 4.5}\nvisibility_range_end = {4.5 if lv=="Near" else 32.}\nvisibility_range_fade_mode = 0')
nodes.append('[node name="StaticAsset" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0')
for k in parts:
 msg='[node name="'+k+'" type="CollisionShape3D" parent="StaticAsset"]\nshape = SubResource("'+k+'")'
 if k.startswith('CappedFoot'):
  i=int(k[-1]);a=np.pi/4+i*np.pi/2;msg+='\nposition = Vector3('+v((.30*.955*np.sin(a),.004,.292*.955*np.cos(a)))+')'
 nodes.append(msg)
(A/'PF_AtleyVisitorChair.tscn').write_text('[gd_scene load_steps='+str(1+len(ex)+len(sub))+' format=3]\n\n'+'\n'.join(ex)+'\n\n'+'\n\n'.join(sub+nodes)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Atley fresh host"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
(R/'proof/native-collision.json').write_text(json.dumps({'shapes':{k:len(v)for k,v in parts.items()},'scope':'Selected support-direction hulls/project triangles; preserves floor supports and spaces below/between arms. Technical validation to determine actual fit.'},indent=2)+'\n')
print('ATLEY_NATIVE_COLLISION_HULLS',len(parts),sum(map(len,parts.values())))
