"""Actual overhead complete metric witness for R1.1 only, using the original pinned render logic. Blender -b -Y --python this_file.py -- render scale. Same source/receiver/cache env as the R1.1 source renderer. Unlike the first diagonal scale close-up, every corner of every rule segment must project fully inside the actual orthographic image and all three props must fit.
"""
from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parents[1];base=p.parent/'r1/author';src=base/'render.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==json.loads((p/'author/base-code-pins.json').read_text())['render.py'];s=src.read_text()
def patch(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
patch("P/'author/dependency-pins.json'","P.parent/'r1/author/dependency-pins.json'")
patch("out=P/'proof/visual';","out=P/'proof/scale-witness';out.mkdir(exist_ok=True);")
patch("ledgerfile=P/'proof/camera-ledger.json'","ledger['scale']['projection']='ORTHO';ledger['scale']['orthographic_width_m']=.55;ledger['scale']['image']='proof/scale-witness/scale.jpg';ledgerfile=P/'proof/scale-witness-ledger.json'")
patch(' ledger={}\n', ''' poses['scale']=((-.024,-.024,.8),(-.024,-.024,0),35);cam.data.type='ORTHO';cam.data.ortho_scale=.55;s.render.resolution_x=720;s.render.resolution_y=485;s.render.image_settings.quality=82;s.cycles.samples=72
 ledger={}
''')
patch("path=out/(label+'.jpg');s.render.filepath=str(path);",'''from bpy_extras.object_utils import world_to_camera_view
  bpy.context.view_layer.update();bounds={}
  for entity in bars+list(obj.values()):
   # Exact worldspace eight-corner conservative box for each real source object and each real physical ruler segment.
   frame=[world_to_camera_view(s,cam,entity.matrix_world@Vector(c))for c in entity.bound_box];xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);assert not entity.hide_render and .025<xmin<=xmax<.975 and .025<ymin<=ymax<.975,(entity.name,xmin,xmax,ymin,ymax)
   bounds[entity.name]=[xmin,xmax,ymin,ymax]
  assert len(bounds)==13;bp=P/'proof/scale-witness-metrics.json';bp.write_text(json.dumps({'projection':'Blender actual metric orthographic','width_m':cam.data.ortho_scale,'resolution':[s.render.resolution_x,s.render.resolution_y],'rule_m_by_segment':[o.dimensions.x for o in bars],'full_rule_m':sum(o.dimensions.x for o in bars),'orthographic_rule_width_px':sum(o.dimensions.x for o in bars)/cam.data.ortho_scale*s.render.resolution_x,'all_13_source_bbox_corner_sets_inside_actual_camera_with_margin_2_5_percent':True,'normalized_camera_bounds':bounds},indent=2)+'\\n')
  path=out/(label+'.jpg');s.render.filepath=str(path);''')
exec(compile(s,str(src),'exec'),{'__name__':'__main__','__file__':str(p/'author/render.py')})
