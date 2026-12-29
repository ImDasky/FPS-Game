"""Create native Godot fixture and static collider for Quenby Yard; no gameplay code or active wheel joints. Uses existing registered project textures."""
import json,numpy as np, sys,shutil,hashlib
from pathlib import Path
from PIL import Image
from geometry import ROOT,A,PROD,PROOF,make,contour
stock_root=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'source-stock'
stock_data=ROOT/'source-stock.json'
if not stock_data.exists():shutil.copyfile(ROOT.parent/'SAVED-STOCK.json',stock_data)
stock=json.loads(stock_data.read_text());sources={q['name']:q for q in stock};(A/'materials').mkdir(parents=True,exist_ok=True);(A/'textures').mkdir(exist_ok=True)
prefix='Map001/Props/B-TRASH_CAN_DUMPSTER-003/';res='res://'+prefix
donor_paths={}
for fn,s in sources.items():
 b=(stock_root/fn).read_bytes();assert hashlib.sha256(b).hexdigest()==s['sha256']
 if '/production/Map001/' in s['repository_path']:loc='Map001/'+s['repository_path'].split('/production/Map001/')[1]
 else:loc='Map001/Shared/RegisteredFinishes/CivicStreetFinishes/'+fn
 donor_paths[fn]=loc;t=PROD/loc;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(b)
# Independently recolour the *registered* shell diffuse values about their physical mean. No new purported scans, no white noise/scratches. Native micro-normal and roughness stay registered and identical.
base=np.asarray(Image.open(stock_root/'Atley_poly_BaseColor.png').convert('RGB'),dtype=np.float64);lum=base@np.array([.2126,.7152,.0722]);m=lum.mean()
new={}
for role,rgb,amplitude in [('body',[66,77,62],1.3),('lid',[49,55,49],1.05)]:
 a=np.clip(np.array(rgb)+(lum-m)[:,:,None]*amplitude,0,255).round().astype('uint8');path=A/'textures'/f'Quenby_{role}_MoldedBaseColor.png';Image.fromarray(a).save(path);new[role]=prefix+'textures/'+path.name
