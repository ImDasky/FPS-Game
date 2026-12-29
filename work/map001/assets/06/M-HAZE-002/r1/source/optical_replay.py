"""Blender CPU optical diagnostic on the actual corrected Overcourt linear photographic frame.
Reconstructs true original mesh depth independently for each native field sample, then combines
the authored single-scatter transfer with the existing immutable linear EXR. No hand masks,
generated imagery, mock surface, pixel paint, native GPU claims, or alteration to the original art.
blender -b -t 2 -P source/optical_replay.py -- ORIGINAL_INPUTS ORIGINAL_STREET_FOUNDATION [views]"""
import bpy,struct,sys,hashlib,json,math,os
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
r=Path(__file__).resolve().parents[1];args=sys.argv[sys.argv.index('--')+1:];src,stock=map(lambda v:Path(v).resolve(),args[:2]);out=r/'previews';proof=r/'evidence';out.mkdir(exist_ok=True);proof.mkdir(exist_ok=True)
regfile=src/'overcourt/r1/source/courtyard-assembly.json';body=regfile.read_bytes();assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()=='07a90751894f0e5e110ac21b737bc8b6f8cb39f2';registration=json.loads(body);contract=json.loads((r/'source/overcourt-registration.json').read_text())
pin=json.loads((src/'raw/court.json').read_text())['original_geometry_fingerprints']
pins={};parts={};frozen={}
def sha(b):return hashlib.sha256(b).hexdigest()
def checked(f):
 b=f.read_bytes();h=sha(b);assert (h,len(b))==(pin[f.name]['sha256'],pin[f.name]['bytes']),str(f);pins[f.name]=h;return b
def obj(f):
 vs=[];fs=[]
 for l in checked(f).decode().splitlines():
  v=l.split()
  if v[:1]==['v']:vs.append(list(map(float,v[1:4])))
  elif v[:1]==['f']:
   face=[int(q.split('/')[0])-1 for q in v[1:]];fs.extend([[face[0],face[i],face[i+1]] for i in range(1,len(face)-1)])
 return (np.array(vs),np.array(fs,np.int32))
for f in sorted((src/'wall').glob('*.obj')):parts.setdefault('frontage',[]).append((f.stem,*obj(f),'RibbonGlass' in f.name))
def glb(f):
 b=checked(f);n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);offset=28+n
 def a(i):
  s=j['accessors'][i];v=j['bufferViews'][s['bufferView']];return np.frombuffer(b,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[s['componentType']],offset=offset+v.get('byteOffset',0)+s.get('byteOffset',0),count=s['count']*{'VEC3':3,'SCALAR':1}[s['type']]).reshape(s['count'],-1)
 return [(f.stem+'_'+str(i),a(k['attributes']['POSITION']),a(k['indices']).reshape(-1,3),False) for i,k in enumerate(j['meshes'][0]['primitives'])]
for key,id0 in [('road','D-ROAD-001'),('curb','D-CURB-001'),('walk','D-SIDEWALK-001')]:
 parts[key]=glb(stock/id0/'production'/(id0+'-Near.glb'))
verts=[];faces=[];glass=[];groups=[];V=0;F=0
for i,row in enumerate(registration['rows']):
 a=math.radians(row['yaw']);c=math.cos(a);s=math.sin(a);mx=np.array([[c,0,s],[0,1,0],[-s,0,c]])
 for name,v0,ix,g in parts[row['key']]:
  v=v0@mx.T+np.array([row[k] for k in ['x','y','z']]);verts.extend(v.tolist());faces.extend((ix.astype(np.int64)+V).tolist());glass.extend([g]*len(ix));groups.append([F,F+len(ix),f"{row['key']}_{i:02}/{name}"]);F+=len(ix);V+=len(v)
