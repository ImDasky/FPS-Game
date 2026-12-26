"""Camera/object ray masks on the same source geometry. Not inferred manually
from luminance, so an occluded optic is reported as occluded."""
from pathlib import Path
import bpy,json,sys,hashlib,numpy as np
from mathutils import Vector
src=Path(__file__).with_name('render_sorel_study.py');ctx={'__file__':str(src),'__name__':'exact_camera_and_receiver'};exec(compile(src.read_text().split('rows=[]',1)[0],str(src),'exec'),ctx)
sc=ctx['sc'];cam=ctx['ob'];dst=ctx['dst'];models=ctx['ctx']['models'];optic={o.name for o,i in models if i==3};hardware={o.name for o,i in models};recv={o.name for o in ctx['receiver'].objects}
stats={}
for label,loc,target in [('matched',None,None),('under',(1.18,-.29,1.47),(1.06,-.101,1.795))]:
 if loc:ctx['ctx']['camera'](loc,target)
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();wh=(sc.render.resolution_x,sc.render.resolution_y);half=cam.calc_matrix_camera(g,x=wh[0],y=wh[1]).inverted();rot=cam.matrix_world.to_3x3();origin=cam.matrix_world.translation;stride=2 if label=='matched' else 4
 res=np.zeros((wh[1]//stride,wh[0]//stride),np.uint8)
 for y in range(res.shape[0]):
  for x in range(res.shape[1]):
   pix=Vector((2*(stride*x+.5)/wh[0]-1,1-2*(stride*y+.5)/wh[1],-1.,1.));p=half@pix;d=(rot@p.xyz).normalized();h,loc_,_,idx,o,mat=sc.ray_cast(g,origin,d,distance=10.)
   if h:res[y,x]=3 if o.name in optic else 2 if o.name in hardware else 1 if o.name in recv else 0
 np.save(dst/(label+'-primary-rays.npy'),res)
 stats[label]={'pixel_adjacent_stride':stride,'slot_labels':{'1':'original array-light receiver class','2':'physical housing except optic','3':'actual lens frontmost geometry'},'pixel_counts':{str(i):int(np.sum(res==i)) for i in range(4)},'sample_array_sha256':hashlib.sha256((dst/(label+'-primary-rays.npy')).read_bytes()).hexdigest(),'camera_at':list(cam.location)}
(dst/'actual-projection-check.json').write_text(json.dumps(stats,indent=2)+'\n');print(stats)
