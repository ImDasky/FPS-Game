# Deliberately isolates only the packed casting skin response, not macro colour.
from pathlib import Path
base=Path(__file__).with_name('render_readback.py')
prefix=base.read_text().split('for i,item in enumerate(shots):',1)[0]
exec(compile(prefix,str(base),'exec'),globals())
scene.render.resolution_x=672;scene.render.resolution_y=426
scene.cycles.samples=96;scene.cycles.adaptive_threshold=.012
scene.view_settings.exposure=-.30
key.location=(-.49,-.48,.26);aim(key,(.20,.013,0));key.data.energy=21;key.data.size=.32
fill.location=(.42,.46,.67);fill.data.energy=13
pos=(.352,-.192,.153);target=(.213,.017,-.004)
shot('08-cast-macro',pos,target,.124)
plain=bpy.data.images.new('Uniform-control pixel: only the original micro skin is disabled',width=1,height=1,alpha=True,float_buffer=True)
plain.colorspace_settings.name='Non-Color';plain.pixels=[.74117647,.52,.23,1.0];plain.update()
mico.image=plain
shot('09-identical-macro-flat-skin',pos,target,.124)
(out/'macro-control.json').write_text(json.dumps({'asset':'D-GRATE-002 R2','resolution':[672,426],'span_m':.124,'shots':['08-cast-macro','09-identical-macro-flat-skin'],'identical_scene_camera_seed_sample_count':True,'change':'original packed 51.2mm relief/roughness/oxide skin replaced only for the negative by single constant calibrated pixel; native mesh and artist macro wear masks unchanged','renderer':'CPU Cycles 96 spp; translated PBR readback, not Godot GPU'},indent=2)+'\n')
