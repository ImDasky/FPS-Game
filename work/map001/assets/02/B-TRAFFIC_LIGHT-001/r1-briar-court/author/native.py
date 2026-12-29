"""Briar Court native static assembly: passive original street furniture, steady or unlit visual art configurations only. No electrical or control systems."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,shutil,sys
from geometry import R,A,O,make
P=R/'production';base='Map001/Props/B-TRAFFIC_LIGHT-001/';res='res://'+base
stockinfo=R/'registered-stock.json';stock=json.loads(stockinfo.read_text());local=Path(sys.argv[1]) if len(sys.argv)>1 else R.parent/'stock'
dep={};(A/'materials').mkdir(parents=True,exist_ok=True);(A/'textures').mkdir(exist_ok=True)
for s in stock:
 n=s['name'];b=(local/n).read_bytes();assert hashlib.sha256(b).hexdigest()==s['sha256']
 if '/production/Map001/' in s['repository_path']:d='Map001/'+s['repository_path'].split('/production/Map001/')[1]
 else:d='Map001/Shared/RegisteredFinishes/CivicStreetFinishes/'+n
 target=P/d;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);dep[n]=d
def texnew(n,arr):
 t=A/'textures'/(n+'.png');Image.fromarray(arr).save(t);return base+'textures/'+t.name
orig=np.asarray(Image.open(local/'Atley_poly_BaseColor.png').convert('RGB'),dtype=float);yl=orig@np.array([.2126,.7152,.0722]);case=texnew('Briar_BlackCastShell_BaseColor',np.uint8(np.clip(np.array([47,48,46])+(yl-yl.mean())[:,:,None]*1.05,0,255).round()))
roles={'case':dict(base=case,normal=dep['Atley_poly_NormalGL.png'],rough=dep['Atley_poly_Roughness.png'],metal=0.,roughscale=1.,normalscale=.32),
'zinc':dict(base=dep['TEX_URB_Zinc_Weathered_001_BaseColor.png'],normal=dep['Fenwick_ReturnedZinc_NormalGL.png'],rough=dep['Fenwick_ReturnedZinc_Roughness.png'],metalmap=dep['TEX_URB_Zinc_Weathered_001_Metallic.png'],metal=1.,roughscale=1.,normalscale=.48),
'seal':dict(base=dep['Fenwick_rubber_BaseColor.png'],normal=dep['Fenwick_rubber_NormalGL.png'],rough=dep['Fenwick_rubber_Roughness.png'],metal=0.,roughscale=1.,normalscale=.42)}
# A molded optic is smooth at arm's length. Small optical cell grid is registered in the dedicated front projection. The compact donor normal/roughness fields belong to the existing clear-jacket study and are not labelled newly scanned.
clear=np.asarray(Image.open(local/'Thornmere_NeutralClearShell_BaseColor.png').convert('RGB'),dtype=float);h,w=clear.shape[:2];y,x=np.mgrid[0:h,0:w];sx,sy=x*16/w,y*16/h;qx=sx%1-.5;qy=(sy+((np.floor(sx).astype(int)%2)*.5))%1-.5;facet=np.clip(1-(abs(qx)*1.48+abs(qy)*1.35),0,1)
for k,col in [('red',[138,31,20]),('amber',[82,56,24]),('green',[29,68,63])]:
 tone=clear@np.array([.2126,.7152,.0722]);signal=(tone-tone.mean())*.19+(facet-.22)*15.;im=np.uint8(np.clip(np.array(col)+signal[:,:,None],0,255).round());b=texnew('Briar_MoldedOptic_'+k+'_BaseColor',im)
 roles[k]=dict(base=b,normal=dep['Thornmere_optic_NormalGL.png'],rough=dep['Thornmere_optic_Roughness.png'],roughscale=.78,normalscale=.23,metal=0.)
 if k=='red':
  glow=np.uint8(np.clip((facet*.37+.63)*226,0,255).round());roles[k]['emissionmap']=texnew('Briar_SteadyRed_OpticMask',np.stack([glow,np.uint8(glow.astype(float)*.065),np.uint8(glow.astype(float)*.035)],axis=2));roles[k]['emission']=1.25
def mat(name,q,emit=True):
 ch=[k for k in ['base','normal','rough','metalmap','emissionmap'] if k in q];ss=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(ch))+' format=3]']
 for k in ch:ss+=['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]']
 ss+=['','[resource]','resource_name = "Briar | '+name+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:ss+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 if 'emissionmap'in q and emit:ss+=['emission_enabled = true','emission = Color(0, 0, 0, 1)','emission_energy_multiplier = '+str(q['emission']),'emission_texture = ExtResource("emissionmap")']
 (A/'materials'/f'MAT_Briar_{name}.tres').write_text('\n'.join(ss)+'\n')
for name,q in roles.items():mat(name,q)
mat('red_unlit',roles['red'],False)
(O/'finishes.json').write_text(json.dumps({'roles':roles,'source_qualifier':'Existing original game finish samples; original molded optical-cell modulation. No independent real traffic lens scan claimed. The red steady visual is painted light on a passive game prop, not infrastructure functionality.'},indent=2)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Briar Court Map001 passive asset test"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
far=make('Far');partby={p.name:p for p in far};prefix='[gd_scene load_steps='
def nativevariant(variant,lit):
 ss=[];shapes=[];nodes=[]
 for role in roles:
  for tier in ('Near','Far'):ss+=['[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_BriarCourt_'+role+'_'+tier+'.obj" id="M_'+tier+role+'"]']
  rolemat='red_unlit' if role=='red' and not lit else role;ss+=['[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Briar_'+rolemat+'.tres" id="S_'+role+'"]']
 ss+=[''];vs=lambda arr:', '.join('%.6f, %.6f, %.6f'%tuple(v) for v in arr)
 def addcol(n,typ,data,xf=[]):
  shapes.append(n);ss.extend(['[sub_resource type="'+typ+'" id="C_'+n+'"]']+data+['']);nodes.extend(['[node name="'+n+'" type="CollisionShape3D" parent="StaticCollision"]']+xf+['shape = SubResource("C_'+n+'")',''])
 p=partby['Flat_square_municipal_plinth'];addcol('FootPlate','ConvexPolygonShape3D',['points = PackedVector3Array('+vs(p.v)+')'])
 p=partby['Folded_zinc_pole_shoulder_and_capped_shaft'];v,f,_,_,_=p.compute();addcol('TaperedPost','ConcavePolygonShape3D',['data = PackedVector3Array('+vs(v[f].reshape(-1,3))+')','backface_collision = true'])
 for i,y in enumerate([2.104,2.381,2.658]):
  p=partby['Chamber_'+str(i+1)+'_drafted_perimeter_and_front_return'];pts=np.asarray(p.v);addcol('Chamber'+str(i+1),'ConvexPolygonShape3D',['points = PackedVector3Array('+vs(pts[::2])+')'])
  lt=['green','amber','red'][i];p=partby['Molded_convex_optical_lens_'+lt];addcol('Lens'+str(i+1),'ConvexPolygonShape3D',['points = PackedVector3Array('+vs(np.asarray(p.v)[::2])+')'])
  p=partby['Signed_open_visor_'+str(i+1)];v,f,_,_,_=p.compute();addcol('Visor'+str(i+1),'ConcavePolygonShape3D',['data = PackedVector3Array('+vs(v[f].reshape(-1,3))+')','backface_collision = true'])
 for i in (1,2):
  p=partby['Bent_support_arm_'+str(i)];addcol('BackBracket'+str(i),'ConvexPolygonShape3D',['points = PackedVector3Array('+vs(p.v)+')'])
 ss+=['[node name="BriarCourtStreetSignal" type="Node3D"]','metadata/asset_id = "B-TRAFFIC_LIGHT-001"','metadata/static_appearance = "'+variant+'"','metadata/functionality = "Non-functional original game dressing; no logic, sequence, connections or electrical assembly."','']
 for tier in ('Near','Far'):
  for k in roles:
   ss+=['[node name="'+tier+'_'+k+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+k+'")','material_override = ExtResource("S_'+k+'")','custom_aabb = AABB(-0.390, 0, -0.235, 0.535, 3.008, 0.485)','visibility_range_begin = '+str(0. if tier=='Near' else 8.0),'visibility_range_end = '+str(8.0 if tier=='Near' else 75.0),'']
 ss+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nodes
 (A/f'PF_BriarCourt_{variant}.tscn').write_text(prefix+str(1+len(roles)*3+len(shapes))+' format=3]\n\n'+'\n'.join(ss))
nativevariant('SteadyRed',True);nativevariant('Unlit',False)
print('Briar material roles',len(roles),'two alternate static appearances, one inventory asset')
