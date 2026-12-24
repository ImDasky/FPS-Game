#!/usr/bin/env python3
"""Run exact original GLSL on EGL GLES3. Companion raster; not a Godot frame."""
import argparse,ctypes as C, ctypes.util, hashlib,json,os,re
from pathlib import Path
import numpy as np
from PIL import Image
os.environ.setdefault('EGL_PLATFORM','surfaceless')
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('profile',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--rays',type=Path,required=True,help='JSON receipt from raycast_coupon.py on the current native generated mesh');args=ap.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True);S=512
egl=C.CDLL(ctypeslib:=C.util.find_library('EGL')); gl=C.CDLL(C.util.find_library('GLESv2'))
u=C.c_uint;i=C.c_int;p=C.c_void_p;f=C.c_float;c=C.c_char_p;by=C.c_ubyte
def bind(lib,n,r,*types):
 fn=getattr(lib,n);fn.restype=r;fn.argtypes=types;return fn
getdisplay=bind(egl,'eglGetDisplay',p,p); init=bind(egl,'eglInitialize',u,p,C.POINTER(i),C.POINTER(i));choose=bind(egl,'eglChooseConfig',u,p,C.POINTER(i),C.POINTER(p),i,C.POINTER(i)); surf=bind(egl,'eglCreatePbufferSurface',p,p,p,C.POINTER(i));ctx=bind(egl,'eglCreateContext',p,p,p,p,C.POINTER(i));cur=bind(egl,'eglMakeCurrent',u,p,p,p,p);api=bind(egl,'eglBindAPI',u,u)
arry=lambda vals:(i*len(vals))(*vals); d=getdisplay(None);major=i();minor=i()
if not init(d,C.byref(major),C.byref(minor)): raise RuntimeError('no EGL display')
cfg=p();n=i();assert choose(d,arry([0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3038]),C.byref(cfg),1,C.byref(n)) and n.value==1
assert api(0x30A0); s=surf(d,cfg,arry([0x3057,1,0x3056,1,0x3038])); k=ctx(d,cfg,None,arry([0x3098,3,0x3038]));assert cur(d,s,s,k)
g=lambda n,r,*a:bind(gl,'gl'+n,r,*a)
getstr=g('GetString',c,u); print('GL',getstr(0x1f01).decode(),getstr(0x1f02).decode(),flush=True)
create=g('CreateShader',u,u);source=g('ShaderSource',None,u,i,C.POINTER(c),C.POINTER(i));compile_=g('CompileShader',None,u);siv=g('GetShaderiv',None,u,u,C.POINTER(i));slog=g('GetShaderInfoLog',None,u,i,C.POINTER(i),p)
def shader(kind,src):
 h=create(kind);t=c(src.encode());source(h,1,C.byref(t),None);compile_(h);v=i();siv(h,0x8B81,C.byref(v))
 if not v.value:
  b=C.create_string_buffer(4096);slog(h,len(b),None,b);raise RuntimeError(b.value.decode())
 return h
hdr='#version 300 es\nprecision highp float;\nprecision highp int;\n'
vs=shader(0x8B31,hdr+'void main() {vec2 p=vec2((gl_VertexID << 1) & 2,gl_VertexID & 2);gl_Position=vec4(p*2.0-1.0,0.,1.);}')
pfn=args.profile.read_text()
frag="""uniform vec2 uv_offset; uniform vec2 view_slope; uniform float span; uniform float override_footprint; uniform int mode; out vec4 o;
"""
body="""
void main(){
 vec2 cell=gl_FragCoord.xy/512.0*span+uv_offset;
 vec2 m=cell*SCREEN_PITCH; vec2 fp=fwidth(cell);
 if(override_footprint>=0.0){fp=vec2(override_footprint);}
 vec4 p=screen_profile(m,fp,view_slope);
 vec3 n=screen_normal(m,p,fp);
 o=(mode==0)?vec4(n,p.w):p;
}
"""
fs=shader(0x8B30,hdr+frag+pfn+body)
program=g('CreateProgram',u)(); attach=g('AttachShader',None,u,u);attach(program,vs);attach(program,fs);g('LinkProgram',None,u)(program);getp=g('GetProgramiv',None,u,u,C.POINTER(i));v=i();getp(program,0x8b82,C.byref(v));assert v.value;g('UseProgram',None,u)(program)
loc=g('GetUniformLocation',i,u,c);off=loc(program,b'uv_offset');spanloc=loc(program,b'span');fploc=loc(program,b'override_footprint');mloc=loc(program,b'mode');sloc=loc(program,b'view_slope');u2=g('Uniform2f',None,i,f,f);u1=g('Uniform1f',None,i,f);ui=g('Uniform1i',None,i,i)
fbo=u();g('GenFramebuffers',None,i,C.POINTER(u))(1,C.byref(fbo));g('BindFramebuffer',None,u,u)(0x8D40,fbo);tex=u();g('GenTextures',None,i,C.POINTER(u))(1,C.byref(tex));g('BindTexture',None,u,u)(0x0DE1,tex);g('TexStorage2D',None,u,i,u,i,i)(0x0DE1,1,0x8814,S,S);g('FramebufferTexture2D',None,u,u,u,u,i)(0x8D40,0x8CE0,0x0DE1,tex,0);assert g('CheckFramebufferStatus',u,u)(0x8D40)==0x8CD5
g('Viewport',None,i,i,i,i)(0,0,S,S);draw=g('DrawArrays',None,u,i,i);read=g('ReadPixels',None,i,i,i,i,u,u,p);err=g('GetError',u)
def run(span=8.0,x=0,y=0,fp=-1,mode=0,slope_x=0.0,slope_y=0.0):
 u2(off,x,y);u2(sloc,slope_x,slope_y);u1(spanloc,span);u1(fploc,fp);ui(mloc,mode)
 draw(4,0,3);a=np.empty((S,S,4),np.float32);read(0,0,S,S,0x1908,0x1406,a.ctypes.data_as(p));assert err()==0 and np.isfinite(a).all();return a
near=run(); near_cov=near[:,:,3]; design=1-(1-.000260/.0014)*(1-.000290/.0016)
roles=run(mode=1);parity=[]
for ii,jj in ((0,0),(0,1),(1,0),(1,1)):
 ix=int((ii+.5)/(8/S));iy=int((jj+.5)/(8/S));warp=float(roles[iy,ix,0]);parity.append({'i':ii,'j':jj,'actual_warp_top_fraction':warp,'expected':1 if (ii+jj)%2==0 else 0})
# Relief alternates over and under, so the full profile repeats after two crossings.
nshift=run(x=2,y=2);diff=np.abs(near-nshift);period_err=float(diff.max());worst=np.unravel_index(np.argmax(diff),diff.shape);print("PERIOD_DIAG",worst,near[worst[0],worst[1]],nshift[worst[0],worst[1]],"A",float(diff[:,:,3].max()),"OPAQUE",float(diff[near_cov>.5].max()),"PREMULT",float(np.max(np.abs(near[:,:,:3]*near[:,:,3:4]-nshift[:,:,:3]*nshift[:,:,3:4]))))
far=run(span=3072);far2=run(span=3072,x=.37,y=.26);mid=run(span=318)
# A hard-threshold negative at six pitches per pixel reacts drastically to subpixel sampling phase changes.
wrong1=run(span=3072,fp=.0001);wrong2=run(span=3072,x=.5,y=.5,fp=.0001)
ya,xa=np.mgrid[0:S,0:S];canvas=np.stack([.34+.09*(xa>S*.49),.24+.19*(xa>S*.49),.15+.30*(xa>S*.49)],axis=2);canvas[np.abs(ya-.26*S)<.014*S]=[.72,.70,.59]
def comps(a):
 n=a[:,:,:3];al=a[:,:,3:4];light=np.asarray([-.40,-.55,.73]);light=light/np.linalg.norm(light);half=light+np.array([0,0,1]);half/=np.linalg.norm(half)
 hd=np.maximum(0,np.sum(n*half,axis=2));ld=np.maximum(0,np.sum(n*light,axis=2))
 # Studio proxy only. Do not infer full Godot BRDF or installed appearance from this raster.
 yarn=np.array([.0272,.0331,.0301])[None,None,:]*(.40+.83*ld[:,:,None])+.079*hd[:,:,None]**23.5
 rgb=al*yarn+(1-al)*canvas
 return np.round(np.clip(np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055),0,1)*255).astype(np.uint8)
