#!/usr/bin/env python3
"""Evaluate the real shader include on a Mesa EGL GLES3 pbuffer. This is not a Godot renderer."""
import argparse,ctypes as C, ctypes.util, hashlib,json,os,re
from pathlib import Path
import numpy as np
from PIL import Image
os.environ.setdefault('EGL_PLATFORM','surfaceless')
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('profile',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--size',type=int,default=1024)
args=ap.parse_args(); out=args.out;out.mkdir(parents=True,exist_ok=True); S=args.size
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
fs=shader(0x8B30,hdr+'uniform vec2 uv_offset;out vec4 o;\n'+pfn+'\nvoid main(){o=film_profile(gl_FragCoord.xy/'+str(float(S))+'+uv_offset);}')
program=g('CreateProgram',u)(); attach=g('AttachShader',None,u,u);attach(program,vs);attach(program,fs);g('LinkProgram',None,u)(program);getp=g('GetProgramiv',None,u,u,C.POINTER(i));v=i();getp(program,0x8b82,C.byref(v));assert v.value;g('UseProgram',None,u)(program)
uni=g('GetUniformLocation',i,u,c)(program,b'uv_offset');uniform=g('Uniform2f',None,i,f,f)
fbo=u();g('GenFramebuffers',None,i,C.POINTER(u))(1,C.byref(fbo));g('BindFramebuffer',None,u,u)(0x8D40,fbo);tex=u();g('GenTextures',None,i,C.POINTER(u))(1,C.byref(tex));g('BindTexture',None,u,u)(0x0DE1,tex);g('TexStorage2D',None,u,i,u,i,i)(0x0DE1,1,0x8814,S,S);g('FramebufferTexture2D',None,u,u,u,u,i)(0x8D40,0x8CE0,0x0DE1,tex,0);assert g('CheckFramebufferStatus',u,u)(0x8D40)==0x8CD5
g('Viewport',None,i,i,i,i)(0,0,S,S);draw=g('DrawArrays',None,u,i,i);read=g('ReadPixels',None,i,i,i,i,u,u,p);err=g('GetError',u)
def run(x=0,y=0):
 uniform(uni,x,y);draw(4,0,3);a=np.empty((S,S,4),np.float32);read(0,0,S,S,0x1908,0x1406,a.ctypes.data_as(p));assert err()==0;assert np.isfinite(a).all();return a
a=run(); a1=run(1,0); ex=np.abs(a1-a).max(axis=(0,1));del a1
a1=run(0,1);ey=np.abs(a1-a).max(axis=(0,1));del a1
eps=0.0000019073486328125 # 1/524288 UV, within float precision at the 384mm tile
dx=(run(eps,0)[:,:,0]-run(-eps,0)[:,:,0])/(2*eps);dy=(run(0,eps)[:,:,0]-run(0,-eps)[:,:,0])/(2*eps)
# Exclude deposit shoulder margins for tail values not medians; analytic derivative is C2 at footprint edge.
def values(v):return [round(float(q),7) for q in np.percentile(v,[0,5,50,95,99,100])]
f32=a.copy();np.save(out/'film-evaluated.npy',f32)
height=a[:,:,0];rough=a[:,:,3]
slope=a[:,:,1:3]*(1e-6/0.384)
nrm=np.dstack((-slope,np.ones((S,S),dtype=np.float32)));nrm/=np.maximum(1e-7,np.linalg.norm(nrm,axis=2)[:,:,None])
# glReadPixels returns bottom-to-top; PNG scan order is top-to-bottom; retain tangent +Y as +green.
write=lambda nm,arr:Image.fromarray(np.ascontiguousarray(arr[::-1])).save(out/nm)
write('roughness.png',np.round(255*rough).astype(np.uint8));write('normalgl.png',np.round(255*(0.5+nrm*.5)).astype(np.uint8))
write('height16.png',np.round(65535*np.clip((height+30)/80,0,1)).astype(np.uint16))
binder=np.asarray([.335,.390,.355]);lin=np.where(binder<=.04045,binder/12.92,((binder+.055)/1.055)**2.4)
rgb=lin[None,None,:]*(1+0.12*(.38-rough[:,:,None])); srgb=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055);write('basecolor.png',np.round(srgb*255).astype(np.uint8))
delta=np.sqrt(((dx-a[:,:,1])*1e-6/.384)**2+((dy-a[:,:,2])*1e-6/.384)**2)
hashbytes=lambda z:hashlib.sha256(z).hexdigest()
receipt={'scope':'actual shared film-profile include compiled and evaluated with OpenGL ES on EGL; CPU llvmpipe when reported. Not a Godot beauty render or GPU target performance.', 'gl_vendor':getstr(0x1f00).decode(),'gl_renderer':getstr(0x1f01).decode(),'gl_version':getstr(0x1f02).decode(),'resolution':[S,S],'tile_m':[.384,.384],'sample_count':S*S,'percentiles':[0,5,50,95,99,100],'height_micrometres':values(height),'roughness':values(rough),'slope_m_per_m':values(np.linalg.norm(slope,axis=2)),'normal_finite_difference_error_m_per_m':values(delta),'native_shader_src_sha256':hashbytes(args.profile.read_bytes()),'periodic_x_max_absolute_error_height_dhdu_dhdv_roughness':list(map(float,ex)),'periodic_y_max_absolute_error_height_dhdu_dhdv_roughness':list(map(float,ey)),'map_hashes':{x.name:hashbytes(x.read_bytes()) for x in sorted(out.glob('*.png'))}}
(out/'profile-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
