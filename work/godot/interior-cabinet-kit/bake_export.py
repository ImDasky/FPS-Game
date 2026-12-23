"""Native, local PBR baking and Godot-portable GLB assembly for the pinned cabinet."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import time

import bpy
import numpy as np

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def op(fn,**kw):
    props=set(fn.get_rna_type().properties.keys())
    return fn(**{k:v for k,v in kw.items() if k in props})

def rgba(source):
    if isinstance(source,(float,int)):
        return float(source),float(source),float(source),1.
    vals=tuple(source)
    return vals if len(vals)==4 else (*vals[:3],1.)

def drive(nt,inlet,src):
    if src[0]=='link':nt.links.new(src[1],inlet);return
    a=src[1]
    if inlet.type=='RGBA':inlet.default_value=rgba(a)
    elif inlet.type=='VECTOR':inlet.default_value=rgba(a)[:3]
    else:inlet.default_value=float(a)

def feed(inlet):
    return ('link',inlet.links[0].from_socket) if inlet.is_linked else ('const',inlet.default_value)

def selected(obs):
    for o in bpy.context.view_layer.objects:o.select_set(False)
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]

def prepare(scene):
    original_shapes=[o for o in scene.objects if o.type in ('MESH','FONT')]
    assert len(original_shapes)==96
    dg=bpy.context.evaluated_depsgraph_get()
    target=bpy.data.collections.new('Native export staging')
    scene.collection.children.link(target)
    mats={};parts=[]
    for orig in original_shapes:
        at=orig.matrix_world.copy()
        geom=bpy.data.meshes.new_from_object(orig.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        temp=orig.name
        orig.name='MASTER ORIGINAL / '+temp
        obj=bpy.data.objects.new(temp,geom);target.objects.link(obj)
        obj.matrix_world=at
        for i in range(len(geom.materials)):
            m=geom.materials[i]
            assert m and m.use_nodes
            if m.name not in mats:
                new=m.copy()
                assert sum(n.type=='OUTPUT_MATERIAL' for n in new.node_tree.nodes)==1
                mats[m.name]=new
            geom.materials[i]=mats[m.name]
        assert geom.materials
        parts.append(obj)
    # Isolate the native bake from any hidden duplicate surfaces and entirely
    # from the Relay map. Asset still keeps its master sources on disk.
    stages=[c for c in scene.collection.children if c!=target]
    for child in stages:scene.collection.children.unlink(child)
    bpy.context.view_layer.update()
    for o in parts:
        while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='Kit_atlas')
    selected(parts)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    op(bpy.ops.uv.smart_project,angle_limit=math.radians(68),island_margin=.001,area_weight=.18,correct_aspect=True,
       scale_to_bounds=True)
    op(bpy.ops.uv.pack_islands,rotate=True,scale=True,margin_method='FRACTION',margin=.0045,
       shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    return parts,mats

def uv_stats(parts):
    # A numerical occupied-texel witness: test interiors on a 512² grid
    # using the native packed UV, not screenshots or expected chart bounds.
    grid=512
    occupancy=np.zeros((grid,grid),dtype=np.uint16)
    tris=0;tiny=0;minuv=1.;maxuv=0.
    for o in parts:
        me=o.data;uv=me.uv_layers.active.data;me.calc_loop_triangles()
        for t in me.loop_triangles:
            p=np.array([tuple(uv[i].uv) for i in t.loops],dtype=np.float64)*grid
            minuv=min(minuv,float(p.min()/grid));maxuv=max(maxuv,float(p.max()/grid))
            low=np.maximum(np.floor(p.min(axis=0)).astype(int),0)
            high=np.minimum(np.ceil(p.max(axis=0)).astype(int),grid-1)
            if (high<low).any():continue
            d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
            if abs(d)<1e-12:
                tiny+=1;continue
            x,y=np.meshgrid(np.arange(low[0],high[0]+1)+.5,np.arange(low[1],high[1]+1)+.5)
            a=((p[1,1]-p[2,1])*(x-p[2,0])+(p[2,0]-p[1,0])*(y-p[2,1]))/d
            b=((p[2,1]-p[0,1])*(x-p[2,0])+(p[0,0]-p[2,0])*(y-p[2,1]))/d
            inside=(a>.00003)&(b>.00003)&(1-a-b>.00003)
            occupancy[low[1]:high[1]+1,low[0]:high[0]+1]+=inside
            tris+=1
    conflicts=int(np.sum(occupancy>1));coverage=float(np.mean(occupancy>0))
    assert minuv>=-.001 and maxuv<=1.001
    assert conflicts<10 and coverage>.30,(conflicts,coverage)
    return {'triangles':tris,'degenerate_uv_tris':tiny,'grid':grid,'occupied_fraction':round(coverage,6),
            'multi-covered_grid_centers':conflicts,'min_max_uv':[round(minuv,6),round(maxuv,6)]}

def merge_bake_attributed(parts, mats):
    # A single native bake target avoids rebuilding the Cycles scene 96 times
    # per atlas. Capture source-coordinate fields on the verts *before* joining
    # so surface scale and per-piece procedural variation do not collapse.
    pos_attr = 'A01SourceCoord'
    rnd_attr = 'A01PieceSeed'
    for o in parts:
        m=o.data
        src=np.empty(len(m.vertices)*3,dtype=np.float32)
        m.vertices.foreach_get('co',src)
        coords=m.attributes.new(pos_attr,'FLOAT_VECTOR','POINT')
        coords.data.foreach_set('vector',src)
        offset=int.from_bytes(hashlib.sha256(o.name.encode()).digest()[:4],'big') / 2**32
        rnd=m.attributes.new(rnd_attr,'FLOAT','POINT')
        rnd.data.foreach_set('value',np.full(len(m.vertices),offset,dtype=np.float32))
    for name,material in mats.items():
        nt=material.node_tree
        nodes=list(nt.nodes)
        for node in nodes:
            linked=[out for out in node.outputs if out.is_linked]
            if node.type=='TEX_COORD':
                for sock in linked:
                    assert sock.name=='Object' and node.object is None,(name,sock.name)
                    destinations=[link.to_socket for link in sock.links]
                    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name=pos_attr
                    for dest in destinations:nt.links.new(attr.outputs['Vector'],dest)
            elif node.type=='OBJECT_INFO':
                for sock in linked:
                    assert sock.name=='Random',(name,sock.name)
                    destinations=[link.to_socket for link in sock.links]
                    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name=rnd_attr
                    for dest in destinations:nt.links.new(attr.outputs['Fac'],dest)
    selected(parts)
    bpy.ops.object.join()
    visual=bpy.context.view_layer.objects.active
    visual.name='SignalCabinetA01_LOD0'
    assert pos_attr in visual.data.attributes and rnd_attr in visual.data.attributes
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    return [visual]

def prep_mat(m):
    nt=m.node_tree
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    orig=out.inputs['Surface'].links[0].from_socket
    img=nt.nodes.new('ShaderNodeTexImage')
    em=nt.nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1
    return {'tree':nt,'out':out,'p':p,'original':orig,'image':img,'em':em}

def setup_atlas(mat,im,channel,strength):
    nt,out,p,original,n,emit=(mat[k] for k in ('tree','out','p','original','image','em'))
    n.image=im
    for node in nt.nodes:node.select=False
    n.select=True;nt.nodes.active=n
    plug=emit.inputs['Color']
    if channel=='normal':
        nt.links.new(original,out.inputs['Surface'])
        return
    if channel=='base':
        drive(nt,plug,feed(p.inputs['Base Color']))
    elif channel=='orm':
        combine=nt.nodes.new('ShaderNodeCombineColor');combine.mode='RGB'
        occl=nt.nodes.new('ShaderNodeAmbientOcclusion')
        occl.samples=12
        occl.inputs['Distance'].default_value=.075
        nt.links.new(occl.outputs['AO'],combine.inputs['Red'])
        drive(nt,combine.inputs['Green'],feed(p.inputs['Roughness']))
        drive(nt,combine.inputs['Blue'],feed(p.inputs['Metallic']))
        nt.links.new(combine.outputs[0],plug)
    else:
        m=nt.nodes.new('ShaderNodeMath');m.operation='DIVIDE'
        drive(nt,m.inputs[0],feed(p.inputs['Emission Strength']))
        m.inputs[1].default_value=strength
        scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE'
        drive(nt,scale.inputs[0],feed(p.inputs['Emission Color']))
        nt.links.new(m.outputs[0],scale.inputs['Scale'])
        nt.links.new(scale.outputs[0],plug)
    nt.links.new(emit.outputs[0],out.inputs['Surface'])
    nt.nodes.active=n

def add_pbr(raw,final,files,manifest,max_emission):
    with raw.open('rb') as f:data=f.read()
    magic,v,total=struct.unpack_from('<4sII',data)
    assert magic==b'glTF' and v==2 and total==len(data)
    n,tag=struct.unpack_from('<I4s',data,12)
    assert tag==b'JSON'
    model=json.loads(data[20:20+n])
    assert model['buffers'][0].get('uri') is None
    m,btag=struct.unpack_from('<I4s',data,20+n)
    assert btag==b'BIN\x00' and 28+n+m==len(data)
    binbuf=bytearray(data[28+n:])
    imgs=[];tex=[]
    for i,key in enumerate(('base','orm','normal','emissive')):
        while len(binbuf)%4:binbuf.append(0)
        p=files[key]
        png=p.read_bytes()
        assert png[:8]==b'\x89PNG\r\n\x1a\n'
        bv=len(model['bufferViews'])
        model['bufferViews'].append({'buffer':0,'byteOffset':len(binbuf),'byteLength':len(png)})
        binbuf.extend(png)
        imgs.append({'name':'A01 '+key,'bufferView':bv,'mimeType':'image/png'})
        tex.append({'source':i,'sampler':0})
    while len(binbuf)%4:binbuf.append(0)
    model['buffers'][0]['byteLength']=len(binbuf)
    assert 'images' not in model and 'textures' not in model
    model['images']=imgs;model['textures']=tex
    model['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
    model['materials']=[{
        'name':'A01 packed native bake • PBR LOD0',
        'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':1,
                              'roughnessFactor':1,'metallicRoughnessTexture':{'index':1}},
        'normalTexture':{'index':2,'scale':1},
        'occlusionTexture':{'index':1,'strength':1},
        'emissiveTexture':{'index':3},
        'emissiveFactor':[1,1,1],
        'extensions':{'KHR_materials_emissive_strength':{'emissiveStrength':max_emission}}
    }]
    model.setdefault('extensionsUsed',[]).append('KHR_materials_emissive_strength')
    prims=[p for me in model['meshes'] for p in me['primitives']]
    assert len(prims)==1
    for p in prims:
        assert set(['POSITION','NORMAL','TEXCOORD_0']).issubset(p['attributes']),p['attributes']
        p['material']=0
    model['asset']['extras']={'kit':'Signal Cabinet A01','origin_m':[0,0,0],'up':'+Y','front':'+Z',
                              'editable_master_sha256':manifest['master_sha256'],
                              'physical_aabb_m':manifest['physical_aabb_godot_m'],
                              'collision':'intentionally absent. Add only per project collision contract.',
                              'lod':'native LOD0 geometry; no hand-authored LOD1 or device benchmark'}
    h=json.dumps(model,ensure_ascii=True,separators=(',',':')).encode()
    h+=b' '*((-len(h))%4)
    final.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(h)+len(binbuf))+
                      struct.pack('<I4s',len(h),b'JSON')+h+
                      struct.pack('<I4s',len(binbuf),b'BIN\x00')+binbuf)
    return {'serialized_meshes':len(model['meshes']),'primitives':len(prims),
            'vertex_attributes':sorted(prims[0]['attributes']),
            'textures_all_embedded':len(imgs),'emission_strength':max_emission}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--master-record',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--size',type=int,default=2048)
    arg=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=arg.out;out.mkdir()
    source=Path(bpy.data.filepath)
    manifest=json.loads(arg.master_record.read_text())
    assert sha(source)==manifest['master_sha256']
    assert len(bpy.data.scenes)==1
    scene=bpy.context.scene
    assert scene.name=='KIT · Industrial Signal Cabinet A01'
    assert scene.unit_settings.scale_length==1 and scene.unit_settings.system=='METRIC'
    parts,mats=prepare(scene)
    uv=uv_stats(parts)
    print('G78_EXPORT_UV',uv,flush=True)
    parts=merge_bake_attributed(parts,mats)
    assert uv_stats(parts)==uv
    settings=scene
    settings.render.engine='CYCLES'
    settings.render.threads_mode='FIXED'
    settings.render.threads=2
    settings.cycles.device='CPU';settings.cycles.samples=4
    settings.cycles.use_adaptive_sampling=False;settings.cycles.use_denoising=False
    native=[prep_mat(v) for v in mats.values()]
    emit=max(float(q['p'].inputs['Emission Strength'].default_value) for q in native)
    assert emit>=1
    images={}
    fmt='PNG'
    started=time.monotonic()
    target_props={'normal':('NORMAL','Non-Color'),'base':('EMIT','sRGB'),
                  'orm':('EMIT','Non-Color'),'emissive':('EMIT','sRGB')}
    for chan in ('base','orm','normal','emissive'):
        kind,cs=target_props[chan]
        ii=bpy.data.images.new('A01 '+chan,arg.size,arg.size,alpha=True,float_buffer=False)
        ii.colorspace_settings.name=cs
        for prep in native:setup_atlas(prep,ii,chan,emit)
        selected(parts)
        begin=time.monotonic()
        # Blender-native PBR baking; no directions, floor imagery, user photo or external materials.
        op(bpy.ops.object.bake,type=kind,margin=5,margin_type='EXTEND',use_clear=True,
           normal_space='TANGENT',normal_r='POS_X',normal_g='POS_Y',normal_b='POS_Z',target='IMAGE_TEXTURES')
        file=out/('A01-'+chan+'.png')
        ii.file_format=fmt;ii.filepath_raw=str(file)
        ii.save()
        assert file.stat().st_size>1000
        images[chan]=file
        print('G78_EXPORT_BAKE',chan,round(time.monotonic()-begin,2),file.stat().st_size,sha(file),flush=True)
    for obj in parts:obj.data.materials.clear()
    selected(parts)
    joint=bpy.context.view_layer.objects.active
    joint.name='SignalCabinetA01_LOD0'
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    assert all(abs(v)<1e-6 for v in joint.location)
    temp=out/'Geometry-Only-Temporary.glb'
    if not hasattr(bpy.ops.export_scene,'gltf'):
        bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    op(bpy.ops.export_scene.gltf,filepath=str(temp),export_format='GLB',use_selection=True,
       export_materials='NONE',export_yup=True,export_apply=False,export_tangents=True,
       export_texcoords=True,export_normals=True,export_extras=False,
       export_cameras=False,export_lights=False,export_animations=False)
    target=out/'IndustrialSignalCabinetA01.glb'
    info=add_pbr(temp,target,images,manifest,emit)
    temp.unlink()
    assert sha(source)==manifest['master_sha256']
    report={'geometry':info,'asset_glb_sha256':sha(target),'asset_glb_bytes':target.stat().st_size,
            'master_sha256':sha(source),'uv':uv,'scope':'native local PBR bake; exact asset-only geometry, not Blender/Godot photometric pixel parity or shipping optimization',
            'sources_preserved':True,'portable_variation_note':'Native bake uses exact source object-space coordinates and material logic; the engine object-random is replaced by deterministic per-piece seed to preserve variation on the joined target, not bit-for-bit pattern parity.','atlases':{k:{'sha256':sha(p),'bytes':p.stat().st_size} for k,p in images.items()},
            'atlas_px':arg.size,'bake_seconds':round(time.monotonic()-started,3),
            'channel_convention':{'base':'sRGB base without scene baked light','orm':'linear R self AO, G roughness, B metal',
                                  'normal':'linear OpenGL tangent +Y','emissive':'sRGB authored emissive by native strength'}}
    (out/'portable.json').write_text(json.dumps(report,indent=2)+'\n')
    print('G78_PORTABLE_READY',report,flush=True)

if __name__=='__main__':main()
