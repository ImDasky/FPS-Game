import bpy
for n in ('Cooler','Housing.003','Mill / Air handler 1404','Mill / Air handler 1404.003','Upper pane','Dispatch pane','Enamel cladding','Rolling steel','Internal louvre'):
 o=bpy.context.scene.objects[n];print(n,len(o.data.vertices),o.parent,tuple(o.location),tuple(o.scale),tuple(o.rotation_euler),o.data.users)
print([(i.name,i.type) for i in bpy.context.scene.world.node_tree.nodes]);print(bpy.context.scene.cycles.max_bounces,bpy.context.scene.cycles.transparent_max_bounces)
import sys,bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'DOT-FPS-Production-v7/remediation'))
import shots
s=bpy.context.scene
shots.create()
cams=dict(throat=((8880,3160,5840),(9126,3460,5080),46),east=((1200,2560,5790),(1404,3450,5140),36),aisle=((5510,1580,1510),(7210,3040,1440),28),oblique=((5800,-2120,1920),(2020,30,1910),41),fan=((8140,2590,6360),(8690,3460,5270),36),lateral=((3150,-1950,1610),(1630,600,1780),37),fixture=((9000,-1130,2320),(10200,-115,2730),38),load=((5280,2250,1270),(6390,3200,990),32),reverse=((5550,1660,1530),(5810,-16000,1720),30),plant=((6350,-230,6590),(9220,2300,4970),36),grille=((13170,500,2350),(12000,1700,2220),32),ribbon=((4230,-440,4200),(5780,1250,4100),37),switch='QC switch',meter='QC meter',corner='Inspect / corner',office='QC office',yard='View / yard',apron='Contact / approach',in04=None,out04=None,street=None,post=None,interior=None,roof=None,steel=None,service=None)
for k,v in cams.items():
 if type(v)==tuple and 'Mill view / '+k in s.objects:
  cams[k]=s.objects['Mill view / '+k]
 elif type(v)==tuple:
  pos,tgt,l=v;d=bpy.data.cameras.new(k);d.lens=l;d.clip_start=.005
  c=bpy.data.objects.new('Mill view / '+k,d);s.collection.objects.link(c);c.location=Vector(pos)*.001;c.rotation_euler=(Vector(tgt)*.001-c.location).to_track_quat('-Z','Y').to_euler()
  cams[k]=c
 else:cams[k]=s.objects[v or 'Review / '+k]
phase,width,count,*keys=sys.argv[sys.argv.index('--')+1:]
s.render.resolution_percentage=100;s.render.resolution_x=int(width);s.render.resolution_y=round(int(width)*.625)
s.render.use_persistent_data=True;s.cycles.samples=int(count);s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
for k in keys or list(cams)+['load-clay','plant-clay','post-clay']:
 s.camera=cams[k.split('-')[0]]
 s.view_layers[0].material_override=bpy.data.materials['clay'] if k.endswith('-clay') else None
 s.render.filepath=str(P/'plates'/(k+'-'+phase+'.png'))
 bpy.ops.render.render(write_still=True)
