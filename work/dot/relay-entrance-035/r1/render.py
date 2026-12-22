"""Capture both controls from a saved fixture; never write a .blend. All Poses remain fixed across each pair."""
import argparse,bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
def run():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);p.add_argument('--views',nargs='+',default=['reach-left','reach-right','reach-finish','v7-left','v7-right','v7-raking','right-raking'])
    p.add_argument('--width',type=int,default=960);p.add_argument('--samples',type=int,default=24)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);sys.path.insert(0,str(Path(__file__).resolve().parent))
    import junction as J
    s=bpy.context.scene;h=J.host_for(J.fixture_collection());target=Vector((2.735,-.1115,1.177))
    if s.name!='05 / Isolated control pier' or h.modifiers.get(J.MOD) is None:raise ValueError('Wrong fixture')
    def cam(name):
        if name=='right-raking':
            if 'FORM / right-raking' not in s.objects:
                src=s.objects['FORM / v7 raking'];o=src.copy();o.data=src.data.copy();o.name='FORM / right-raking';s.collection.objects.link(o)
                o.location=target+Vector((.618,-.238,.112))
                o.rotation_euler=(target+Vector((.076,0,-.006))-o.location).to_track_quat('-Z','Y').to_euler()
            return s.objects['FORM / right-raking']
        return s.objects['FORM / '+('reach' if name.startswith('reach') else 'section' if name.startswith('section') else 'v7 raking' if name=='v7-raking' else '05 Detail' if name=='original-detail' else 'v7 main')]
    a.out.mkdir(exist_ok=True,parents=True);s.cycles.samples=a.samples;s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*.625)
    s.render.use_persistent_data=True;s.cycles.use_denoising=False
    for name in a.views:
        is_lab=name.startswith('lab-')
        if is_lab:
            # The machinery casts shade in the actual facade. The section rig holds out everything except
            # the original cast-aggregate batch and bedding on BOTH sides of a controlled comparison.
            for obj in J.fixture_collection().objects:
                keep=obj==h or (obj.type=='MESH' and any(m and m.name=='Forge / Bedding' for m in obj.data.materials))
                obj.hide_render=not keep
        else:
            for obj in J.fixture_collection().objects:obj.hide_render=False
        cname={'lab-left':'v7-left','lab-right':'v7-right','lab-rake':'v7-raking'}.get(name,name)
        s.camera=cam(cname);lamp=s.objects['FORM / v7 key'];lamp.location=target+Vector((1.8 if 'right' in name and name!='right-raking' else -1.8,-.82,1.45))
        lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
        material=('finish' in name);s.view_layers[0].material_override=None if material else bpy.data.materials['FORM / Neutral']
        for state in ['stock','candidate']:
            J.switch(h,state=='candidate')
            out=a.out/(name+'-'+state+'.png')
            if out.exists():raise ValueError('Use a fresh output; will not replace '+str(out))
            s.render.filepath=str(out)
            bpy.ops.render.render(write_still=True)
            print('CAPTURED',out.name,'camera',s.camera.name,'material','original' if material else 'neutral','samples',a.samples,flush=True)
if __name__=='__main__':run()
