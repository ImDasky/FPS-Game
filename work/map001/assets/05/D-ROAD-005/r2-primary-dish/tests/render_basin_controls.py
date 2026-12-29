"""Extend the existing published original road evidence harness without altering it. The same camera, samples, lights, original adjoining street geometry and color transforms stay fixed for paired controls. This is Cycles CPU source evidence, NOT game-GPU proof."""
import runpy,sys,bpy,json
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];original,foundation,out=map(Path,args[:3]);kind=args[3]
# Source-authored project rendering helper, not untrusted external code. Initial selection none initializes its real scene, not any visual output.
sys.argv=['blender','--',str(foundation),str(out),'none'];g=runpy.run_path(str(original));render=g['render'];z=render.__globals__;z['selection']='all'
if kind=='old-clay':
 def clay_before_render(scene,*args):bpy.context.view_layer.material_override=z['clay']
 bpy.app.handlers.render_pre.append(clay_before_render)
 render('08-matched-gray-existing-flat-road',(1.03,.45,.17),(.22,2.16,-.018),46,'old')
 bpy.app.handlers.render_pre.remove(clay_before_render)
else:
 render('01-R2-same-player-eye',(1.26,-.52,1.55),(.28,1.66,-.02),39)
 pos=(.60,2.10,.21);aim=(.16,2.52,-.032);lens=49
 render('02-unpainted-level-water',pos,aim,lens)
 water=next(o for o in z['target'] if o.name=='Near | PhysicalRainLens');z['target'].remove(water);water.hide_render=True
 render('03-identical-settlement-water-disabled',pos,aim,lens)
 z['target'].append(water);water.hide_render=False
notes=z['notes'];(out/f'{kind}-exact-camera.json').write_text(json.dumps({'frames':notes,'source_asset_sha_tag':'actual Wickmarsh source','renderer':'Blender 4.3.2 Cycles CPU 72 samples, no denoising or generative overlays','controls':'old gray and original new gray same camera; R2 optical pair differs only in visibility of actual finite constant-level water mesh'},indent=2)+'\n')
