"""Full planar-normal cleanse on genuine registered geometry. Surface and flat twin have identical true stone boundaries. No texture, normal map, bump, cavity overlay, or foreground relighting between views."""
from pathlib import Path
import bpy,sys,runpy,os,json,hashlib,numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];root,host,surf,out=map(lambda v:Path(v).resolve(),args[:4]);out.mkdir(exist_ok=True,parents=True)
source=Path(__file__).with_name('render_two_courses.py');save=sys.argv[:];sys.argv=[str(source),'--',str(root),str(host),str(surf),str(out),'none'];src=runpy.run_path(str(source));sys.argv=save
sc=src['sc'];clay=src['clay'];sun=src['sun'];point=src['point'];camera=src['cam'];src['ret'].data.energy=3.;src['wr'].node_tree.nodes['Background'].inputs[1].default_value=.185
sun.location=(-3.05,-.51,1.81);point(sun,(.54,0,.13));sun.data.energy=3.05;sun.data.angle=.019
sc.cycles.samples=int(os.getenv('ORIEL_SAMPLES','70'));sc.cycles.adaptive_threshold=.016
for o in [src['wall'],src['sill'],src['fr'],src['seal']]:o.data.materials[0]=clay
near=src['C']['Near'];bpy.context.view_layer.update()
for o in near:o.data.materials[0]=clay
new=[];meta=[]
for o in near:
 coords=[o.matrix_world@v.co for v in o.data.vertices];arr=np.array(coords);before=list(np.quantile(-arr[arr[:,1]<-.015,1],[0,.01,.5,.99,1],method='nearest'));arr[arr[:,1]<-.015,1]=-.020
 polys=np.array([q.vertices[:] for q in o.data.polygons],np.int32);assert polys.shape[1]==3
 tr=arr[polys];area=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1);use=polys[area>1.e-14]
 m=bpy.data.meshes.new('Planar negative fresh topology and all normals recalculated');m.from_pydata(arr.tolist(),[],use.tolist());m.update();assert not m.has_custom_normals
 ob=bpy.data.objects.new('negative no stored split normals',m);sc.collection.objects.link(ob);ob.data.materials.append(clay);new.append(ob)
 ob.hide_render=True;meta.append(dict(original_depth_q_m=before,flat_front_minmax_m=[float(-arr[arr[:,1]<-.015,1].max()),float(-arr[arr[:,1]<-.015,1].min())],surviving_triangles=len(use),old_triangles=len(polys),prior_custom_normals_applied=False))
 # All flat tests truly have one face depth and actual reconstructed normals, not the previously imported per-corner normals.
cp=(.671,-.388,.227);at=(.489,-.016,.133);camera.location=cp;point(camera,at);src['cd'].lens=54;sc.render.resolution_x=740;sc.render.resolution_y=480
rows=[]
for tag,isflat in [('drafted-clay',False),('verified-planar-negative',True)]:
 for o in near:o.hide_render=isflat
 for o in new:o.hide_render=not isflat
 sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True);f=Path(sc.render.filepath);rows.append(dict(file=f.name,bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()));print('CLAY_R11',tag,flush=True)
(out/'rig-receipt.json').write_text(json.dumps(dict(renderer=bpy.app.version_string+' Cycles CPU',source='Editable registered Near source solids only; same camera/light. Flat twin all native polygon coordinates retained except local +Z front replaced by exactly 20mm. Zero-area triangles discarded; all render normals recalculated: NO normal map/custom split normals. Original protected A-WALL-006 body/sill/frames are gray context for both captures.',camera=cp,target=at,lens=54,light=list(sun.location),incidence_to_front_plane_deg=float(np.degrees(np.arcsin(.51/np.linalg.norm([3.59,.51,1.68])))),objects=meta,frames=rows),indent=2)+'\n')
