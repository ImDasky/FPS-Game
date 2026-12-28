// Triangle ID and material witness for actual metre-native Nerlow OBJ. X,Y are screen samples and Z=1/camera depth. No graphics driver or FPS budget is inferred.
#include <cmath>
#include <algorithm>
#include <cstdint>
extern "C" void raster(int w,int h,int nt,const double* v,const int32_t* f,const uint8_t* role,float* depth,uint8_t* id,uint8_t* wire){
 for(int t=0;t<nt;t++){
   const double*a=v+3*f[3*t],*b=v+3*f[3*t+1],*c=v+3*f[3*t+2];
   double det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(std::abs(det)<1e-10)continue;
   int xa=std::max(0,(int)std::floor(std::min(a[0],std::min(b[0],c[0])))),xb=std::min(w-1,(int)std::ceil(std::max(a[0],std::max(b[0],c[0]))));int ya=std::max(0,(int)std::floor(std::min(a[1],std::min(b[1],c[1])))),yb=std::min(h-1,(int)std::ceil(std::max(a[1],std::max(b[1],c[1]))));
   double ea=std::hypot(c[0]-b[0],c[1]-b[1]),eb=std::hypot(c[0]-a[0],c[1]-a[1]),ec=std::hypot(b[0]-a[0],b[1]-a[1]),absdet=std::abs(det);
   for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){
    double dx=x+.5-a[0],dy=y+.5-a[1];double B=(dx*(c[1]-a[1])-dy*(c[0]-a[0]))/det,C=((b[0]-a[0])*dy-(b[1]-a[1])*dx)/det,A=1-B-C;
    if(A<0||B<0||C<0)continue;double z=A*a[2]+B*b[2]+C*c[2];int n=y*w+x;if(z<=depth[n])continue;depth[n]=z;id[n]=role[t];wire[n]=(A*absdet<.8*ea||B*absdet<.8*eb||C*absdet<.8*ec);
   }
 }
}
