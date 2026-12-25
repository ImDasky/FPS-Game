"""Build real linear source bases for a purely decorative, one-shot light/opal study on the previously frozen shelf and A-INT-003. No changes to their asset or previous evidence."""
from pathlib import Path
import hashlib,json,os
import bpy
own=Path(__file__).resolve().parents[1];donor=own.parent/'O-ILIGHT-005';source=donor/'source/render_shelf.py';sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sh(source)=='fd7ff00000406fab39b1cedaed4643258d81c2c91f1876f1bd3d2f4ae288e071','refuse an unrelated or changed renderer'
full=source.read_text();head=full.split("if stage in ['both','art']:",1)[0];installed=full.split("if stage in ['both','installed']:\n",1)[1].split(' cam.data.lens=42;',1)[0]
# Use the already reviewed original fixture/artist's PBR reconstruction only. Its original capture calls are not run; its outputs and scene never change.
os.environ['SHELF_STUDY']='0';os.environ['SHELF_STAGE']='detached';os.environ['SHELF_WASH_MODE']='linear'
context={'__file__':str(source),'__name__':'detached_shelf_optical_basis'};exec(compile(head+'\nif True:\n'+installed,str(source),'exec'),context)
sc=context['sc'];cam=context['cam'];local=context['rig'][0][0];assert len(context['rig'])==1;bs=context['materials'][3].node_tree.nodes.get('Principled BSDF');e=bs.inputs['Emission Strength']
key=context['key'].data;fill=context['fill'].data;sky=context['background'].inputs[1];baseline=(key.energy,fill.energy,sky.default_value,local.energy,e.default_value)
context['camera']((1.26,-.755,1.55),(1.04,-.091,1.70));cam.data.lens=42
sc.render.resolution_x=592;sc.render.resolution_y=356;sc.render.resolution_percentage=100;sc.cycles.samples=100;sc.cycles.adaptive_threshold=.018;sc.cycles.use_denoising=False;sc.cycles.seed=41
sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.exr_codec='ZIP'
work=own/'fixture'/'basis';work.mkdir(parents=True,exist_ok=True);rows=[]
for label,powers in [('ambient',(1,1,1,0,0)),('actual-area',(0,0,0,1,0)),('actual-opal',(0,0,0,0,1)),('all-source-control',(1,1,1,1,1))]:
 key.energy,fill.energy,sky.default_value,local.energy,e.default_value=[a*b for a,b in zip(baseline,powers)];p=work/(label+'.exr');sc.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 rows.append({'source':label,'sha256':sh(p),'bytes':p.stat().st_size,'key_fill_sky_local_opal':[float(x) for x in [key.energy,fill.energy,sky.default_value,local.energy,e.default_value]]})
q={'engine':'Blender '+bpy.app.version_string+' Cycles CPU: original Godot-evaluated geometry/material handles, independent linear source bases, no target native graphics/photometric claim','fixture_sha':sh(donor/'evidence/handoff-source.json'),'donor_render_source_sha':sh(source),'consumed_wall_objs':{p.name:sh(p) for p in (donor/'fixture/evaluated-wall').glob('*.obj')},'camera_m':list(cam.location),'full_png_equivalent_output':[592,356],'samples_max':100,'denoiser':False,'pass_bytes':rows}
(own/'evidence/source-render-bases.json').write_text(json.dumps(q,indent=2)+'\n');print('ALL_FOUR_RADIANCE_BASES',rows)
