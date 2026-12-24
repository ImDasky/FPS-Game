from pathlib import Path
import bpy,sys,json
from mathutils import Vector
r=Path(__file__).resolve().parents[1];builder=r/'author/render.py';src=builder.read_text().split('s.render.filepath=str(ev/')[0]
sys.argv=[builder.name,'beauty'];g={'__file__':str(builder),'__name__':'__main__'};exec(compile(src,str(builder),'exec'),g)
s=g['s'];o=g['co'];bpy.context.view_layer.update()
frame=g['cam'].view_frame(scene=s);x0,x1=min(a.x for a in frame),max(a.x for a in frame);y0,y1=min(a.y for a in frame),max(a.y for a in frame)
deps=bpy.context.evaluated_depsgraph_get();rows=[]
for py in (204,208,214,219):
 for px in [200,202,203,204,205,207]:
  x=x0+(x1-x0)*(px+.5)/768;y=y1-(y1-y0)*(py+.5)/768
  v=o.matrix_world.to_quaternion()@Vector((x,y,frame[0].z)).normalized()
  hit,pos,no,fi,ob,mt=s.ray_cast(deps,o.location,v)
  rows.append({'pixel':[px,py],'hit':ob.name if ob else None,'face_index':fi,'native_mm':[round(pos.x*1000,3),round(pos.z*1000,3),round(-pos.y*1000,3)],'native_camera_mm':[round(o.location.x*1000,3),round(o.location.z*1000,3),round(-o.location.y*1000,3)],'native_direction':[round(v.x,7),round(v.z,7),round(-v.y,7)]})
f=r/'proof/mouth-oblique-rays.json';f.write_text(json.dumps({'scope':'Actual Blender scene BVH rays from beauty camera. Object.hit vs separate receiving Plane only.','rows':rows},indent=2)+'\n');print([(q['pixel'],q['hit'],q['native_mm']) for q in rows])
