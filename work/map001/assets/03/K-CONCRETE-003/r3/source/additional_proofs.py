"""Supplementary evidence using actual Godot 4.8 native imports, rendered by Blender CPU.
A four-tile publication is intentionally not de-repeated, and the optical sphere is NOT a
new concrete mesh or a substitute for the genuine wall face. No hand-edited proof pixels."""
import sys,runpy,json,hashlib,math
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]).resolve();cap=Path(argv[1]).resolve();subset=set(argv[2:] or ['08','09','10','11'])
sys.argv=['blender','--',str(root),str(cap),'SUPPLEMENT_ONLY']
g=runpy.run_path(str(root/'source/render_native.py'),run_name='__main__')
globals().update({k:g[k] for k in ['bpy','np','Vector','sc','cam','visible','camera','lighting','parts','nearMat','farMat','flatMat','cut','proof','h','move','rownorm','read','env','sunD']})
results={}
def record(id,name,src,desc,loc,tar,lens,light):
 if id not in subset:return
 f=proof/(name+'.png');sc.render.filepath=str(f);camera(loc,tar,lens);lighting(light);bpy.ops.render.render(write_still=True)
 results[name]={'sha256':h(f),'bytes':f.stat().st_size,'source':'Blender 4.3.2 Cycles CPU; native Godot 4.8 geometry/UV/normals; not Godot GPU/map pixels.',
 'source_mesh':src,'scope':desc,'camera_m':list(loc),'look_at_m':list(tar),'focal_length_mm':lens,'light':light,'max_path_samples':sc.cycles.samples,'resolution_px':[sc.render.resolution_x,sc.render.resolution_y]}
 m=proof/'additional-frames.json';a=json.loads(m.read_text()) if m.exists() else {};a.update(results);m.write_text(json.dumps(a,indent=2)+'\n');print('FROZEN',name,results[name]['sha256'],flush=True)
added=[]
if '08' in subset:
 visible('Near',False)
 # Lower left original native near; others share source arrays from the two actually imported tiers.
 for t,x,z in [('Far',.768,0),('Far',0,.512),('Near',.768,.512)]:
  for j,orig in enumerate(parts[t]):
   ob=orig.copy();ob.data=orig.data;ob.name='Registered_'+t+str(j)+str(x)+str(z);sc.collection.objects.link(ob);ob.location=(x,0,z);ob.hide_render=False;added.append(ob)
 record('08','08-actual-four-adjoining-panels','2 × Near + 2 × Far, canonical tiles',
 'Four actual identical-skin 768×512 mm instances arranged checkerwise by LOD. No UV phasing, tint variation, retouching, cover or repeat suppression. Intended to expose real larger-scale repeat behavior.',(.785,-1.65,.615),(.768,0,.512),33,'neutral')
 for ob in added:ob.hide_render=True
if '09' in subset:
 visible('FlatControl',False)
 record('09','09-coated-flat-optical-control','FlatControl with production flat/full tangent optics','Same close camera and lighting as 02; coated flat negative, not uniform clay and not a displaced wall.',(.232,-.175,.470),(.265,0,.397),38,'rake')
if subset.intersection(('10','11')):
 for obs in parts.values():
  for ob in obs:ob.hide_render=True
 vs=move(read('Sphere',0,'xyz.f32','<f4',3));ns=rownorm(move(read('Sphere',0,'norm.f32','<f4',3)));uv=read('Sphere',0,'uv.f32','<f4',2).copy();uv[:,1]=1.-uv[:,1];f=read('Sphere',0,'tri.i32','<i4',3).copy()
 A=vs[f[:,1]]-vs[f[:,0]];B=vs[f[:,2]]-vs[f[:,0]];neg=np.einsum('ij,ij->i',np.cross(A,B),ns[f].mean(axis=1))<0;f[neg]=f[neg][:,::-1]
 me=bpy.data.meshes.new('Native equator-registered optical witness');me.from_pydata(vs.tolist(),[],f.tolist());me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool));me.update()
 loop=f.ravel();assert len(loop)==len(me.loops);ly=me.uv_layers.new(name='SourceUV');ly.data.foreach_set('uv',uv[loop].ravel());me.normals_split_custom_set(ns[loop].tolist());me.update()
 sphere=bpy.data.objects.new('Actual native sphere optical test',me);sc.collection.objects.link(sphere);me.materials.append(flatMat)
 rec=json.loads((cap/'sphere-native.json').read_text());assert rec['triangles']==len(f) and rec['vertices']==len(vs) and rec['native_meridian_uv_scale']==.75
 for id,name,light in [('10','10-godot-sphere-neutral','neutral'),('11','11-godot-sphere-rake','rake')]:
  record(id,name,'Godot SphereMesh plus actual production Flat material','Material response only; equator physical 768 mm circumference, UV compresses at poles. This display mesh contains no board-profile displacement.',(.103,-.462,.085),(0,0,0),43,light)
