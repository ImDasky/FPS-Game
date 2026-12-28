"""Matched source optical test, directly rendered at the final camera calibration. Only two zinc channels differ (registered first-optics roughness/micro-normal versus formed finish); no look-dev changes to compensate. Partial-frame region for 1:1 inspection without rescaling."""
import sys
from pathlib import Path
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();src=R/'author/render_actual.py';sys.argv=sys.argv[:sys.argv.index('--')+1]+[str(R)]
ns={'__name__':'__main__','__file__':str(src)};exec(compile(src.read_text(),str(src),'exec'),ns)
bpy=ns['bpy'];s=ns['s'];m0=ns['mats']['zinc'].copy();m0.name='R1 control registered donor unformed roughness';ns['eye'].location=(.58,-1.38,1.21);ns['aim'](ns['eye'],(0,0,.397));ns['cam'].lens=58
for n in m0.node_tree.nodes:
 if n.type=='TEX_IMAGE':
  for ch in ('Roughness','NormalGL'):
   if n.image.name.startswith('Fenwick_ReturnedZinc_'+ch):
    p=R/('production/Map001/Shared/RegisteredFinishes/K-METAL-001/TEX_URB_Zinc_Weathered_001_'+ch+'.png')
    n.image=bpy.data.images.load(str(p),check_existing=True);n.image.colorspace_settings.name='Non-Color'
s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=.22;s.render.border_max_x=.78;s.render.border_min_y=.73;s.render.border_max_y=.95;s.cycles.samples=92
out=R/'previews/crown-pair';out.mkdir(parents=True,exist_ok=True)
for name,mat in [('baseline',m0),('formed',ns['mats']['zinc'])]:
 for ob in ns['objs']['zinc']:ob.data.materials[0]=mat
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('FENWICK_ROLL_PASS',name,flush=True)
