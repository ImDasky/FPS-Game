"""Use the actual v7 cameras, sun and neutral override. Preserve the parent files."""
import sys
from pathlib import Path
C=Path(__file__).resolve().parent
v7=C.parents[1]/'DOT-FPS-Production-v7'/'brick'
def patch():
 meshcode=(v7/'mesh.py').read_text().replace('root=here/kind','root=C/"data"/kind').replace("tex('fired-clay'","tex('color'").replace('Fired brick + bedding compound',kind).replace('Depot 03 • Bonded face',kind).replace('Weathered red clay   /   warm lime joints',kind+' / surface').replace('(.05,.022,.013,1)','(.032,.027,.021,1)').replace('(.44,.239,.139,1)','(.38,.33,.29,1)')
 exec(meshcode,globals())
 assert len(mesh.polygons)==1080000
 ob['source']=kind;ob['grid_mm']=1;ob['use']='Single-sided synthetic relief study'
views=(v7/'views.py').read_text().replace("exec((here/'mesh.py').read_text())",'patch()').replace("'C  •  Along the wall'","'C  •  Along the wall'").replace("sc.cycles.use_denoising=False","sc.cycles.use_denoising=True")
views=views.replace('    bpy.ops.render.render(write_still=True)',"""    if mode.startswith('flat'):
        xyz=np.empty(len(mesh.vertices)*3,dtype='f')
        mesh.vertices.foreach_get('co',xyz);xyz[1::3]=0
        mesh.vertices.foreach_set('co',xyz);mesh.update()
    bpy.ops.render.render(write_still=True)""")
args=sys.argv[sys.argv.index('--')+1:]
for name in args or ['cast','plank','rut']:
 sys.argv=['lab','--',name,'960','10',str(C/'plates'),'save','clay','clay-right','clay-raking','main','grazing','flat-clay','flat']
 exec(compile(views,'v7 brick views','exec'),globals())