faces=np.asarray(faces);glass=np.asarray(glass,dtype=bool)
alltree=BVHTree.FromPolygons(verts,faces.tolist(),all_triangles=True)
opaquetree=BVHTree.FromPolygons(verts,faces[~glass].tolist(),all_triangles=True)
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def srgb2linear(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
tint=srgb2linear(np.array(contract['air_radiance_srgb']))
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=math.log2(3);sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.render.image_settings.color_mode='RGB'
def wr(name,A):
 H,W,_=A.shape;im=bpy.data.images.new(name,width=W,height=H,alpha=True,float_buffer=True);pixels=np.concatenate((A.astype(np.float32),np.ones((H,W,1),np.float32)),axis=-1);im.pixels.foreach_set(pixels.ravel());im.save_render(str(out/name),scene=sc);bpy.data.images.remove(im)
def linear(f):
 im=bpy.data.images.load(str(f),check_existing=False);W,H=im.size;rgba=np.empty(W*H*4,np.float32);im.pixels.foreach_get(rgba);arr=rgba.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return arr
def smooth(a,b,t):
 t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
center=np.asarray(contract['placement_pivot_world_xyz_m'])+np.array([0,contract['field_center_relative_y_m'],0]);rad=np.asarray(contract['field_dimensions_m'])*.5
def optical(o,d,end,steps=0):
 p=(o-center)/rad;v=d/rad;with_eps=np.where(np.abs(v)>1e-7,v,1e-50)
 lo=np.minimum((-1-p)/with_eps,(1-p)/with_eps);hi=np.maximum((-1-p)/with_eps,(1-p)/with_eps)
 parallel=np.abs(v)<1e-7;lo=np.where(parallel,np.where(np.abs(p)>1,1.,-1e5),lo);hi=np.where(parallel,np.where(np.abs(p)>1,-1.,1e5),hi)
 a=np.maximum(0.,lo.max(axis=-1));b=np.minimum(end,hi.min(axis=-1));length=np.maximum(0.,b-a);m=length>0
 total=np.zeros_like(length)
 def sample(rel,w):
  t=(a[m]+rel*length[m])[:,None];q=p+v[m]*t
  h=np.maximum(0,1-q[:,[0,2]]**4)
  up=q[:,1]+.16*q[:,0]-.12*q[:,2]+.085*(q[:,0]+.3*q[:,2])**2
  den=h[:,0]**2*h[:,1]**2*smooth(-1,-.73,q[:,1])*(1-smooth(-.61,.82,up));total[m]+=w*den
 if steps:
  for i in range(steps):sample((i+.5)/steps,1./steps)
 else:
  for i in range(4):
   sample((i+.5-.288675134595)/4,.125);sample((i+.5+.288675134595)/4,.125)
 return np.where(m,np.minimum(.22,1-np.exp(-.052*total*length)),0.)*(1-smooth(20,32,np.linalg.norm(o-center)))
def fingerprint(receivers,rc):return {'linear_sha256':rc['raw_linear_sha256'],'physical_bodies_sha256':pins,'registered_receiver_roots':len(registration['rows']),'render_mesh_groups':len(groups),'translucent_glass_triangles_excluded_from_opaque_cutoff':int(glass.sum()),'true_opaque_registered_triangles':len(faces)-int(glass.sum())}
for name in ([] if args[2:]==['init-only'] else (args[2:] or ['court','cross','sill'])):
 base=src/'raw'/(name+'.exr');rc=json.loads((src/'raw'/(name+'.json')).read_text());assert sha(base.read_bytes())==rc['raw_linear_sha256'];orig=linear(base)
 H,W=orig.shape[:2];cam=rc['camera'];o=np.asarray(cam['eye'],float);D=norm(np.array(cam['target'])-o);right=norm(np.cross(D,[0,1,0]));up=norm(np.cross(right,D));lens=cam['lens_mm']
 def ray(x,y_top):return norm(D+((x/W-.5)*36./lens)[...,None]*right+((.5-y_top/H)*36.*H/W/lens)[...,None]*up)
 probes={}
 for role,p in rc['ray_probes'].items():
  x,y=p['pixel_xy'];dr=ray(np.float64(x),np.float64(y));hit=alltree.ray_cast(Vector(o),Vector(dr),45)
  assert hit[0] is not None,role
  b0=p['world_point_B'];err=np.linalg.norm(np.asarray(hit[0])-[b0[0],b0[2],-b0[1]])*1000;assert err<.24,(name,role,err)
  probes[role]={'source_pixel_xy':[x,y],'point_difference_mm':float(err)}
 Y,X=np.mgrid[0:H,0:W];d=ray(X+.5,H-Y-.5);flat=d.reshape(-1,3)
 def hitdist(vec):
  t=opaquetree.ray_cast(eye,Vector(vec),45)[3];return t if t is not None else 45.
 eye=Vector(o);ds=np.fromiter((hitdist(v) for v in flat),dtype=float,count=len(flat)).reshape(H,W)
 # Aperture-height and near-face occluders are clipped against the first *actual* opaque triangle, not a painted mask.
 alpha=optical(o,d,ds);alpha=np.where(alpha>=.00001,alpha,0.)
 no_depth=optical(o,d,45.);no_depth=np.where(no_depth>=.00001,no_depth,0.)
 bad=no_depth-alpha;assert np.min(bad)>-2e-3
 dense_err=abs(optical(o,d[::16,::16],ds[::16,::16])-optical(o,d[::16,::16],ds[::16,::16],steps=768))
 assert np.max(dense_err)<.0031
 wl=name+'-clear.png';wm=name+'-marshbank.png';wn=name+'-wrong-no-depth.png'
 wr(wl,orig);wr(wm,orig*(1.-alpha[:,:,None])+tint*alpha[:,:,None]);wr(wn,orig*(1.-no_depth[:,:,None])+tint*no_depth[:,:,None])
 m=alpha>.004; sky=(ds>=44.9999)
 result={'asset':'M-HAZE-002 R1','basis':'Existing, SHA-verified corrected Cycles CPU photographic linear radiance; authored native physical scatter independently replayed in linear light; exact original opaque ray depth from three street GLB and eight frontage OBJ Near bodies. Not an actual Godot appearance or frame-rate measurement.','inputs':fingerprint(parts,rc),'camera':cam,'raster':[W,H],'physical_original_camera_ray_check':probes,'raster_counts':{'total':W*H,'weight_above_0.4_percent':int(m.sum()),'pixels_in_clear_sky':int(sky.sum()),'sky_pixels_changed':int(np.count_nonzero(alpha[sky])),'nearer_than_field_unchanged':int(((alpha==0)&(no_depth>.004)).sum()),'incorrect_no_depth_alpha_excess_above_1_point':int((bad>.01).sum())},'peak_alpha':float(alpha.max()),'max_no_depth_excess':float(bad.max()),'P50_active_alpha':float(np.median(alpha[m])) if m.any() else 0.,'max_compare_against_768_steps_subsample':float(dense_err.max()),'output_sha256':{i:sha((out/i).read_bytes()) for i in [wl,wm,wn]}}
 (proof/(name+'-actual-optics.json')).write_text(json.dumps(result,indent=2)+'\n');print(name,'peak',result['peak_alpha'],'affected',result['raster_counts'],'max error',result['max_compare_against_768_steps_subsample'],flush=True)
