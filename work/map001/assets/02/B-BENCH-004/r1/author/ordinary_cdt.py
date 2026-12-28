"""GEOS ordinary constrained triangulation, preserving the two actual artist-authored apertures. No meshing service or downloaded source."""
import ctypes as C,ctypes.util
import numpy as np
def indices(loops):
 lib=C.CDLL(ctypes.util.find_library('geos_c'));P=C.c_void_p;I=C.c_int;D=C.c_double;S=C.c_char_p
 def fn(n,result,*args):
  f=getattr(lib,n);f.argtypes=args;f.restype=result;return f
 ctx=fn('GEOS_init_r',P)();rd=fn('GEOSWKTReader_create_r',P,P)(ctx);destroy=fn('GEOSGeom_destroy_r',None,P,P);reset=fn('GEOS_finish_r',None,P)
 read=fn('GEOSWKTReader_read_r',P,P,P,S);valid=fn('GEOSisValid_r',C.c_byte,P,P)
 text='POLYGON ('+', '.join('('+', '.join('%.12f %.12f'%tuple(v)for v in np.vstack((lp,lp[:1])))+')'for lp in loops)+')'
 poly=read(ctx,rd,text.encode());assert poly
 if valid(ctx,poly)!=1:
  why=fn('GEOSisValidReason_r',S,P,P)(ctx,poly);raise ValueError('Invalid outer cast contour/receiving opening: '+why.decode())
 tris=fn('GEOSConstrainedDelaunayTriangulation_r',P,P,P)(ctx,poly);assert tris
 num=fn('GEOSGetNumGeometries_r',I,P,P)(ctx,tris);gest=fn('GEOSGetGeometryN_r',P,P,P,I);ring=fn('GEOSGetExteriorRing_r',P,P,P);seq=fn('GEOSGeom_getCoordSeq_r',P,P,P)
 getx=fn('GEOSCoordSeq_getX_r',I,P,P,C.c_uint,C.POINTER(D));gety=fn('GEOSCoordSeq_getY_r',I,P,P,C.c_uint,C.POINTER(D))
 raw=np.vstack(loops);lookup={tuple(np.round(v,7)):i for i,v in enumerate(raw)};assert len(raw)==len(lookup)
 desc=[]
 for i in range(num):
  co=seq(ctx,ring(ctx,gest(ctx,tris,i)));vs=[]
  for j in range(3):
   x,y=D(),D();assert getx(ctx,co,j,C.byref(x)) and gety(ctx,co,j,C.byref(y));vs.append(lookup[(round(x.value,7),round(y.value,7))])
  desc.append(vs)
 destroy(ctx,tris);destroy(ctx,poly);fn('GEOSWKTReader_destroy_r',None,P,P)(ctx,rd);reset(ctx);return np.array(desc,dtype=int)
