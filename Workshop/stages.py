import bpy,sys
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
index=(P/'kit.py').read_text()
exec(compile(index[:index.index('for idx,(tag')],'materials','exec'))
catalog=json.load(open(P/'records/assets.json'))
with bpy.data.libraries.load(str(P/'Forge-Library.blend'),assets_only=True,link=False) as (src,dst):
 assert set(src.collections)==set(catalog)
 dst.collections=list(sorted(catalog))
blocks={b.name:b for b in dst.collections}
print('Imported previews',sum(bool(c.preview and c.preview.image_size[0]) for c in blocks.values()),flush=True)
assert all(c.asset_data and len(c.objects)==catalog[k]['objects'] for k,c in blocks.items())
def newobj(n,d,f):
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);return o
ident=(P/'identity.py').read_text()
exec(ident[ident.index('def mast'):ident.index('def tower')])
def instance(code,x=0,y=0,z=0,yaw=0,theme=None):
 key=(theme or tag)+' '+code
 b=blocks[key];o=newobj(key,None,'')
 o.instance_type='COLLECTION';o.instance_collection=b;o.location=(x*.001,y*.001,z*.001);o.rotation_euler.z=yaw
 return o
def lightobj(n,d,p,t):
 a=newobj(n,d,'');a.location=Vector(p)*.001;a.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return a
def world():
 global tree
 w=bpy.data.worlds.new(place);s.world=w;w.use_nodes=True;tree=w.node_tree
 a=node('SeparateXYZ',node('TexCoord').outputs['Normal']).outputs[2]
 dusk=idx in (1,4,7)
 gradient=mix((1,.655,.391,1) if dusk else (.92,.956,1,1),(.062,.144,.28,1) if dusk else (.16,.358,.62,1),remap(a,0,-.46))
 put(tree.nodes['Background'].inputs[0],gradient)
 tree.nodes['Background'].inputs[1].default_value=.49 if dusk else .81
 d=bpy.data.lights.new('Key','SUN');d.energy=[4.9,2.6,5.1,4.5,2,3.3,4.4,2.7,4.8,5.4][idx];d.angle=.095
 d.color=(1,.585,.26) if dusk else (1,.875,.738)
 lightobj('Key',d,((-1 if idx%3 else 1)*6800,-4160,2950 if dusk else 7330),(0,0,0))
 d=bpy.data.lights.new('Softbox','AREA');d.energy=454 if dusk else 939;d.shape='DISK';d.size=10;d.color=(.61,.81,1)
 lightobj('Skylight',d,(2540,-7310,6220),(0,0,1800))
 d=bpy.data.lights.new('Door lamp','AREA');d.energy=77 if dusk else 42;d.shape='RECTANGLE';d.size=1.4;d.size_y=.18;d.color=(1,.61,.297)
 lightobj('Local',d,(0,-600,3120),(0,0,1300))
