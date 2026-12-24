"""Small standalone offscreen GLES3 runner for the unchanged registered powder_profile.gdshaderinc. CPU Mesa when reported."""
from pathlib import Path
from PIL import Image
import ctypes as C, ctypes.util, numpy as np,os
os.environ.setdefault('EGL_PLATFORM','surfaceless')
class Fields:
 def __init__(self,profile,pngdir):
  u=C.c_uint;i=C.c_int;f=C.c_float;p=C.c_void_p;s=C.c_char_p;self.C=C;self.u=u;self.i=i;self.p=p
  egl=C.CDLL(C.util.find_library('EGL'));gl=C.CDLL(C.util.find_library('GLESv2'));self.gl=gl;self.egl=egl
  def bind(lib,n,r,*x):
   fn=getattr(lib,n);fn.restype=r;fn.argtypes=x;return fn
  A=lambda v:(i*len(v))(*v);E=lambda n,r,*x:bind(egl,'egl'+n,r,*x);G=lambda n,r,*x:bind(gl,'gl'+n,r,*x);self.G=G
  display=E('GetDisplay',p,p)(None);maj=i();minr=i();assert E('Initialize',u,p,C.POINTER(i),C.POINTER(i))(display,C.byref(maj),C.byref(minr))
  cfg=p();num=i();assert E('ChooseConfig',u,p,C.POINTER(i),C.POINTER(p),i,C.POINTER(i))(display,A([0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3038]),C.byref(cfg),1,C.byref(num)) and num.value==1
  assert E('BindAPI',u,u)(0x30a0);sur=E('CreatePbufferSurface',p,p,p,C.POINTER(i))(display,cfg,A([0x3057,1,0x3056,1,0x3038]));context=E('CreateContext',p,p,p,p,C.POINTER(i))(display,cfg,None,A([0x3098,3,0x3038]));assert E('MakeCurrent',u,p,p,p,p)(display,sur,sur,context)
  self.renderer=G('GetString',s,u)(0x1f01).decode();self.version=G('GetString',s,u)(0x1f02).decode()
  def compile_(kind,src):
   h=G('CreateShader',u,u)(kind);t=s(src.encode());G('ShaderSource',None,u,i,C.POINTER(s),C.POINTER(i))(h,1,C.byref(t),None);G('CompileShader',None,u)(h)
   ok=i();G('GetShaderiv',None,u,u,C.POINTER(i))(h,0x8b81,C.byref(ok))
   if not ok.value:
    b=C.create_string_buffer(4096);G('GetShaderInfoLog',None,u,i,C.POINTER(i),p)(h,len(b),None,b);raise RuntimeError(b.value.decode())
   return h
  pre='#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D;\n'
  vert=compile_(0x8b31,pre+'void main(){vec2 w=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(w*2.0-1.0,0.0,1.0);}')
  frag=compile_(0x8b30,pre+Path(profile).read_text()+'''\nuniform sampler2D fc;uniform sampler2D fr;uniform sampler2D fn;uniform sampler2D points;uniform sampler2D nrms;uniform int mode;uniform float strength;out vec4 o;
void main(){ivec2 at=ivec2(gl_FragCoord.xy);vec3 p=texelFetch(points,at,0).xyz;vec3 n=normalize(texelFetch(nrms,at,0).xyz);vec3 c;vec3 no;float r;powder_metric_fields(fc,fr,fn,p,n,4.0,strength,0.0,c,r,no);o=mode==0?vec4(c,r):vec4(no,1.0); }''')
  pr=G('CreateProgram',u)();att=G('AttachShader',None,u,u);att(pr,vert);att(pr,frag);G('LinkProgram',None,u)(pr);ok=i();G('GetProgramiv',None,u,u,C.POINTER(i))(pr,0x8b82,C.byref(ok));assert ok.value;G('UseProgram',None,u)(pr)
  loc=G('GetUniformLocation',i,u,s);ui=G('Uniform1i',None,i,i);self.ui=ui;self.uf=G('Uniform1f',None,i,f);self.mode=loc(pr,b'mode');self.strength=loc(pr,b'strength')
  for k,name in enumerate([b'fc',b'fr',b'fn',b'points',b'nrms']):ui(loc(pr,name),k)
  self.bindtx=G('BindTexture',None,u,u);self.active=G('ActiveTexture',None,u);self.param=G('TexParameteri',None,u,u,i);self.image=G('TexImage2D',None,u,i,i,i,i,i,u,u,p);self.gen=G('GenTextures',None,i,C.POINTER(u));self.err=G('GetError',u);self.T=[u() for _ in range(6)]
  for t in self.T:self.gen(1,C.byref(t))
  G('PixelStorei',None,u,i)(0x0CF5,1);G('PixelStorei',None,u,i)(0x0D05,1)
  for j,(name,inf,ff) in enumerate([('BaseColor',0x8C43,0x1908),('Roughness',0x8229,0x1903),('NormalGL',0x8051,0x1907)]):
   tex=np.ascontiguousarray(np.asarray(Image.open(Path(pngdir)/('TEX_Frame_Powder_'+name+'.png')).convert('RGBA' if j==0 else ('L' if j==1 else 'RGB'))));self.select(j);self.image(0x0de1,0,inf,tex.shape[1],tex.shape[0],0,ff,0x1401,tex.ctypes.data_as(p))
   self.param(0x0de1,0x2801,0x2703);self.param(0x0de1,0x2800,0x2601);self.param(0x0de1,0x2802,0x2901);self.param(0x0de1,0x2803,0x2901);G('GenerateMipmap',None,u)(0x0de1);er=self.err();assert er==0,(name,hex(er))
  for j in (3,4,5):self.select(j);self.param(0x0de1,0x2801,0x2600);self.param(0x0de1,0x2800,0x2600)
  self.fbo=u();G('GenFramebuffers',None,i,C.POINTER(u))(1,C.byref(self.fbo));G('BindFramebuffer',None,u,u)(0x8d40,self.fbo);self.attach=G('FramebufferTexture2D',None,u,u,u,u,i);self.read=G('ReadPixels',None,i,i,i,i,u,u,p);self.viewport=G('Viewport',None,i,i,i,i);self.draw=G('DrawArrays',None,u,i,i);self.check=G('CheckFramebufferStatus',u,u);self.dims=None
 def select(self,j):self.active(0x84c0+j);self.bindtx(0x0de1,self.T[j])
 def evaluate(self,pos,norm,strength=1.0):
  H,W=pos.shape[:2];ones=np.ones((H,W,1),np.float32)
  for k,arr in ((3,pos),(4,norm)):
   buf=np.ascontiguousarray(np.concatenate([arr,ones],axis=2),dtype=np.float32);self.select(k);self.image(0x0de1,0,0x8814,W,H,0,0x1908,0x1406,buf.ctypes.data_as(self.p))
  if self.dims!=(W,H):
   self.select(5);self.image(0x0de1,0,0x8814,W,H,0,0x1908,0x1406,None);self.attach(0x8d40,0x8ce0,0x0de1,self.T[5],0);assert self.check(0x8d40)==0x8cd5;self.dims=(W,H)
  self.viewport(0,0,W,H);self.uf(self.strength,strength);out=[]
  for mode in [0,1]:
   self.ui(self.mode,mode);self.draw(4,0,3);a=np.empty((H,W,4),np.float32);self.read(0,0,W,H,0x1908,0x1406,a.ctypes.data_as(self.p));assert self.err()==0 and np.isfinite(a).all();out.append(a)
  return out[0],out[1][:,:,:3]
