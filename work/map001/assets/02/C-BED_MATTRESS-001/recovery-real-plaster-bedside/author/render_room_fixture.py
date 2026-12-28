"""Real native-installed A-CORNER/INT plaster walls and actual original Mere, Tressa and Rook geometry. Blender Cycles CPU photo used for review only, not Godot pixels or a live-map room. Camera and studio datum are observation aids, not newly completed production assets."""
import sys,runpy,json,math,re
from pathlib import Path
import bpy
from mathutils import Vector
ix=sys.argv.index('--');root,bed=map(lambda v:Path(v).resolve(),sys.argv[ix+1:ix+3]);sys.argv=sys.argv[:ix+1]+[str(bed)]
g=runpy.run_path(str(bed/'author/render_actual.py'))
s,cam,eye,aim,make,tx,normal,area=(g[k] for k in ('s','cam','camera','aim','make','tx','normal','area'))
C=lambda p:Vector((p[0],-p[2],p[1]))
host=root/'host';wall=root/'proof/native-walls';defs=(root/'receiver/PF_Mere_ActualPlasterCorner_BedsideSet.tscn').read_text()
def transform(label):
 block=defs.split('[node name="'+label+'"')[1].split('[node')[0]
 def vals(k):
  m=re.search(r'^'+k+r' = Vector3\(([^)]+)\)',block,re.M)
  return tuple(map(float,m.group(1).split(','))) if m else (0,0,0)
 return C(vals('position')),vals('rotation')[1]
def pose(ob,which):
 tr,yaw=transform(which);ob.rotation_euler.z+=yaw;ob.location+=tr
def obj(p):
 before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(p.resolve()),forward_axis='NEGATIVE_Z',up_axis='Y')
 os=[x for x in set(bpy.data.objects)-before if x.type=='MESH'];assert os,p
 return os
for os in g['parts'].values():
 for ob in os:pose(ob,'Mere')
with bpy.data.libraries.load(str(root/'proof/tressa-materials-local-render-only.blend'),link=False) as (src,dst):
 dst.materials=[n for n in src.materials if n.startswith('Tressa original ')]
assert len(dst.materials)==4
for m in dst.materials:
 role=m.name.split(' ')[-1];p=host/f'Map001/Props/C-TABLE-004/meshes/SM_Tressa_R2_{role}_Near.obj'
 for ob in obj(p):ob.data.materials.clear();ob.data.materials.append(m);pose(ob,'Tressa')
rp=host/'Map001/Props/C-PLATE_CUP_BOTTLE-001';cup,bs,nt=make('Original native Rook glazed stoneware',(.3,.31,.31),.5)
nt.links.new(tx(nt,rp/'textures/RookMug_BaseColor.png','sRGB'),bs.inputs['Base Color']);nt.links.new(tx(nt,rp/'textures/RookMug_Roughness.png','Non-Color'),bs.inputs['Roughness']);normal(nt,tx(nt,rp/'textures/RookMug_NormalGL.png','Non-Color'),bs,1)
for ob in obj(rp/'meshes/SM_RookMug_Near.obj'):ob.data.materials.clear();ob.data.materials.append(cup);pose(ob,'Rook')
rows=json.load(open(wall/'native-actual-receiver-export.json'))['rows'];cache={}
for r in rows:
 key=(r['source_material'],r['native_material_name']);m=cache.get(key)
 if not m:
  m,bs,nt=make('Existing native '+(r['native_material_name'] or r['source_material']),tuple(r['base_color']),r['roughness']);bs.inputs['Metallic'].default_value=r['metallic'];ln=nt.links
  if r['texture'].get('albedo_texture'):
   p=lambda k:host/r['texture'][k].removeprefix('res://')
   col=tx(nt,p('albedo_texture'),'sRGB')
   # Keep the donor tint and AO; physically illuminated stage with its measured donor cavity map, not baked coloured contact shadows.
   if r['texture'].get('ao_texture'):
    mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.35;ln.new(col,mx.inputs[1]);ln.new(tx(nt,p('ao_texture'),'Non-Color'),mx.inputs[2]);col=mx.outputs[0]
   ln.new(col,bs.inputs['Base Color'])
   if r['texture'].get('roughness_texture'):ln.new(tx(nt,p('roughness_texture'),'Non-Color'),bs.inputs['Roughness'])
   if r['texture'].get('normal_texture'):normal(nt,tx(nt,p('normal_texture'),'Non-Color'),bs,1)
  cache[key]=m
 for ob in obj(wall/r['mesh']):
  ob.name=r['native_entity'].split('/Near/')[-1]+' (actual receiver)';ob.data.materials.clear();ob.data.materials.append(m)
for ob in list(bpy.data.objects):
 if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
area('Neutral open-side key',(-3.18,1.60,2.4),330,2.4,(1,.96,.89),(-.98,.76,.47))
area('Diffuse cool front return',(-.54,3.4,2.40),115,2.1,(.86,.91,1),(-.95,1.05,.35))
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.22
eye.location=C((-2.20,1.49,-3.59));aim(eye,C((-.95,.49,-.90)));cam.lens=39
s.cycles.samples=144;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.render.resolution_x=960;s.render.resolution_y=695
s.render.filepath=str(root/'previews/actual-plaster-bedside.png');bpy.ops.render.render(write_still=True)
print('ACTUAL_RECEIVER_SOURCE_PHOTO',len(rows),sum(r['triangles'] for r in rows),len(cache),s.render.filepath,flush=True)
