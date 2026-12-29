"""Same exact original editable source with only unique cast roughness image replaced."""
from pathlib import Path
import sys,bpy,json,hashlib
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();s=bpy.context.scene
asset=R/'production/Map001/Props/B-STREETLIGHT-003/revisions/r1_1'
src=asset/'textures/Brookmere_CastPaint_DirectionalBiasCorrected_Roughness.png'
before=[o for o in bpy.data.objects if o.type=='MESH'];assert len(before)==16 and sum(len(x.data.polygons)for x in before)==7584
mat=bpy.data.materials['Brookmere | cast'];nodes=mat.node_tree.nodes
matches=[n for n in nodes if n.type=='TEX_IMAGE' and n.image.name=='Brookmere_WeatheredSatinCast_Registered_Roughness.png'];assert len(matches)==1
old=matches[0].image
new=bpy.data.images.load(str(src),check_existing=True);new.colorspace_settings.name='Non-Color';new.pack();new.filepath='//production/Map001/Props/B-STREETLIGHT-003/revisions/r1_1/textures/'+src.name
matches[0].image=new
s['scope']='Original passive wall fixture R1.1; same geometry and material paths except cast paint directional roughness correction. No active lighting.'
out=R/'Brookmere_Lane_Actual_CastPaint_R1-1.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('BROOKMERE_R11_ACTUAL_EDITABLE',len(before),sum(len(x.data.polygons)for x in before),new.name,flush=True)
