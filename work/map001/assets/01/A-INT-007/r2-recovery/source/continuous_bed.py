"""Constrained triangulation of a real continuous metric mortar sheet with holes, not separate intersecting quads.
Only dependency is the standard GEOS C API (3.11+); no third-party geometry. Input/output metres.
GEOS does not invent vertices. The original aperture outlines and tile contours form the actual physical shell."""
import ctypes as C,ctypes.util
G=C.CDLL(ctypes.util.find_library('geos_c'));P=C.c_void_p;U=C.c_uint;D=C.c_double
def f(n,ret,*args):
 a=getattr(G,n);a.restype=ret;a.argtypes=list(args);return a
init=f('GEOS_init_r',P);finish=f('GEOS_finish_r',None,P);reader=f('GEOSWKTReader_create_r',P,P);read=f('GEOSWKTReader_read_r',P,P,P,C.c_char_p);valid=f('GEOSisValid_r',C.c_byte,P,P);triang=f('GEOSConstrainedDelaunayTriangulation_r',P,P,P);num=f('GEOSGetNumGeometries_r',C.c_int,P,P);item=f('GEOSGetGeometryN_r',P,P,P,C.c_int);ring=f('GEOSGetExteriorRing_r',P,P,P);seq=f('GEOSGeom_getCoordSeq_r',P,P,P);getx=f('GEOSCoordSeq_getX_r',C.c_int,P,P,U,C.POINTER(D));gety=f('GEOSCoordSeq_getY_r',C.c_int,P,P,U,C.POINTER(D));geomfree=f('GEOSGeom_destroy_r',None,P,P);readerfree=f('GEOSWKTReader_destroy_r',None,P,P);area=f('GEOSArea_r',C.c_int,P,P,C.POINTER(D))
def generate(loops):
 h=init();rd=reader(h)
 st='POLYGON ('+','.join('('+','.join('%.9f %.9f'%xy for xy in L+[L[0]])+')' for L in loops)+')';poly=read(h,rd,st.encode());assert poly and valid(h,poly)==1,'overlap or invalid real 2D mortar boundaries'
 result=triang(h,poly);assert result;N=num(h,result);assert N>0;T=[];s=0
 for i in range(N):
  S=seq(h,ring(h,item(h,result,i)));xy=[]
  for j in range(3):
   x=D();y=D();assert getx(h,S,j,C.byref(x)) and gety(h,S,j,C.byref(y));xy.append((x.value,y.value))
  a,b,c=xy;A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);assert abs(A)>1e-10;s+=abs(A)*.5;T.append(xy if A>0 else [a,c,b])
 want=D();assert area(h,poly,C.byref(want));assert abs(s-want.value)<1e-8
 geomfree(h,result);geomfree(h,poly);readerfree(h,rd);finish(h);return T
