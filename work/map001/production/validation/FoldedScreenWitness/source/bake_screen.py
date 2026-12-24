#!/usr/bin/env python3
"""Sample the identical frozen screen include with the checksum-pinned original working GLES harness.
Per-view orthographic footprint and view slope in the native Quad's UV frame. Blender companion only."""
import os,runpy,sys,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
if len(sys.argv)!=5:raise SystemExit('bake_screen.py ORIGINAL_K_SCREEN_DIR VIEWS_JSON OUTPUT_DIR PREVIOUS_PHYSICAL_COUPON_RAY_RECEIPT')
base,views,out,rays=map(Path,sys.argv[1:]);ex=base/'source/probe_and_preview.py';profile=base/'production/screen_profile.gdshaderinc'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if sha(ex)!='eaf341a54f482c52ea21803372b44ee9a60a1932425f1c0aa6fbfee342e6c746':raise ValueError('unexpected evaluator')
pins=json.loads((Path(__file__).parent/'dependency-pins.json').read_text());assert sha(profile)==pins['K-FABRIC-003']['screen_profile.gdshaderinc']
out.mkdir(parents=True,exist_ok=True);sys.argv=[str(ex),str(profile),str(out/'frozen-regression-run'),'--rays',str(rays)]
ns=runpy.run_path(str(ex),run_name='__main__');h=ns['run'];receipt={"scope":"native frozen GLSL field, CPU Mesa/GLES3, per orthographic view footprint. Companion source not target engine image.","profile_sha256":sha(profile),"evaluator_sha256":sha(ex),"views":{}}
# Baseline exact original isotropic harness; validate new anisotropic wrapper against it.
iso_ref=h(span=8.,fp=.20,slope_x=.38,slope_y=.29)
C=ns['C'];u=ns['u'];ii=ns['i'];g=lambda n,r,*t: ns['bind'](ns['gl'],'gl'+n,r,*t);pr=g('CreateProgram',u)()
fragment=ns['hdr']+'uniform vec2 view_slope; uniform vec2 pitch_footprint; out vec4 o;\n'+ns['pfn']+'\nvoid main(){vec2 m=gl_FragCoord.xy/512.0*8.0*SCREEN_PITCH;vec4 p=screen_profile(m,pitch_footprint,view_slope);o=vec4(screen_normal(m,p,pitch_footprint),p.w);}\n'
fsh=ns['shader'](0x8B30,fragment);ns['attach'](pr,ns['vs']);ns['attach'](pr,fsh);g('LinkProgram',None,u)(pr);linked=ii();ns['getp'](pr,0x8B82,C.byref(linked));assert linked.value;g('UseProgram',None,u)(pr);sl=ns['loc'](pr,b'view_slope');ft=ns['loc'](pr,b'pitch_footprint')
def sample(fp,sx,sy):
 ns['u2'](ft,float(fp[0]),float(fp[1]));ns['u2'](sl,sx,sy);ns['draw'](4,0,3);a=np.empty((512,512,4),np.float32);ns['read'](0,0,512,512,0x1908,0x1406,a.ctypes.data_as(ns['p']));assert ns['err']()==0 and np.isfinite(a).all();return a
test=sample([.2,.2],.38,.29);receipt['frozen_isotropic_control_max_sample_delta']=float(np.abs(test-iso_ref).max());assert receipt['frozen_isotropic_control_max_sample_delta']<1e-5
for name,v in json.loads(views.read_text()).items():
 p=np.asarray(v['pos'])-v['target'];back=p/np.linalg.norm(p);right=np.cross([0,1,0],back);right/=np.linalg.norm(right);up=np.cross(back,right);
 # Rays are parallel; projected world pixel at plane intersects z=-11mm. Native UV x -> world +X, native UV y -> world -Y.
 sx=float(back[0]/max(.04,abs(back[2])));sy=float(-back[1]/max(.04,abs(back[2])));pixel=v['ortho']/v['res'][0]
 if abs(back[2])<.04:raise ValueError('undefined depth projection')
 dx=(right-back*right[2]/back[2])*pixel;dy=(up-back*up[2]/back[2])*pixel
 footprints=(np.abs(dx[:2])+np.abs(dy[:2]))/np.asarray([.0014,.0016])
 a=sample(footprints,sx,sy);od=out/name;od.mkdir(exist_ok=True);q=lambda a:np.uint8(np.round(np.clip(a,0,1)*255))
 Image.fromarray(np.ascontiguousarray(q(a[:,:,:3]*.5+.5)[::-1])).save(od/'normal.png')
 Image.fromarray(np.ascontiguousarray(q(a[:,:,3])[::-1])).save(od/'coverage.png')
 receipt['views'][name]={'slope_uv':[sx,sy],'fwidth_pitch':footprints.tolist(),'screen_open_mean':1.-float(a[:,:,3].mean()),'normal_sha256':sha(od/'normal.png'),'coverage_sha256':sha(od/'coverage.png')}
(out/'view-evaluator.json').write_text(json.dumps(receipt,indent=2)+'\n')
