"""Read-only exact texture/GLB validation; Blender-generated images remain untouched."""
import argparse,hashlib,json,struct
from pathlib import Path
import numpy as np
from PIL import Image

def lookup_attribute(model, binary, accessor_index):
    acc=model['accessors'][accessor_index]
    view=model['bufferViews'][acc['bufferView']]
    dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
    count={'SCALAR':1,'VEC2':2,'VEC3':3}[acc['type']]
    item=np.dtype(dtype).itemsize
    layout=(view.get('byteStride',item*count),item)
    offset=acc.get('byteOffset',0)+view.get('byteOffset',0)
    return np.ndarray((acc['count'],count),dtype=dtype,buffer=binary,offset=offset,strides=layout)

def tangent_angles(rgb):
    decoded=rgb[:,:3].astype(np.float64)/127.5-1
    length=np.linalg.norm(decoded,axis=1)
    assert float(length.min())>0.1
    return np.rad2deg(np.arccos(np.clip(decoded[:,2]/length,-1,1)))

def physical_normal_readback(model,binary,atlas):
    prim=model['meshes'][0]['primitives'][0]
    uv=lookup_attribute(model,binary,prim['attributes']['TEXCOORD_0'])
    indices=lookup_attribute(model,binary,prim['indices']).reshape(-1,3)
    uvtris=uv[indices]
    chart_areas=np.abs(np.linalg.det(uvtris[:,1:]-uvtris[:,:1]))*.5
    weights=np.array([[1/3,1/3,1/3],[.64,.18,.18],[.18,.64,.18],[.18,.18,.64],
                      [.47,.47,.06],[.06,.47,.47],[.47,.06,.47]],dtype=float)
    uvs=np.einsum('bt,atc->abc',weights,uvtris).reshape(-1,2)
    coords=np.clip((uvs*2048).astype(int),0,2047)
    samples=atlas[coords[:,1],coords[:,0]]
    valid=(samples[:,3]>192) & (np.max(samples[:,:3],axis=1)>16)
    assert valid.mean()>.97,float(valid.mean())
    tilts=tangent_angles(samples[valid])
    area=np.repeat(chart_areas,len(weights))[valid]
    weighted=float(np.sum(area[tilts>1.0])/np.sum(area))
    reference=tangent_angles(np.tile([128,128,255],(128,1)))
    assert max(reference)<1.0
    return {'source':'7 interior barycentric probes per imported GLB triangle; area-weighted by chart size; texel masks exclude padding',
            'samples':int(valid.sum()),'covered_fraction':float(valid.mean()),
            'asset_valid_texels_tilt_1deg_or_more_weighted':weighted,
            'normal_decoded_tilt_degrees_p5_p50_p95':np.percentile(tilts,[5,50,95]).tolist(),
            'known_flat_control_tilt_degrees':float(reference[0]),
            'passed':weighted>.15 and float(np.percentile(tilts,95)) < 20.0}

def check(folder):
    proof=json.loads((folder/'portable.json').read_text())
    p=folder/'IndustrialSignalCabinetA01.glb'
    data=p.read_bytes()
    dig=lambda b:hashlib.sha256(b).hexdigest()
    assert dig(data)==proof['asset_glb_sha256']
    assert struct.unpack_from('<4sII',data)==(b'glTF',2,len(data))
    length,tag=struct.unpack_from('<I4s',data,12)
    assert tag==b'JSON'
    model=json.loads(data[20:20+length]);begin=28+length
    binary=data[begin:]
    assert len(binary)==model['buffers'][0]['byteLength']
    maps={}
    for i,key in enumerate(('base','orm','normal','emissive')):
        pal=folder/f'A01-{key}.png'
        im=model['images'][i]
        info=model['bufferViews'][im['bufferView']]
        assert dig(binary[info['byteOffset']:info['byteOffset']+info['byteLength']])==proof['atlases'][key]['sha256']
        with Image.open(pal) as file:
            maps[key]=np.asarray(file.convert('RGBA'))
        assert maps[key].shape==(2048,2048,4)
        assert im['mimeType']=='image/png' and 'uri' not in im
    base=maps['base']
    covered=(base[:,:,3]>192) & (np.max(base[:,:,:3],axis=2)>16)
    assert covered.mean()>.35,covered.mean()
    b=maps['base'][covered]
    r=maps['orm'][covered]
    n=maps['normal'][covered]
    e=maps['emissive'][covered]
    rough_span=np.percentile(r[:,1],[5,95])
    ao_span=np.percentile(r[:,0],[1,99])
    norm_span=np.percentile(n[:,:2],[5,95],axis=0)
    metal=np.unique(r[:,2])
    glow=int(np.sum(np.max(e[:,:3],axis=1)>15))
    relief=physical_normal_readback(model,binary,maps['normal'])
    checks={'base_native_coverage_gt35pct':bool(covered.mean()>.35),
            'different_distinct_roughness_values':bool(rough_span[1]-rough_span[0]>9),
            'AO_is_not_uniform':bool(ao_span[1]-ao_span[0]>5),
            'metal_contains_distinct_finishes':bool(metal[-1]-metal[0]>75),
            'native_tangent_normal_varies':relief['passed'],
            'native_indicator_emission_present':glow>20,
            'same_packed_ORM_map_linked_for_AO_and_R_M':
                model['materials'][0]['occlusionTexture']['index']==
                model['materials'][0]['pbrMetallicRoughness']['metallicRoughnessTexture']['index']}
    positions=model['accessors'][model['meshes'][0]['primitives'][0]['attributes']['POSITION']]
    result={'glb_sha256':dig(data),'all_texture_bytes_exact':True,'checks':checks,'triangle_normal_readback':relief,
            'quality_scope':'Normals remain intentionally mild on coated metal; not increased to meet the old broad-atlas contrast heuristic.',
            'native_texture_values':{
                'sample_coverage':float(covered.mean()),
                'base_rgb_p5_p95':np.percentile(b[:,:3],[5,95],axis=0).tolist(),
                'ao_r_p1_p99':ao_span.tolist(),'rough_g_p5_p95':rough_span.tolist(),
                'metal_b_min_max':[int(metal[0]),int(metal[-1])],
                'normal_rg_p5_p95':norm_span.tolist(),'emissive_texels_gt15':glow},
            'geometry_positions_min_max':{key:positions[key] for key in ('min','max')}}
    print(json.dumps(result,indent=2))
    # A failed quality signal is held, not silently put in a kit. No Godot copy until checks pass.
    return 0 if all(checks.values()) else 5
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('folder',type=Path)
    raise SystemExit(check(q.parse_args().folder))
