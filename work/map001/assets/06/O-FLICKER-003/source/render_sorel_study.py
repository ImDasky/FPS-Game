"""Two actual endpoint source renders and a split-lamp negative control on the original shelf.
Invocation: blender -b -t 3 --python-exit-code 5 -P source/render_sorel_study.py -- SHELF_R2_ROOT TARGET_FOLDER
SHELF_R2_ROOT: the original shelf's documented read-only recovered topology + PBR fixture tree
and freshly evaluated native A-INT-003 meshes (source/cold_host.py). The optional plaster
.import UID files in the current receiving reconstruction are four newly generated sidecars,
not proofs of original importer file identity. The actual material source PNGs are exact.
This is NOT checking Godot pixels or device light-temperature comfort.
"""
from pathlib import Path
import bpy,numpy as np,sys,hashlib,json,os
from mathutils import Vector
q=sys.argv[sys.argv.index('--')+1:];shelf=Path(q[0]).resolve();dst=Path(q[1]).resolve();dst.mkdir(exist_ok=True,parents=True)
root=Path(__file__).resolve().parents[1];rec=json.loads((root/'evidence/primary-native.json').read_text());assert not rec['failures']
sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
orig=shelf/'source/render_shelf.py';assert sh(orig)=='fd7ff00000406fab39b1cedaed4643258d81c2c91f1876f1bd3d2f4ae288e071'
text=orig.read_text();common=text.split("if stage in ['both','art']:",1)[0];installed=text.split("if stage in ['both','installed']:\n",1)[1].split(' cam.data.lens=42;',1)[0]
os.environ['SHELF_STUDY']='0';os.environ['SHELF_STAGE']='detached';os.environ['SHELF_WASH_MODE']='linear'
ctx={'__file__':str(orig),'__name__':'pinned_shelf_input'};exec(compile(common+'\nif True:\n'+installed,str(orig),'exec'),ctx)
sc=ctx['sc'];rig=ctx['rig'];assert len(rig)==1;lamp=rig[0][0];opal=ctx['materials'][3].node_tree.nodes['Principled BSDF']
lamp_obj=next(o for o in sc.objects if o.type=='LIGHT'and o.data==lamp)
receiver=bpy.data.collections.new('Scoped existing internal shelf wall, liner and sill')
for o in sc.objects:
 if o.type=='MESH'and any(o.name.startswith(x)for x in ['NicheLiner','ClosedBack','CastSill']):receiver.objects.link(o)
assert len(receiver.objects)==3,[o.name for o in sc.objects if o.type=='MESH']
lamp_obj.light_linking.receiver_collection=receiver;ob=ctx['cam'];ctx['camera']((1.22,-.848,1.49),(1.025,-.08,1.705));ob.data.lens=42
sc.cycles.samples=116;sc.cycles.adaptive_min_samples=44;sc.cycles.adaptive_threshold=.019;sc.cycles.seed=42;sc.cycles.use_denoising=False;sc.cycles.device='CPU';sc.render.resolution_x=628;sc.render.resolution_y=392;sc.render.resolution_percentage=100;sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.render.image_settings.color_mode='RGB'
def linear3(rgb):return [q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in rgb]
rows=[]
baseline_energy=[lamp.energy,opal.inputs['Emission Strength'].default_value]
for label,lightkey,optic_key in [('00-steady-original','source_start_end','optic_start_end'),('01-restrained-cool-plateau','source_plateau','optic_plateau'),('02-wrong-source-only','source_plateau','optic_start_end')]:
 le=linear3(rec[lightkey]);ol=linear3(rec[optic_key]);lamp.color=le;opal.inputs['Emission Color'].default_value=[*ol,1.]
 assert baseline_energy==[lamp.energy,opal.inputs['Emission Strength'].default_value]
 p=dst/(label+'.png');sc.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 rows.append({'id':label,'file':p.name,'bytes':p.stat().st_size,'sha256':sh(p),'lamp_engine_srgb':rec[lightkey],'lens_engine_srgb':rec[optic_key],'lamp_source_linear_rgb':le,'lens_source_linear_rgb':ol})
m={'asset':'O-FLICKER-003','study':'Three independently rendered Blender Cycles CPU images of original shelf and original A-INT-003 geometry. Native measured colors applied at real endpoint and deliberate mismatch. Not GPU or in-game photons; area power equivalent in Blender, not photometric equivalence to Godot.','samples':sc.cycles.samples,'native_receipt_sha256':sh(root/'evidence/primary-native.json'),'input_meshes':{p.name:sh(p) for p in sorted((shelf/'production/meshes').glob('Near*.obj'))},'actual_architecture_inputs':{p.name:sh(p) for p in sorted((shelf/'fixture/evaluated-wall').glob('*.obj'))},'shader_source_reconstruction_sha256':sh(orig),'local_emitter_linked_only_to':[o.name for o in receiver.objects],'unchanged_area_watts_and_material_gain':[float(t)for t in baseline_energy],'same_camera_xyz_m':list(ob.location),'fixed_crop_px':[sc.render.resolution_x,sc.render.resolution_y],'source_frames':rows}
(dst/'source-state-index.json').write_text(json.dumps(m,indent=2)+'\n')
