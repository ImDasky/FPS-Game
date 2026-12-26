"""Read a pinned 16-bit straight PNG crop with libpng identity transform (no gamma, no implicit alpha or bit truncation)."""
from ctypes import CDLL,POINTER,c_char_p,c_void_p,c_uint,c_int,c_size_t,c_ubyte,string_at,byref
from ctypes.util import find_library
import struct,numpy as np
from pathlib import Path
L=CDLL(find_library('png16'));C=CDLL(None)
def bind(lib,name,types,out):
 a=getattr(lib,name);a.argtypes=types;a.restype=out;return a
fopen=bind(C,'fopen',[c_char_p,c_char_p],c_void_p);fclose=bind(C,'fclose',[c_void_p],c_int)
version=bind(L,'png_get_libpng_ver',[c_void_p],c_char_p)
make=bind(L,'png_create_read_struct',[c_char_p,c_void_p,c_void_p,c_void_p],c_void_p)
info=bind(L,'png_create_info_struct',[c_void_p],c_void_p);ini=bind(L,'png_init_io',[c_void_p,c_void_p],None)
rd=bind(L,'png_read_png',[c_void_p,c_void_p,c_int,c_void_p],None)
rows=bind(L,'png_get_rows',[c_void_p,c_void_p],POINTER(c_void_p));rowbytes=bind(L,'png_get_rowbytes',[c_void_p,c_void_p],c_size_t)
destroy=bind(L,'png_destroy_read_struct',[POINTER(c_void_p),POINTER(c_void_p),POINTER(c_void_p)],None)
def load_crop(p,x0,y0,x1,y1):
 p=Path(p);f=p.open('rb');head=f.read(33);f.close();w,h,bits,typ,_,_,interlace=struct.unpack('>IIBBBBB',head[16:29]);ch={0:1,2:3,4:2,6:4}.get(typ)
 assert bits==16 and ch and not interlace and 0<=x0<x1<=w and 0<=y0<y1<=h
 fp=fopen(str(p).encode(),b'rb');assert fp
 read=c_void_p(make(version(None),None,None,None));meta=c_void_p(info(read));ini(read,fp);rd(read,meta,0,None);rowsize=rowbytes(read,meta);assert rowsize==w*ch*2;rr=rows(read,meta)
 a=np.empty((y1-y0,x1-x0,ch),dtype=np.uint16)
 for y in range(y0,y1):
  bb=string_at(rr[y]+x0*ch*2,(x1-x0)*ch*2);a[y-y0]=np.frombuffer(bb,dtype='>u2').reshape(-1,ch)
 destroy(byref(read),byref(meta),None);fclose(fp)
 return a
