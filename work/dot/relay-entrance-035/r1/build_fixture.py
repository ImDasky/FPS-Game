"""Build only the pinned site-05 exterior facade; never rebuild into the source repo.
One instance, no surrounding Relay world. The placement is in original world metres."""
import argparse, hashlib, json, sys
from pathlib import Path
import bpy
def entry():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);repo=a.repo.resolve();out=a.out.resolve()
    this=Path(__file__).resolve().parent
    pins={'Range/build.py':'ecba2a8029e1853eb4e5a70b8694a1e7bdf0fa6bcf3b2bc08498d9fe13e26095','Range/walls.py':'55cc46a7e0aaf69873cef75b24afbd1470580abd5306101d94f5b00aad2a4116','Range/botany.py':'80937673599341eb4adbfbc48b83a83858f71b072d4ab5a58cdee1bbb04c0965','Range/land.py':'44bc7fb253410d62d5d8c712d75ad1e8b755ffda9b09423937612832d330f90c','Workshop/common.py':'8ec92c509e29bf8db999db4d5e620643c71c7eed3c84b9cd239e1dcb45c1d3ed','Workshop/kit.py':'cce60a3b27af5ee930e01e65ac436ea661b47c2a5916e4476574d5b7ecd62de0'}
    for name,digest in pins.items():
        assert hashlib.sha256((repo/name).read_bytes()).hexdigest()==digest,(name,'Source pin changed')
    if list(out.glob('*.blend')):raise RuntimeError('Use a new output directory, not an old fixture.')
    out.mkdir(exist_ok=True,parents=True)
    # All geometry before Facade is replayed to consume the same seeded PRNG sequence.
    # Forge assets are not referenced in those stages. Do not load the separate Forge fixture.
    # The source's original writes / later settings are deliberately excluded at this boundary.
    f=repo/'Range/build.py';source=f.read_text()
    source=source[:source.index('with bpy.data.libraries.load')]+source[source.index('catalog={}'):]
    read='def read(k):exec(compile((P/(k+\'.py\')).read_text(),k,\'exec\'),globals())'
    assert read in source
    source=source.replace(read,"def read(k):\n txt=(P/(k+'.py')).read_text()\n if k=='walls':txt=txt[:txt.index(\"one('Facade')\")+len(\"one('Facade')\")]\n exec(compile(txt,k,'exec'),globals())")
    source=source[:source.index(" for module in ('botany','land','walls'")]+" for module in ('botany','land','walls'):read(module)\n"
    sys.argv=['build','--','05'];g={'__file__':str(f),'__name__':'__main__'}
    exec(compile(source,'original 05 generator through one(Facade)','exec'),g)
    sys.path.insert(0,str(this));import junction as J
    sc=bpy.context.scene;c=J.fixture_collection();instance=next(o for o in sc.objects if o.instance_collection==c)
    for o in list(sc.objects):
        if o!=instance:bpy.data.objects.remove(o,do_unlink=True)
    for other in list(bpy.data.collections):
        if other!=c:
            if other.asset_data:other.asset_clear()
            other.use_fake_user=False
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    assert len(c.objects)==31
    assert sum(len(o.data.polygons) for o in c.objects if o.type=='MESH')==2928
    host,cutter=J.install(sc);J.switch(host,True)
    from mathutils import Vector
    T=(2.735,-.1115,1.177);delta=Vector(T)-Vector((.864,0,1.60))
    # Use the same offsets and optics as the v7 rig. Only translation is applied between subjects.
    def cam(n,p,t,lens):
        d=bpy.data.cameras.new(n);d.lens=lens;d.clip_start=.005;d.clip_end=100
        o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=p
        o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();return o
    main=cam('FORM / v7 main',Vector((1.313,-1.22,1.776))+delta,T,61)
    cam('FORM / v7 raking',Vector((.246,-.238,1.712))+delta,Vector((.788,0,1.594))+delta,86)
    cam('FORM / reach',(2.981,-.650,1.343),(2.662,-.115,1.198),54)
    cam('FORM / 05 Detail',(.624,-1.783,1.480),(2.203,0,1.390),37)
    # An oblique, left-of-joint view for the side of the return. Raking rig above remains unaltered.
    cam('FORM / section',(2.874,-.338,1.225),(2.731,-.1075,1.177),80)
    d=bpy.data.lights.new('FORM / v7 key','SUN');d.energy=7.25;d.angle=0.13962634015954636;d.color=(1,.847,.706)
    lamp=bpy.data.objects.new(d.name,d);sc.collection.objects.link(lamp)
    lamp.location=Vector(T)+Vector((-1.8,-.82,1.45));lamp.rotation_euler=(Vector(T)-lamp.location).to_track_quat('-Z','Y').to_euler()
    clay=bpy.data.materials.new('FORM / Neutral');clay.use_nodes=True;bs=clay.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.32,.32,.32,1);bs.inputs['Roughness'].default_value=.9;clay.use_fake_user=True
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.seed=44;sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=2
    sc.world=bpy.data.worlds.new('FORM / v7 sky fill');sc.world.color=(.44,.53,.68)
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0
    sc.camera=main;sc.view_layers[0].material_override=clay;sc.render.resolution_percentage=100
    sc.render.resolution_x=960;sc.render.resolution_y=600
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
    sc['scope']='Original site-05 facade only, reconstructed from exact pinned generator through Facade. Not the reopened Relay scene.'
    sc['source_commit']=J.BASE_COMMIT;sc['case_id']='05-PJ-01';sc.name='05 / Isolated control pier'
    sc.render.filepath='//candidate.png';bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'relay-arris-fixture.blend'),compress=True)
    print('fixture',str(out/'relay-arris-fixture.blend'),host.name,cutter.name)
if __name__=='__main__':entry()
