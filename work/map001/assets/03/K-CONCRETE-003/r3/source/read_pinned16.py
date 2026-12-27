"""Read only supplier-pinned 16-bit PNG samples. Preserve original RGB/gray with no gamma transform."""
from ctypes import CDLL,POINTER,c_char_p,c_void_p,c_uint,c_int,c_size_t,string_at,byref
from ctypes.util import find_library
import struct,numpy as np
from pathlib import Path
L=CDLL(find_library('png16'));C=CDLL(None)
def bind(lib,name,args,out):a=getattr(lib,name);a.argtypes=args;a.restype=out;return a
fo=bind(C,'fopen',[c_char_p,c_char_p],c_void_p);fc=bind(C,'fclose',[c_void_p],c_int)
ver=bind(L,'png_get_libpng_ver',[c_void_p],c_char_p);mk=bind(L,'png_create_read_struct',[c_char_p,c_void_p,c_void_p,c_void_p],c_void_p)
info=bind(L,'png_create_info_struct',[c_void_p],c_void_p);ini=bind(L,'png_init_io',[c_void_p,c_void_p],None)
rd=bind(L,'png_read_png',[c_void_p,c_void_p,c_int,c_void_p],None);rows=bind(L,'png_get_rows',[c_void_p,c_void_p],POINTER(c_void_p))
rb=bind(L,'png_get_rowbytes',[c_void_p,c_void_p],c_size_t);de=bind(L,'png_destroy_read_struct',[POINTER(c_void_p),POINTER(c_void_p),POINTER(c_void_p)],None)
def load_boxes(path,boxes):
 p=Path(path)
 with p.open('rb') as f:head=f.read(33)
 w,h,bits,typ,_,_,inter=struct.unpack('>IIBBBBB',head[16:29]);ch={0:1,2:3}.get(typ);assert (w,h,bits)==(4096,4096,16) and ch and not inter
 fp=fo(str(p).encode(),b'rb');a=c_void_p(mk(ver(None),None,None,None));m=c_void_p(info(a));ini(a,fp);rd(a,m,0,None);r=rows(a,m);assert rb(a,m)==w*ch*2
 outputs=[]
 for x0,y0,x1,y1 in boxes:
  assert 0<=x0<x1<=w and 0<=y0<y1<=h;ob=np.empty((y1-y0,x1-x0,ch),'f')
  for y in range(y0,y1):ob[y-y0]=np.frombuffer(string_at(r[y]+x0*ch*2,(x1-x0)*ch*2),dtype='>u2').reshape(x1-x0,ch).astype('f')/65535.
  outputs.append(ob)
 de(byref(a),byref(m),None);fc(fp);return outputs

