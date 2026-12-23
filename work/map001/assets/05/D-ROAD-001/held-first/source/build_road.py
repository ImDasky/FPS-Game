"""D-ROAD-001 modular original Godot road grade. Open pavement edges intentionally mate."""
from pathlib import Path
import json,bpy,bmesh,numpy as np,math
root=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
h=np.load(root/'source'/'height-filtered.npy');raw=np.load(root/'source'/'height-original.npy')
def sample(a,x,y,period=2.5):
 fx=(x/period%1)*(a.shape[1]-1);fy=(1-y/period%1)*(a.shape[0]-1);i=int(fx);j=int(fy);u=fx-i;v=fy-j
 return float((1-u)*(1-v)*a[j,i]+u*(1-v)*a[j,min(i+1,a.shape[1]-1)]+(1-u)*v*a[min(j+1,a.shape[0]-1),i]+u*v*a[min(j+1,a.shape[0]-1),min(i+1,a.shape[1]-1)])
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def grade(x,y):
 # Real lowpass source height, authored max ~2.3mm, roll smoothly to canonical zero elevation near each snap edge.
 # Interior micro-pore source height retained for true close coupon; runtime mesh doesn't double fine normal-map relief.
 margin=min(x,8-x,y,4-y)
 taper=smooth((margin-.12)/.23)
 # Small localized settlement in a used carriageway, not a terrain slope or noise field.
 crown=.0012*(1-((x-4)/4)**2)
 wear=-.0021*math.exp(-((x-1.65)/.48)**2)-.0017*math.exp(-((x-5.65)/.58)**2)
 # A soft shallow repaired-area depression, no prominent repeated crack or obstacle.
 settle=-.00135*math.exp(-((x-3.1)/.74)**2-((y-2.35)/.83)**2)
 return taper*max(-.003,min(.002,crown+wear+settle+.008*(sample(h,x,y)-.567)))
def material():
 m=bpy.data.materials.new('MAT_URB_Road_Asphalt_D033');m.use_nodes=True;m.use_backface_culling=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0
 pos=n.new('ShaderNodeNewGeometry')
 scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.4;l.new(pos.outputs['Position'],scale.inputs[0])
 for role,target,space in [('Color','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
  t=n.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(root/'maps'/f'Asphalt033_2K-PNG_{role}.png'));t.image.colorspace_settings.name=space;t.extension='REPEAT';l.new(scale.outputs['Vector'],t.inputs['Vector'])
  if role=='NormalGL':
   nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.75;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
  else:l.new(t.outputs['Color'],bs.inputs[target])
 return m
mat=material()
def mesh(name,xs,ys,col,fn=grade,mat=mat):
 w=len(xs);v=[(x,y,fn(x,y)) for y in ys for x in xs];f=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(ys)-1) for i in range(w-1)]
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();uv=m.uv_layers.new(name='2.5m metre-local witness; native world projection override')
 for lp in m.loops:
  co=m.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(co.x/2.5,co.y/2.5)
 for p in m.polygons:p.use_smooth=True
 m.materials.append(mat);o=bpy.data.objects.new(name,m);col.objects.link(o)
 return o
def col(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
near=mesh('Road_Near',np.linspace(0,8,81),np.linspace(0,4,41),col('LOD0_EDITABLE_NEAR'))
far=mesh('Road_Far',np.linspace(0,8,41),np.linspace(0,4,21),col('LOD1_EDITABLE_FAR'))
# 0.4×0.4m separately editable true microgeometry source witness, not shipped as an entire-road tessellation claim.
clay=bpy.data.materials.new('Clay no maps');clay.diffuse_color=(.48,.48,.48,1);clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.48,.48,.48,1)
coupon=mesh('Road height coupon 1.33mm pitch',np.linspace(.6,1.0,301),np.linspace(.6,1.0,301),col('REVIEW_COUPON_ONLY'),lambda x,y:max(-.003,min(.003,.008*(sample(raw,x,y)-.567))),clay)
coupon.hide_render=True;coupon.hide_set(True)
def check(o):
 m=o.data;m.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(m);bad=sum(len(e.link_faces)>2 for e in bm.edges);boundary=sum(e.is_boundary for e in bm.edges);bm.free()
 edge=[abs(v.co.z) for v in m.vertices if min(v.co.x,8-v.co.x,v.co.y,4-v.co.y)<.001]
 return {'triangles':len(m.loop_triangles),'nonmanifold_except_intentional_boundary':bad,'boundary_edges':boundary,'seam_height_abs_max_m':max(edge) if edge else None,'height_range_m':[min(v.co.z for v in m.vertices),max(v.co.z for v in m.vertices)]}
receipt={'near':check(near),'far':check(far),'coupon':{'pitch_mm':400/300,'mesh_triangles':180000,'z_range_m':[min(v.co.z for v in coupon.data.vertices),max(v.co.z for v in coupon.data.vertices)]},'source':'Asphalt033 vendor CC0 surface photogrammetry nominal 2.5m, SHA 328e272fc88da733d86f3598c119140519d4caf0d965b05a789cf287802af9d4','geometry':'authored amplitude bounded, not vendor measured; road near .1m and far .2m grids, canonical 0m edges, interior low-passed source undulations and small authored shallow settlement/crown; true 1.33mm micro-coupon separate; source physical grade not entire-sheet micro-tessellation','native_pivot':'x=0..8, y vertical bounded -3/+2mm, z=0..-4; grade starts at zero; lower-left outside datum; same XY modular edges zero.'}
# glTF local UV material export witness only; native prefab uses explicit world-space StandardMaterial3D override at 0.4.
for o,filename in [(near,'D-ROAD-001-Near.glb'),(far,'D-ROAD-001-Far.glb')]:
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 # Use local UV mapping during export because standard GLB cannot express world-space Blender Position nodes.
 inputs=mat.node_tree.nodes;links=mat.node_tree.links
 for t in [x for x in inputs if x.bl_idname=='ShaderNodeTexImage']:
  for link in list(t.inputs['Vector'].links):links.remove(link)
 bpy.ops.export_scene.gltf(filepath=str(root/'production'/filename),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_normals=True,export_texcoords=True,export_tangents=True,export_materials="NONE")
 for t in [x for x in inputs if x.bl_idname=='ShaderNodeTexImage']:links.new(inputs['Vector Math'].outputs['Vector'],t.inputs['Vector'])
far.hide_render=True;far.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'D-ROAD-001-Editable.blend'))
(root/'evidence'/'mesh-source.json').write_text(json.dumps(receipt,indent=2));print(receipt)
