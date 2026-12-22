"""G03 branch-only graybox. Explicit authored collider proxies; no new stock dimensions invented as acceptance gates."""
from pathlib import Path
from math import pi,sin,cos
root=Path(__file__).resolve().parents[1]
res=[]; nodes=[]; shapes={};meshes={}
matcolors={'Concrete':(.30,.29,.26),'FaceA':(.42,.41,.375),'FaceB':(.37,.36,.325),'FaceC':(.39,.375,.35),'Steel':(.19,.213,.22),'Graphite':(.092,.11,.117),'Gray':(.30,.31,.30),'Glass':(.185,.275,.307),'Iron':(.105,.123,.123),'Oxide':(.59,.245,.12),'Cream':(.83,.78,.67),'Tarmac':(.25,.26,.245),'Lamp':(.89,.60,.31),'Damp':(.189,.198,.185)}
for k,(r,g,b) in matcolors.items():
 res.append(f'[sub_resource type="StandardMaterial3D" id="Mat{k}"]\nalbedo_color = Color({r}, {g}, {b}, 1)\nroughness = '+('0.35' if k in ('Glass','Steel','Lamp') else '0.86')+ ('\nmetallic = 0.4' if k in ('Steel','Iron') else ''))
def vec(a):return 'Vector3('+', '.join(f'{q:.8g}' for q in a)+')'
def obj(n,t,p=None,**kwargs):
 h=f'[node name="{n}" type="{t}"'+(f' parent="{p}"' if p is not None else '')+']'
 nodes.append('\n'.join([h,*[k+' = '+v for k,v in kwargs.items()]]))
def part(n,p,pos,sz,c=None,col=False):
 if c:
  k=tuple(sz)+(c,)
  if k not in meshes:
   m='Mesh'+str(len(meshes));meshes[k]=m;res.append(f'[sub_resource type="BoxMesh" id="{m}"]\nmaterial = SubResource("Mat{c}")\nsize = {vec(sz)}')
  obj(n,'MeshInstance3D',p,position=vec(pos),mesh='SubResource("'+meshes[k]+'")')
 if col:
  k=tuple(sz)
  if k not in shapes:
   s='Shape'+str(len(shapes));shapes[k]=s;res.append(f'[sub_resource type="BoxShape3D" id="{s}"]\nsize = {vec(sz)}')
  obj(n+'Shape','CollisionShape3D',p,position=vec(pos),shape='SubResource("'+shapes[k]+'")')
def bb(n,p,pos,sz,c):part(n,p,pos,sz,c,True)
obj('RelaySlice','Node3D');obj('Shell','StaticBody3D','.',collision_layer='1',collision_mask='1');p='Shell'
# The authored collision floor is level and independent of the visible terrain. Proxy dimensions reflect Range/records/sites.json.
bb('Floor',p,(0,-.13,.75),(14,.26,23.5),'Tarmac');part('InnerSlab',p,(0,-.009,-4.95),(11.3,.016,9.90),'Concrete')
# Architecture proxy. Retain 2.84m entrance width; windows cannot be traversed.
for i,side in enumerate((-1,1)):
 name=['Left','Right'][i]; c=side*3.535
 part(name+'WallCollider',p,(c,1.77,-.065),(4.23,3.54,.24),None,True)
 for title,l,r,b,t in [('Edge',1.420,2.74,0,3.54),('Post',4.33,5.65,0,3.54),('Sill',2.74,4.33,0,1.45),('Head',2.74,4.33,2.346,3.54)]:
  x=side*(l+r)/2;part(name+title+'Back',p,(x,(b+t)/2,-.08),(r-l,t-b,.28),'Concrete');nx=max(1,round((r-l)/1.20));ny=max(1,round((t-b)/.82));w=(r-l)/nx;h=(t-b)/ny
  for j in range(nx):
   for k in range(ny):part(name+title+f'Panel{j}_{k}',p,(side*(l+(j+.5)*w),b+(k+.5)*h,.065),(w-.008,h-.008,.096),['FaceA','FaceB','FaceC'][(i+2*j+k)%3])
 for j in range(4):part(name+f'WindowMullion{j}',p,(c-.795+.53*j,1.898,.073),(.035,.895,.10),'Steel')
 for j in range(2):part(name+f'WindowRail{j}',p,(c,1.45+.896*j,.075),(1.72,.074,.14),'Steel')
 part(name+'Glazing',p,(c,1.898,-.02),(1.59,.888,.012),'Glass')
 bb(name+'Return',p,(side*5.65,1.77,-4.95),(.29,3.54,9.9),'Concrete')
 for j in range(5):part(name+f'ExternalPier{j}',p,(side*5.77,1.77,-(.20+2.31*j)),(.23,3.54,.28),'FaceB')
 part(name+'Jamb',p,(side*1.55,1.31,.13),(.245,2.62,.33),'Steel');part(name+'Lamp',p,(side*2.415,2.03,.242),(.13,.48,.12),'Lamp')
