"""Controlled real-geometry diagnostic, not native game pixels. Same Ridgemere R1.2 model, glass, camera,
sampling and materials throughout. Compare converged raw source to guided CPU denoise from same samples.
Exterior review lights are not visible studio rectangles; this matches the native fixture's sun+sky concept only."""
from pathlib import Path
import os,sys,hashlib
args=sys.argv[sys.argv.index('--')+1:];ref=Path(args[0]);s=ref.read_text();assert hashlib.sha256(s.encode()).hexdigest()=='a677421123dc85d2795cfe3f51b580cd368dc30b749cb0a01a74f59b76115bd9'
s=s.replace('sc.render.resolution_x=900;sc.render.resolution_y=572','sc.render.resolution_x=640;sc.render.resolution_y=406').replace('sc.render.threads=3','sc.render.threads=2')
beg=s.index("area('Outdoor daylight soft sky'");end=s.index('sun=bpy.data.lights',beg)
s=s[:beg]+"""# Native fixture has a directional daylight and an interior warm source, not a visible studio softbox.
lamp=bpy.data.lights.new('Interior practical-return proof point','POINT');lamp.energy=30.;lamp.color=(1.,.74,.51);lamp.shadow_soft_size=.12
lp=bpy.data.objects.new('Warm room return',lamp);sc.collection.objects.link(lp);lp.location=xyz((3.12,2.34,-2.65))
bg=sc.world.node_tree.nodes['Background'];nt=sc.world.node_tree;g=nt.nodes.new('ShaderNodeTexCoord');spt=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Normal'],spt.inputs[0])
rmp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(spt.outputs['Z'],rmp.inputs[0]);rmp.color_ramp.interpolation='EASE';rmp.color_ramp.elements[0].position=0.;rmp.color_ramp.elements[0].color=(.68,.72,.76,1.);rmp.color_ramp.elements[1].position=.78;rmp.color_ramp.elements[1].color=(.25,.41,.65,1.);nt.links.new(rmp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.50
"""+s[end:]
s=s.replace("dest=out/(mode+'.png');", """sc.cycles.use_denoising=False;sc.view_layers[0].cycles.denoising_store_passes=True
sc.use_nodes=True;nd=sc.node_tree;rl=nd.nodes.get('Render Layers');com=nd.nodes.get('Composite')
raw=nd.nodes.new('CompositorNodeOutputFile');raw.format.file_format='PNG';raw.base_path=str(out.resolve());raw.file_slots[0].path=mode+'-same-samples-raw';nd.links.new(rl.outputs['Image'],raw.inputs[0])
dn=nd.nodes.new('CompositorNodeDenoise');dn.use_hdr=True;nd.links.new(rl.outputs['Image'],dn.inputs['Image']);nd.links.new(rl.outputs['Denoising Normal'],dn.inputs['Normal']);nd.links.new(rl.outputs['Denoising Albedo'],dn.inputs['Albedo']);dn.prefilter='ACCURATE';nd.links.new(dn.outputs[0],com.inputs[0])
dest=out/(mode+'-cpu-guided.png');""")
s=s.replace("'A-WALL-007 Ridgemere R1 original'","'A-WALL-007 exact R1.2; native-style light rig visual control, CPU denoise and unaltered raw written from same samples'")
sys.argv=['blender','--']+args[1:];exec(compile(s,str(ref),'exec'),{'__name__':'__main__','__file__':str(ref)})