for name,a in [('05-shader-near',near),('06-shader-intermediate',mid),('07-shader-unresolved',far),('08-shader-wrong-opaque',near.copy())]:
 if 'wrong' in name:a[:,:,3]=1.0
 Image.fromarray(np.ascontiguousarray(comps(a)[::-1])).save(out/(name+'.png'))
motion=[]
for res in [128,176,228,256,318,512,3072]:
 v0=run(span=res);v1=run(span=res,x=.37,y=.26);dd=np.abs(v1[:,:,3]-v0[:,:,3])
 motion.append({'pitches_per_pixel':res/512.0,'mean_coverage':float(v0[:,:,3].mean()),'max_change_after_phase_shift':float(dd.max()),'rms_change_after_phase_shift':float(np.sqrt(np.mean(dd*dd)))})
forward_pixel_error=np.abs(far[:,:,3]-far2[:,:,3]);nn=np.linalg.norm(near[:,:,:3],axis=2)
r={'scope':'real original screen GLSL include compiled and evaluated on GLES3 software renderer. Not Godot framebuffer, actual shadowing or target GPU/performance.','gl':getstr(0x1f01).decode(),'gl_version':getstr(0x1f02).decode(),'original_profile_sha256':hashlib.sha256(args.profile.read_bytes()).hexdigest(),'pixels_each':S*S,'warp_pitch_m':.0014,'weft_pitch_m':.0016,'warp_diameter_m':.000260,'weft_diameter_m':.00029,'design_opaque_projected_area':design,'design_open_fraction':1-design,'near_observed_mean_coverage':float(near_cov.mean()),'near_fully_open_pixel_fraction':float(np.mean(near_cov<.001)),'near_fully_occluded_pixel_fraction':float(np.mean(near_cov>.999)),'far_observed_mean_coverage':float(far[:,:,3].mean()),'far_max_error_from_design':float(abs(far[:,:,3]-design).max()),'far_max_change_after_sampling_phase_shift':float(forward_pixel_error.max()),'near_normals_max_error_from_unit_length':float(abs(nn-1).max()),'upper_strand_alternation':parity,'two_pitches_repeat_max_error_all_channels':period_err,'planted_opaque_sheet_fails_transmission':bool(abs(1-design)>.60),'planted_unfiltered_far_mean_change':float(abs(wrong1[:,:,3].mean()-wrong2[:,:,3].mean())),'diagnostic_preview_source':'true evaluated normals and alpha, flat background, documented companion lighting; not a Godot screenshot'}
ray=args.rays
if not ray.is_file():raise RuntimeError('expected independent native mesh raycast receipt at --rays; do not infer grazing fidelity')
rows=[]
for z in json.loads(ray.read_text())['rows']:
 g=run(span=8,slope_x=z['slope_x'],slope_y=z['slope_y'])
 op=1-float(g[:,:,3].mean())
 rows.append({'degrees':z['degrees'],'direction':z['direction'],'native_mesh_rays_open':z['actual_open_fraction'],'screen_shader_open':op,'abs_difference':abs(op-z['actual_open_fraction'])})
r['phase_controls_from_resolved_to_nyquist']=motion
r['oblique_vs_native_physical_coupon']=rows
r['largest_oblique_aperture_absolute_difference']=max(i['abs_difference'] for i in rows)
r['pass']=bool(all(z['max_change_after_phase_shift']<0.00001 for z in motion if z['pitches_per_pixel']>=.5) and motion[2]['rms_change_after_phase_shift']<.02 and r['largest_oblique_aperture_absolute_difference']<0.025 and abs(r['near_observed_mean_coverage']-design)<.0005 and r['near_fully_open_pixel_fraction']>.5 and r['near_fully_occluded_pixel_fraction']>.24 and r['far_max_error_from_design']<.00001 and r['far_max_change_after_sampling_phase_shift']<.000001 and r['near_normals_max_error_from_unit_length']<.0001 and all(abs(i['actual_warp_top_fraction']-i['expected'])<.00001 for i in parity) and period_err<.0002 and r['planted_opaque_sheet_fails_transmission'] and r['planted_unfiltered_far_mean_change']>.5)
print(json.dumps(r));(out/'coverage-receipt.json').write_text(json.dumps(r,indent=2)+'\n')
if not r['pass']: raise SystemExit('coverage verification failed')
