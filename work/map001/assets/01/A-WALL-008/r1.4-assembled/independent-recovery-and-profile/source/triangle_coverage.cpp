// Deterministic geometric coverage check of native imported triangles. No hardware or screenshot dependency.
#include <cmath>
#include <algorithm>
#include <cstdint>
extern "C" void coverage(const float* p,int n,const double* cam,const double* axes,double f,int w,int h,double dx,unsigned char* pixels){
 for(int i=0;i<n;i++){double sx[3],sy[3];bool fail=false;
  for(int j=0;j<3;j++){double q[3]={p[i*9+j*3+0]+dx-cam[0],p[i*9+j*3+1]-cam[1],p[i*9+j*3+2]-cam[2]};
   double x=q[0]*axes[0]+q[1]*axes[1]+q[2]*axes[2],y=q[0]*axes[3]+q[1]*axes[4]+q[2]*axes[5],z=q[0]*axes[6]+q[1]*axes[7]+q[2]*axes[8];if(z<=0.01){fail=true;break;}
   sx[j]=w*0.5+f*x/z;sy[j]=h*0.5-f*y/z;
  } if(fail)continue;
  int x0=std::max(0,(int)std::ceil(*std::min_element(sx,sx+3)-.5)),x1=std::min(w-1,(int)std::floor(*std::max_element(sx,sx+3)-.5));
  int y0=std::max(0,(int)std::ceil(*std::min_element(sy,sy+3)-.5)),y1=std::min(h-1,(int)std::floor(*std::max_element(sy,sy+3)-.5));if(x0>x1||y0>y1)continue;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){if(pixels[y*w+x])continue;
   double a=(sx[1]-sx[0])*(y+.5-sy[0])-(sy[1]-sy[0])*(x+.5-sx[0]),b=(sx[2]-sx[1])*(y+.5-sy[1])-(sy[2]-sy[1])*(x+.5-sx[1]),c=(sx[0]-sx[2])*(y+.5-sy[2])-(sy[0]-sy[2])*(x+.5-sx[2]);
   if((a>=-1e-7&&b>=-1e-7&&c>=-1e-7)||(a<=1e-7&&b<=1e-7&&c<=1e-7))pixels[y*w+x]=1;
  }
 }
}