part('Lintel',p,(0,3.085,-.065),(2.84,.91,.24),'FaceA',True);part('RedLintel',p,(0,2.694,.29),(3.228,.088,.071),'Oxide');bb('RearWall',p,(0,1.77,-9.9),(11.3,3.54,.20),'FaceB');bb('Roof',p,(0,3.63,-4.96),(11.72,.18,10.72),'Concrete');part('DripEdge',p,(0,3.75,.368),(11.86,.085,.14),'Steel')
part('ControlBack',p,(2.415,1.34,.182),(.296,.563,.142),'Graphite');part('ControlPlate',p,(2.415,1.34,.256),(.206,.416,.035),'Steel')
for j,c in enumerate(['Lamp','Oxide']):part('Button'+str(j),p,(2.415,1.42-.157*j,.288),(.076,.076,.036),c)
# Diagnostic screen: its node sets source X/Z only. Relative vertical positions already include the stock −.014m Blender lift.
obj('LowScreen','StaticBody3D','.',position=vec((1.47,0,4.31)),collision_layer='1',collision_mask='1');p='LowScreen'
bb('Core',p,(0,.632,0),(1.209,.982,.34),'FaceB');bb('Foot',p,(0,.166,0),(1.26,.096,.468),'Iron');bb('Cap',p,(0,1.121,0),(1.290,.064,.474),'Steel');part('WeatherLip',p,(0,1.156,0),(1.296,.009,.478),'Gray')
for i,a in enumerate((-1,1)):
 n=['Left','Right'][i];bb(n+'Upright',p,(a*.609,.58,0),(.081,1.132,.456),'Steel');part(n+'Stripe',p,(a*.651,.664,0),(.013,.833,.391),'Oxide')
 for j,z in enumerate((-.142,.142)):
  for k,y in enumerate((.330,.966)):
   # Actual outer face 0.677m from screen origin; 0.038×0.038 bearing cross section approximates hex head, not render topology.
   bb(f'{n}Fastener{j}{k}',p,(a*.663,.0+y,z),(.028,.038,.038),'Steel')
 bb(n+'Shoe',p,(a*.464,.0375,0),(.383,.075,.658),'Graphite')
obj('Markers','Node3D','.')
for name,x,z in [('StartLeft',-.6,9.),('StartRight',.6,9.),('StartCenter',0,9.),('EndLeft',-.6,-3.1),('EndRight',.6,-3.1),('EndCenter',0,-3.1)]:obj(name,'Marker3D','Markers',position=vec((x,0,z)))
# Steady lighting and a marker-level preview, never a spawned controller.
res.append('[sub_resource type="Environment" id="GrayboxDay"]\nbackground_mode = 1\nbackground_color = Color(0.49, 0.58, 0.62, 1)\nambient_light_source = 2\nambient_light_color = Color(0.735, 0.79, 0.85, 1)\nambient_light_energy = 0.71\ntonemap_mode = 2')
obj('Environment','WorldEnvironment','.',environment='SubResource("GrayboxDay")');obj('Daylight','DirectionalLight3D','.',rotation_degrees=vec((-37,-37,0)),light_color='Color(1.00, 0.91, 0.79, 1)',light_energy='1.28',shadow_enabled='true',directional_shadow_max_distance='38.0');obj('PreviewCamera','Camera3D','.',position=vec((-.6,1.55,9)),rotation_degrees=vec((.6,-2.2,0)),fov='70.0',near='0.04')
(root/'scenes'/'relay_slice.tscn').write_text('[gd_scene format=3]\n\n'+'\n\n'.join(res+nodes)+'\n')
