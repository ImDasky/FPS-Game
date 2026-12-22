"""Read the emitted GLB triangles back, independently of the mesher. Specific to this one fixture."""
from pathlib import Path
import json,struct
import numpy as np
import quality as q
HOME=Path(__file__).resolve().parent
def exchange(path):
    blob=path.read_bytes()
    magic,v,n,length,kind=struct.unpack_from('<4sIIII',blob)
    q.require(magic==b'glTF' and n==len(blob) and v==2 and kind==0x4e4f534a,'Unexpected container')
    doc=json.loads(blob[20:20+length]);offset=28+length
    q.require(doc['nodes']==[dict(mesh=0,name='Depot • fired clay')],'Fixture has a new transform or node')
    def array(key,fmt,width):
        a=doc['accessors'][key];w=doc['bufferViews'][a['bufferView']]
        q.require(a.get('byteOffset',0)==0 and 'byteStride' not in w,'Unexpected packing')
        return np.frombuffer(blob,dtype=fmt,count=a['count']*width,offset=offset+w['byteOffset']).reshape(-1,width)
    p=doc['meshes'][0]['primitives'][0]
    xyz=1000.*array(p['attributes']['POSITION'],'<f4',3).astype('d')
    q.require(np.isfinite(xyz).all() and np.max(abs(np.rint(xyz[:,:2])-xyz[:,:2]))<.00025,'Position or units changed')
    xyz[:,:2]=np.rint(xyz[:,:2])
    tris=array(p['indices'],'<u2',1).reshape(-1,3)
    q.require(len(tris)==28508 and len(xyz)==14470,'Changed count')
    # Evaluate the stored faces as written. Re-triangulating would change quad diagonals.
    depth=np.full((901,1201),np.nan)
    for a,b,c in xyz[tris]:
        x0,y0=map(int,np.minimum(np.minimum(a,b),c)[:2])
        x1,y1=map(int,np.maximum(np.maximum(a,b),c)[:2])
        if not (0<=x0<=x1<=1200 and 0<=y0<=y1<=900): raise ValueError('Outside crop')
        x=np.arange(x0,x1+1)-a[0];y=np.arange(y0,y1+1)[:,None]-a[1];b=b-a;c=c-a
        det=b[0]*c[1]-b[1]*c[0]
        if det<=0:raise ValueError('Degenerate or flipped triangle')
        u=x*c[1]-y*c[0];v=b[0]*y-b[1]*x
        mask=(u>=0)&(v>=0)&(u+v<=det)
        z=a[2]+(u*b[2]+v*c[2])/det
        region=depth[y0:y1+1,x0:x1+1]
        valid=mask & np.isfinite(region)
        if np.any(abs(z[valid]-region[valid])>.0001):raise ValueError('Inconsistent triangle overlap')
        region[mask]=z[mask]
    q.require(np.isfinite(depth).all(),'Missing samples')
    return depth
def report(root=HOME/'examples'):
    with (root/'master.f32').open('rb') as fp:
        shape=np.fromfile(fp,dtype='<u4',count=2)
        a=np.fromfile(fp,dtype='<f4').reshape(shape)
    b=exchange(root/'Depot-Relief.glb')
    err=abs(a-b);result=np.percentile(err,[50,95,100])
    z,x=map(int,np.unravel_index(np.argmax(err),err.shape))
    expected=json.loads((root/'result.json').read_text())['abs_height_error_mm']
    q.require(np.allclose(result,[expected[key] for key in ('median','p95','max')],atol=.0003,rtol=0),'Decoded positions disagree with the exporter report')
    q.require(np.allclose(a[269:498,520:881].shape,(229,361)),'Crop changed')
    return dict(scope='Untransformed packed GLB decoded in authoring millimeters. Position check only, no engine or shader.',exchange_sha256=q.digest(root/'Depot-Relief.glb'),master_sha256=q.digest(root/'master.f32'),samples=err.size,median_mm=result[0],p95_mm=result[1],peak_mm=result[2],peak_local_xz_mm=[x,z],master_at_peak_mm=float(a[z,x]),exchange_at_peak_mm=float(b[z,x]))
if __name__=='__main__':print(json.dumps(report(),indent=2))