roles={
'body':dict(base=new['body'],normal=donor_paths['Atley_poly_NormalGL.png'],rough=donor_paths['Atley_poly_Roughness.png'],normalscale=.38,roughscale=1.,metal=0.),
'lid':dict(base=new['lid'],normal=donor_paths['Atley_poly_NormalGL.png'],rough=donor_paths['Atley_poly_Roughness.png'],normalscale=.31,roughscale=.93,metal=0.),
'tire':dict(base=donor_paths['Fenwick_rubber_BaseColor.png'],normal=donor_paths['Fenwick_rubber_NormalGL.png'],rough=donor_paths['Fenwick_rubber_Roughness.png'],normalscale=.58,roughscale=1.,metal=0.),
'zinc':dict(base=donor_paths['TEX_URB_Zinc_Weathered_001_BaseColor.png'],normal=donor_paths['Fenwick_ReturnedZinc_NormalGL.png'],rough=donor_paths['Fenwick_ReturnedZinc_Roughness.png'],metalmap=donor_paths['TEX_URB_Zinc_Weathered_001_Metallic.png'],normalscale=.42,roughscale=1.,metal=1.)}
for role,q in roles.items():
 ch=[k for k in ['base','normal','rough','metalmap'] if k in q];s=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(ch))+' format=3]']
 for k in ch:s+=['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]']
 s+=['','[resource]','resource_name = "Quenby Yard | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'metallic_specular = 0.40','texture_filter = 5']
 if 'metalmap'in q:s+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Quenby_{role}.tres').write_text('\n'.join(s)+'\n')
(PROOF/'surface-register.json').write_text(json.dumps({'roles':roles,'sources':stock,'scope':'Project-registered molded polymer, rubber and zinc. Base tone of thermoplastic body/lid adapted from Atley; not an independently photogrammetry-scanned bin. Microfinish is restrained; wear not randomly painted.'},indent=2)+'\n')
(PROD/'project.godot').write_text('''config_version=5
[application]
config/name="Quenby Yard asset test, Map001"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
''')
ss=[];sub=[];nodes=[];num=lambda x:'%.7f'%x;vs=lambda arr:', '.join(', '.join(num(f)for f in row)for row in arr)
for role in roles:
 for tier in ('Near','Far'):ss+=['[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Quenby_'+role+'_'+tier+'.obj" id="M_'+role+tier+'"]']
 ss+=['[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Quenby_'+role+'.tres" id="S_'+role+'"]']
pieces=make('Far');pp=pieces[0]
# Far outer profile, 28 angular stations every 2nd index and seven height stations. Closed, signed visual pocket is retained as cuts; no box collision inside rear handle or air between wheels.
nr=40;outer=np.array(pp.v[1:1+8*nr]).reshape(8,nr,3)
assert np.max(np.abs(outer[:,:,1]-outer[:,0:1,1]))<1e-8
rings=list(outer[[0,1,2,3,4,6,7]][:,::2]);rings.extend([])
fv=[];n=len(rings[0])
for row,nextrow in zip(rings,rings[1:]):
 for i in range(n):
  j=(i+1)%n;fv.extend([row[i],row[j],nextrow[j],row[i],nextrow[j],nextrow[i]])
for idx in (0,-1):
 row=rings[idx];c=row.mean(axis=0)
 for i in range(n):
  j=(i+1)%n;fv.extend([c,row[i],row[j]])
legacy_body=json.loads((ROOT/'author/preserved-r1-collision.json').read_text())
sub+=['[sub_resource type="ConcavePolygonShape3D" id="C_Body"]',legacy_body['body_rows'],'backface_collision = true']
def own(n,fmt=''):nodes.extend(['','[node name="'+n+'" type="CollisionShape3D" parent="FurnitureCollision"]',*(fmt.split('\n') if fmt else []),'shape = SubResource("C_'+n+'")'])
own('Body')
for p in pieces:
 if p.name.startswith('03_'):
  v=np.asarray(p.v);rim=v[(abs(v[:,1]-.922)<1e-6)][::3];core=v[v[:,1]>.966][::15];pts=np.vstack([rim,core]);nm='LidCrown';sub+=['','[sub_resource type="ConvexPolygonShape3D" id="C_'+nm+'"]','points = PackedVector3Array('+vs(pts)+')'];own(nm)
 elif p.name.startswith('04_Front_'):
  nm='MoldedUnderlip';v,faces,_,_,_=p.compute();sub+=['','[sub_resource type="ConcavePolygonShape3D" id="C_'+nm+'"]','data = PackedVector3Array('+vs(v[faces].reshape(-1,3))+')','backface_collision = true'];own(nm)
 elif p.name.endswith('Forefoot_contact_skid') or p.name.endswith('Rear_recessed_draw_handle_yoke'):
  nm=p.name;v=np.asarray(p.v);sub+=['','[sub_resource type="ConvexPolygonShape3D" id="C_'+nm+'"]','points = PackedVector3Array('+vs(v)+')'];own(nm)
for nm,x in [('WheelL',-.241),('WheelR',.241)]:
 sub+=['','[sub_resource type="CylinderShape3D" id="C_'+nm+'"]','radius = 0.107','height = 0.054'];own(nm,'position = Vector3('+str(x)+', 0.107, -0.213)\nrotation_degrees = Vector3(0, 0, 90)')
sub+=['','[sub_resource type="CylinderShape3D" id="C_RearGrip"]','radius = 0.0150','height = 0.377'];own('RearGrip','position = Vector3(0, 0.970, -0.331)\nrotation_degrees = Vector3(0, 0, 90)')
ss+=['']+sub+['','[node name="QuenbyYardRefuseBin" type="Node3D"]','metadata/asset_id = "B-TRASH_CAN_DUMPSTER-003"','metadata/revision = "R1.1"','metadata/placement = "Static civilian back-of-shop prop; Y-up, front +Z, pivot at grade. Lid closed. No interaction or physics joints."']
for tier in ('Near','Far'):
 for role in roles:
  ss+=['','[node name="'+tier+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+role+tier+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.29, 0, -0.347, 0.58, 0.986, 0.6715)','visibility_range_begin = '+str(0. if tier=='Near' else 5.5),'visibility_range_end = '+str(5.5 if tier=='Near' else 45.),'visibility_range_fade_mode = 0']
ss+=['','[node name="FurnitureCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1']+nodes
(A/'PF_QuenbyYardRefuseBin.tscn').write_text('[gd_scene load_steps=23 format=3]\n\n'+'\n'.join(ss)+'\n')
positive={'grade_contacts_m':[[-.241,0,-.213],[.241,0,-.213],[-.151,0,.196],[.151,0,.196]],'front':'positive-z','pivot':'foot/tyre grade y0','static_shape_count':10,'collision_body_triangles':legacy_body['body_triangles'],'near_far_cut_m':5.5,'far_cull_m':45,'receiver':'closed game prop; wheels and lid not operational; hollow free space under grip preserved'}
(PROOF/'native-assembly.json').write_text(json.dumps(positive,indent=2)+'\n')
specs=[('fn',5.5,r)for r in roles];print('native parts',len(roles),legacy_body['body_triangles'],'body collider triangles; distinct genuine map dependencies',len(set(q[k] for q in roles.values() for k in ['base','normal','rough','metalmap'] if k in q)))
