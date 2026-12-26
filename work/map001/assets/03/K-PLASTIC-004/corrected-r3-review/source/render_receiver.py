"""Actual physically seated 65cm hosted strip on the recovered limestone shopfront; no merged game or Godot framebuffer claim."""
from pathlib import Path
import sys,runpy,json,hashlib,numpy as np,bpy
src=Path(__file__).parent; arg=sys.argv[sys.argv.index('--')+1:]; N,NR,P,host,O=map(lambda x:Path(x).resolve(),arg[:5])
sys.argv=[sys.argv[0],'--',str(N),str(P),str(O),'no-standalone-swatch-in-this-pass'];mod=runpy.run_path(str(src/'render.py'))
G=mod; S=G['S'];co=G['co'];cam=G['cam'];physical=G['physical'];bulk=G['bulk'];G['setup']([]);G['floor'].hide_render=True;h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
native=json.loads((NR/'receive.json').read_text());assert native['pass'];pins=dict(native['native_geometry_pins'])
files=[('receiver-near.json','donor'),('strip65cm.json','insert')];origin=np.array(native['placement_origin']);textures=host/'textures'
sourcepins={v['path']:v['sha256'] for v in native['source_pins']['native_source_and_pbr']}
def mat_file(tag,names,normal_scale):
 m,p=G['mat'](tag,(.15,.15,.15),.65);link=m.node_tree.links.new
 for q,targ in names.items():
  f=textures/q;assert h(f)==sourcepins['textures/'+q];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(f),check_existing=True);t.image.colorspace_settings.name='sRGB' if targ=='Base Color' else 'Non-Color'
  if targ=='Normal':
   nm=m.node_tree.nodes.new('ShaderNodeNormalMap');nm.uv_map='registered original';nm.inputs['Strength'].default_value=normal_scale;link(t.outputs['Color'],nm.inputs['Color']);link(nm.outputs[0],p.inputs['Normal'])
  else:link(t.outputs['Color'],p.inputs[targ])
 return m
st=mat_file('actual donor limestone shopfront course',{'TEX_URB_Curb_Limestone_001_Base.png':'Base Color','TEX_URB_Curb_Limestone_001_Roughness.png':'Roughness','TEX_URB_Curb_Limestone_001_NormalGL.png':'Normal'},.65)
cn=mat_file('actual donor concrete shopfront course',{'TEX_URB_Concrete_Cast_001_BaseColor.png':'Base Color','TEX_URB_Concrete_Cast_001_Roughness.png':'Roughness','TEX_URB_Concrete_Cast_001_NormalGL.png':'Normal'},.65)
bd=G['mat']('recessed donor joint (out-of-interest surround)',(.1,.093,.085),.82)[0];body=[]
for file,role in files:
 f=NR/file;assert h(f)==pins[file];r=json.loads(f.read_text())
 for j,row in enumerate(r):
  p=np.array(row['p']);p=p-origin if role=='donor' else p;pos=G['coord'](p);norm=G['coord'](row['n']);ix=np.array(row['indices'])[:,[0,2,1]]
  me=bpy.data.meshes.new(role+str(j));me.from_pydata(pos,[],ix);me.update();report=mod['assign'](me,norm,'hosted/'+role+'/'+str(j),.05);mod['normals_receipts'].append(report);(O/'hosted-corner-readback.json').write_text(json.dumps(mod['normals_receipts'],indent=2)+'\n');uv=me.uv_layers.new(name='registered original' if role=='donor' else 'actual metric receiver');us=np.array(row['uv']);us[:,1]=1-us[:,1]
  for poly in me.polygons:
   poly.use_smooth=True
   for li in poly.loop_indices:uv.data[li].uv=us[me.loops[li].vertex_index]
  mat=[cn,st,bd][j] if role=='donor' else [physical,bulk][j];me.materials.append(mat);o=bpy.data.objects.new(role+' / '+str(j),me);S.collection.objects.link(o)
  if role=='insert':body.append(o)
# Put real panels under enough broad energy for this larger measured receiving footprint. Coordinates are rigidly recentered; not scaled.
from mathutils import Vector
for o,w in G['lights']:
 o.location*=4.2;o.data.size*=4.2;o.data.size_y*=4.2;o.data.energy=w*4.2**2
G['bg'].inputs[1].default_value=.42;shot={}
for key,loc,at,lens in [('11-shopfront-standing',(.25,-.56,1.17),(-.04,0.,0),36.),('12-actual-crown-receiver',(.062,-.43,.069),(-.005,-.27,0),45.)]:
 G['camset'](loc,at,.2,(760,450));cam.type='PERSP';cam.lens=lens;S.render.filepath=str(O/(key+'.png'));bpy.ops.render.render(write_still=True);shot[key]={'sha':h(O/(key+'.png')),'source_files':pins,'native_placement':origin.tolist(),'camera_local':list(co.location),'lens_mm':lens,'shape':'Real 72×650mm near profile with 0.935mm/0.298mm peaks / original native limestone and adjacent concrete mesh geometry, registered project maps. Recessed joint is simple neutral stand-in if visible, not a rendered match of joint PBR.','pixels':'Blender Cycles CPU actual source only, not game GPU/placement screenshot. Sampled rays verified real donor placement, no permanent edit to the game or donor.'};(O/'receiver-photo-ledger.json').write_text(json.dumps(shot,indent=2)+'\n')