# P portal, G glazed room, S service. Offsets vary the footprint. Upper floors can be stepped back.
patterns=[('SGPSG','-----',[0,0,0,0,0]),('PGPGS','-SGG-',[0,0,0,0,0]),('PSGSP','G---G',[-1300,0,0,0,-1300]),('SGPGS','GGGGG',[0,0,0,0,0]),('GSPGS','--G--',[0,0,0,0,0]),('PGGPS','----G',[0,0,0,0,0]),('GSPGP','G----',[0,0,0,0,0]),('SSPGS','-SGS-',[0,0,0,0,0]),('GPPSS','G---S',[0,0,0,0,0]),('PSPGS','--S--',[0,0,0,0,0])]
viewpoints=[((6310,-15400,2390),(0,-1050,3620),28),((-4510,-16100,1810),(40,0,4070),27),((5500,-14810,1670),(-620,-300,5110),26),((7920,-18600,2280),(-700,-500,5720),28),((-7010,-18100,2120),(0,0,6180),26),((-4860,-12710,1930),(-100,-2120,1650),32),((5240,-13400,1630),(-1550,-1180,4740),26),((-7880,-18980,2330),(223,0,6280),27),((-5780,-14910,2100),(120,-715,4380),27),((6640,-15940,1840),(300,0,5030),28)]
names={'G':'Glazing','P':'Portal','S':'Service wall'}
for idx,(tag,place,sign,paint,accent,skin,landmark,n) in enumerate(themes):
 s=bpy.context.scene if idx==0 else bpy.data.scenes.new(tag+' '+place)
 s.name=tag+' '+place;s['purpose']='Assembly and scale study / '+place
 s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=4
 s.render.resolution_x=1056;s.render.resolution_y=660;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.24
 d=bpy.data.cameras.new(place);p,t,d.lens=viewpoints[idx];s.camera=lightobj('Camera',d,p,t)
 world();R.seed(752+idx)
 group('yard',place+' ground')
 floor=cement if idx in [0,1,3,6] else asphalt
 box(asphalt,0,0,-315,120000,120000,220)
 for x in range(-15000,16000,2000):
  for j in range(12):
   y=2780-j*1780
   box(floor,x,y,-99+R.uniform(-1,0),1991,1772,198,6)
 for a in (-1,1):
  for j in range(15):
   y=-750-1030*j
   box(ochre if idx%2 else bone,a*(1660+idx*32),y,1,76,812,2)
   for k in range(7):box(iron,a*1321+R.uniform(-71,71),y+R.uniform(-500,500),.4,R.uniform(2,7),R.uniform(45,371),1)
  for j in range(6):box(cream if idx%3 else ochre,a*(2400+j*940),-5960,1,614,86,2)
 for x in (-3200,3200):
  box(iron,x,-4000,1,1220,365,4,1)
  for j in range(33):box(steel,x-558+j*35,-4000,5,17,331,11,1)
 for x in (-1990,1990):
  rod(steel,(x,-625,0),(x,-625,920),86,28)
  for z in (74,441,802):rod(ochre,(x,-625,z),(x,-625,z+106),89,28)
  box(iron,x,-625,13,283,283,28,4)
 for x in range(-30000,31000,3780):
  h=R.randint(3100,7600)
  box(tin,x,18100,h/2-92,3800,5300,h,5)
  box(steel,x,18100,h-80,3860,5500,291,3)
  for j in range(5):box(navy,x-1360+j*662,15406,h-1300,503,146,1275,4)
 line1,line2,off=patterns[idx]
 for j in range(5):
  x=(j-2)*4000;y=off[j];h=8000 if line2[j]!='-' else 4000
  instance(names[line1[j]],x,y,0,0,('10' if idx==8 and j==1 else tag))
  if h==8000:instance(names[line2[j]],x,y,4000)
  box(steel,x,y+2150,h/2,3995,1660,h,3)
  box(tin,x,y+1360,h+74,4000,3270,148,4)
  if j!=2 and (j+idx)%3==1:rail(x,y-115,h+148,3760)
  if j>0 and off[j]!=off[j-1]:box(steel,x-2000,-549,1970,220,1760,3940,6)
 # Service cage and side return, portable props set clear of the camera.
 side=-1 if p[0]>0 else 1
 for j in range(1+(idx%3)):
  instance(['Service wall','Portal','Glazing'][j],side*9890,-2010-j*4000,0,-side*pi/2)
  box(steel,side*11600,-2010-j*4000,2040,2710,4000,4080,4)
 u=side*R.randint(3150,4530)
 if idx==0:u=-6070
 instance('Equipment',u,-4280,0,-side*.21)
 if idx in (0,1,2,4,7,9):instance('Equipment',u+side*2390,-6620,0,side*.15,themes[(idx+4)%10][0])
 fx=-side*4200;fy=-2730
 box(steel,fx,fy,580,1660,936,1160,15)
 fin(fx,fy-462,650,1480,647,tin,11)
 for a in [-1,1]:
  instance('Extractor',fx+365*a,fy,1160,0,tag if a<0 else themes[(idx+3)%10][0])
  box(paint,fx+a*780,fy,586,109,967,1172,5)
 if idx==0:instance('Landmark',0,-3020)
 elif idx==1:
  for x in (-8050,8050):instance('Landmark',x,1180,4148)
 elif idx==2:instance('Landmark',0,1100,4148)
 elif idx==3:
  for x in [-8000,-4000,0,4000,8000]:instance('Landmark',x,990,8148)
 elif idx in (4,7,9):instance('Landmark',0,1300,8148)
 elif idx==5:
  instance('Landmark',0,-3410)
 elif idx==6:instance('Landmark',-4170,1250,4148)
 elif idx==8:instance('Landmark',0,960,4148)
 exec(compile((P/'additions.py').read_text(),'additions','exec'))
 flush()
bpy.context.window.scene=bpy.data.scenes[0]
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False
arrange()
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Assembly-Studies.blend'),compress=True)
