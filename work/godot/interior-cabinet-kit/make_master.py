"""Construct the one portable, floor-centered kit master from pinned authored data."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cabinet as cab

PARTS='G78 / Relay 05 rear enclosure assembly'
KIT='KIT / Industrial Signal Cabinet A01'
MAIN='IndustrialSignalCabinetA01-Master.blend'
KEEP={
    '.001':(5,'Signal lamp lens red'),'.003':(1,'Label plate'),
    '.004':(6,'Dial needles and inherited plate details'),'.005':(28,'Dial graduation ticks'),
    '.008':(18,'Gauge backs and push-button bodies'),'.012':(1,'Label plate mount'),
    '.013':(2,'Grille side rails'),'.016':(2,'Porcelain dial faces'),
    '.017':(7,'Unlit push-button caps'),'.018':(4,'Warm indicator lenses'),
    '.020':(1,'Grille backing'),'.021':(8,'Grille louver folds'),
    '.022':(8,'Grille louver hems'),'.023':(4,'Label plate hardware'),
}
FRONT_Y=8.680

def fixture_clip(lo,hi):
    return (lo[0]>=-410.0 and hi[0]<=410.0 and lo[1]>=8099.9 and hi[1]<=8248.0
            and lo[2]>=250.0 and hi[2]<=2173.0)

def extract(orig, ids,label):
    verts=sorted(ids);remap={idx:i for i,idx in enumerate(verts)}
    keep=[]
    for f in orig.data.polygons:
        if any(i in ids for i in f.vertices):
            assert all(i in ids for i in f.vertices)
            keep.append((tuple(remap[i] for i in f.vertices),f.material_index,bool(f.use_smooth)))
    d=bpy.data.meshes.new(label)
    d.from_pydata([tuple(orig.data.vertices[i].co) for i in verts],[],[f[0] for f in keep])
    for mat in orig.data.materials:d.materials.append(mat)
    for f,(_,i,s) in zip(d.polygons,keep):f.material_index=i;f.use_smooth=s
    d.update()
    ob=orig.copy();ob.name=label;ob.data=d
    return ob

def marker(col,parent,name,position,category):
    item=bpy.data.objects.new(name,None)
    item.empty_display_type='SPHERE';item.empty_display_size=.022
    item.parent=parent;item.location=position
    item['kit_socket_kind']=category
    col.objects.link(item)
    return item

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--fit',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    source=Path(bpy.data.filepath)
    assert cab.digest(source)==cab.S
    fit=json.loads((a.fit/'result.json').read_text())
    assert fit['source_sha256']==cab.S and fit['stock_scene_restored_in_process']
    fitted_asset=a.fit/'Relay05-Center-Rear-Cabinet.blend'
    assert cab.digest(fitted_asset)==fit['asset_library_sha256']
    with bpy.data.libraries.load(str(fitted_asset),link=False) as (src,dst):
        assert list(src.collections)==[PARTS] and not src.scenes
        dst.collections=[PARTS]
    group,=dst.collections
    assert len(group.objects)==fit['part_count']
    group.name=KIT
    group.instance_offset=(0,0,0)
    if not group.asset_data:group.asset_mark()
    group.asset_data.description='A floor-standing industrial signal cabinet. One editable meter-scale asset with retained original hardware, formed panels and seated plinth.'
    for label in ('Environment Kit','Industrial','Enclosure','Floor-standing','Editable'):
        if not group.asset_data.tags.get(label):group.asset_data.tags.new(label)
    stage=bpy.data.scenes.new('KIT · Industrial Signal Cabinet A01')
    stage.unit_settings.system='METRIC';stage.unit_settings.scale_length=1.0
    stage.collection.children.link(group)
    root=bpy.data.objects.new('SignalCabinetA01',None)
    root.empty_display_type='PLAIN_AXES';root.empty_display_size=.21
    root['Kit asset']='Industrial Signal Cabinet A01'
    root['Scale']='m, Z-up in Blender, Y-up in Godot'
    root['Mount']='Wedge-free floor mount at base-center origin'
    root['Forward']='-Y in Blender to +Z in Godot'
    root['StaticArt']=True
    group.objects.link(root)
    new_source=[ob for ob in group.objects if ob!=root]
    expected=[]
    for suffix,(target_count,label) in KEEP.items():
        src=bpy.data.objects['05 / Signal room'+suffix]
        comps=[(ids,bounds) for ids,bounds in cab.part_members(src.data) if fixture_clip(*bounds)]
        assert len(comps)==target_count,(suffix,len(comps))
        vertices={i for ids,bo in comps for i in ids}
        obj=extract(src,vertices,'Stock hardware / '+label)
        assert cab.exact_face_sig(obj.data)==cab.exact_face_sig(src.data, set(range(len(src.data.vertices)))-vertices)
        group.objects.link(obj)
        new_source.append(obj)
        expected.append({'stock_source':src.name,'authored_name':obj.name,'retained_components':len(comps),
                         'vertices':len(obj.data.vertices),'faces':len(obj.data.polygons)})
    text=bpy.data.objects['05 / Signal room CTRL   05.002']
    assert text.data.body=='CTRL   05' and abs(text.location.x)<.001
    title=text.copy();title.data=text.data.copy();title.name='Stock hardware / Editable location tag'
    title['Optional branding']='Original reusable editable control plate label'
    group.objects.link(title);new_source.append(title)
    for o in new_source:
        o.parent=root
        o.location.y-=FRONT_Y
        o['kit_role']='formed asset component' if o.name.startswith('G78 /') else 'retained authored cabinet hardware'
        # Existing procedural material graphs keep original local texcoord
        # sampling. The cabinet root, not each raw part origin, is the kit pivot.
    for s,x in (('L',-.484),('R',.484)):
        for name,y in (('Front',-.345),('Rear',.345)):
            marker(group,root,'Mount_' + s + '_' + name,(x,y,0),'floor bearing')
    for s,x in (('L',-.408),('R',.408)):
        marker(group,root,'Conduit_'+s,(x,0,2.26),'top conduit interface; room riser not included')
    marker(group,root,'Service_Front',(0,-.580,0),'front envelope datum')
    a.out.mkdir(exist_ok=True)
    bpy.context.window.scene=stage
    bpy.context.view_layer.update()
    for o in stage.objects:o.select_set(False)
    root.select_set(True)
    bpy.context.view_layer.objects.active=root
    dg=bpy.context.evaluated_depsgraph_get()
    coords=[]
    for o in stage.objects:
        if o.type in ('MESH','FONT'):
            mesh=o.evaluated_get(dg).to_mesh()
            coords.extend(o.matrix_world@v.co for v in mesh.vertices)
            o.evaluated_get(dg).to_mesh_clear()
    dims=[[round(fn(p[i] for p in coords),6) for i in range(3)] for fn in (min,max)]
    assert abs(dims[0][2])<.000005 and 2.2599<=dims[1][2]<=2.2601
    assert dims[0][0]>=-.5651 and dims[1][0]<=.5651 and dims[0][1]>=-.582 and dims[1][1]<=.410
    assert len(stage.objects)==96+8
    path=a.out/MAIN
    bpy.data.libraries.write(str(path),{stage},fake_user=True,compress=True)
    r={'asset':'Industrial Signal Cabinet A01','master_name':MAIN,'master_sha256':cab.digest(path),
       'kit_instance_root':'SignalCabinetA01','pivot_m':[0,0,0],
       'definition':'X width, -Y cabinet front, +Z up. Stable origin is floor at nominal depth center of cabinet shell.',
       'physical_aabb_blender_m':dims,
       'physical_aabb_godot_m':[[dims[0][0],dims[0][2],-dims[1][1]],[dims[1][0],dims[1][2],-dims[0][1]]],
       'recommended_clearance_note':'An optional 0.9 m front access band is a map-art placement suggestion, not a code/regulation or alter gameplay geometry.',
       'off_asset_risers_excluded':True,'prepared_pivot_and_anchors':[(o.name,cab.vt(o.location),o.get('kit_socket_kind')) for o in group.objects if o.get('kit_socket_kind')],
       'baseline_relay_fit_sha256':cab.digest(a.fit/'result.json'),'source_rebuilt_sha256':cab.S,
       'assembly_components':len(new_source),'retained_stock_shapes':expected,
       'materials':sorted({m.name for o in new_source for m in o.data.materials}),
       'map_writes':False,'contains_colliders':False}
    (a.out/'master.json').write_text(json.dumps(r,indent=2)+'\n')
    print('G78_MASTER_READY',dims,r['master_sha256'],r['assembly_components'],flush=True)

if __name__=='__main__':main()
