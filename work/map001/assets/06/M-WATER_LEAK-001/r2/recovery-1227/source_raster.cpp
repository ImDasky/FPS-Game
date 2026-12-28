// Metric triangle coverage for detached diagnostic. No native framebuffer claim.
#include <cmath>
#include <algorithm>
extern "C" void nearest(int ntri, const int *idx, const double *v,int w,int h,int left,int top,int nx,int ny,int aa,const float *scene_z,float *result){
 // Per vertex [projected x,y; positive eye depth; eye x,y,z; eye normal xyz; native vertex opacity].
 // Per returned supersample [eye depth, eye xyz, normal xyz, native opacity].
 int pw=nx*aa, ph=ny*aa;
 for(int k=0;k<ntri;++k){
  const double *a=v+10*idx[3*k],*b=v+10*idx[3*k+1],*c=v+10*idx[3*k+2];
  if(std::min({a[2],b[2],c[2]})<=.001) continue;
  int x0=std::max(0,int(std::floor((std::min({a[0],b[0],c[0]})-left)*aa-.5))),x1=std::min(pw-1,int(std::ceil((std::max({a[0],b[0],c[0]})-left)*aa-.5)));
  int y0=std::max(0,int(std::floor((std::min({a[1],b[1],c[1]})-top)*aa-.5))),y1=std::min(ph-1,int(std::ceil((std::max({a[1],b[1],c[1]})-top)*aa-.5)));
  if(x1<x0||y1<y0)continue;
  double den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(std::abs(den)<1e-12)continue;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   double px=left+(x+.5)/aa,py=top+(y+.5)/aa;
   double la=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/den,lb=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/den,lc=1-la-lb;
   if(la<-1e-8||lb<-1e-8||lc<-1e-8)continue;la/=a[2];lb/=b[2];lc/=c[2];double z=1/(la+lb+lc);float *o=result+(y*pw+x)*8;
   if(z>=scene_z[(top+y/aa)*w+left+x/aa]-.000001 || (o[0]>0 && z>=o[0]))continue;
   double av[7];for(int i=0;i<7;i++)av[i]=(a[i+3]*la+b[i+3]*lb+c[i+3]*lc)*z;
   if(av[0]*av[3]+av[1]*av[4]+av[2]*av[5]>=0)continue;
   o[0]=z;for(int j=0;j<7;j++)o[j+1]=av[j];
  }
 }
}
