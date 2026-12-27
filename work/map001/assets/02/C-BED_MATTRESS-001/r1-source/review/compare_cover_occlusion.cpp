// Honest software depth diagnostic, not a game screenshot. Measure whether genuine mattress/cord interrupts the intended visible thrown cloth, at identical Blender camera and projection in both versions.
#include <vector>
#include <string>
#include <array>
#include <fstream>
#include <sstream>
#include <iostream>
#include <cmath>
#include <cstdlib>
#include <algorithm>
using namespace std;
struct V {double x,y,z;V operator+(V t)const{return{x+t.x,y+t.y,z+t.z};}V operator-(V t)const{return{x-t.x,y-t.y,z-t.z};}V operator*(double n)const{return{x*n,y*n,z*n};}};
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}V norm(V v){return v*(1./sqrt(dot(v,v)));}
struct screen{double x,y,d;V q;};struct cell{float d=1.e7;V q{0,0,0};};using buf=vector<cell>;
int main(int ac,char**av){if(ac<5)return 1;string base=av[1],tier=av[2],view=av[3],dest=av[4];const int W=900,H=660;double focal=44.*W/36.;V camera{-1.88,1.48,2.18},focus{0,.34,.02};if(view=="right"){camera={1.88,1.48,2.18};}else if(view=="front"){camera={.05,1.31,2.60};}else if(view=="standing"){camera={1.56,1.55,1.77};focus={0,.34,.04};focal=46.*W/36.;}
V fw=norm(focus-camera),rt=norm(cross(fw,{0,1,0})),up=cross(rt,fw);vector<buf> layers(3,buf(W*H));int triangles=0;
for(int type=0;type<3;type++){string names[]{"blanket","ticking","welt"};ifstream f(base+"/SM_Mere_"+names[type]+"_"+tier+".obj");if(!f.good())return 2;vector<screen> v;string ln;auto&layer=layers[type];
while(getline(f,ln)){if(ln.rfind("v ",0)==0){istringstream ss(ln.substr(2));V p;ss>>p.x>>p.y>>p.z;V t=p-camera;double d=dot(t,fw);v.push_back({W*.5+focal*dot(t,rt)/d,H*.5-focal*dot(t,up)/d,d,p});}else if(ln.rfind("f ",0)==0){triangles++;istringstream ss(ln.substr(2));array<screen,3> T;for(int j=0;j<3;j++){string s;ss>>s;T[j]=v[stoi(s)-1];}auto a=T[0],b=T[1],c=T[2];double den=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y);if(abs(den)<1.e-10)continue;int x0=max(0,(int)floor(min({a.x,b.x,c.x}))),x1=min(W-1,(int)ceil(max({a.x,b.x,c.x})));int y0=max(0,(int)floor(min({a.y,b.y,c.y}))),y1=min(H-1,(int)ceil(max({a.y,b.y,c.y})));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){double cx=x+.5,cy=y+.5,i=((b.y-c.y)*(cx-c.x)+(c.x-b.x)*(cy-c.y))/den,j=((c.y-a.y)*(cx-c.x)+(a.x-c.x)*(cy-c.y))/den,k=1.-i-j;if(min({i,j,k})<-1.e-7)continue;double d=1./(i/a.d+j/b.d+k/c.d);auto&dest=layer[y*W+x];if(d<dest.d){dest.d=d;dest.q=(a.q*(i/a.d)+b.q*(j/b.d)+c.q*(k/c.d))*d;}}
}}}
ofstream repro;if(ac>5){repro.open(av[5]);repro<<"x_px,y_px,under_x_m,under_y_m,under_z_m,cloth_x_m,cloth_y_m,cloth_z_m,ray_error_mm\n";}int seen=0,bad=0,wb=0,txb=0;double worst=0.;vector<unsigned char> ppm(W*H*3,245);
for(int yy=1;yy<H-1;yy++)for(int xx=1;xx<W-1;xx++){int i=yy*W+xx;auto B=layers[0][i],D=layers[1][i],E=layers[2][i];auto M=D.d<E.d?D:E;bool world=(M.q.z>.29&&M.q.y>.435&&M.q.y<.455&&(abs(M.q.x)>.402||M.q.z>.904));bool bmasked=B.d<1.e6&&layers[0][i-1].d<1.e6&&layers[0][i+1].d<1.e6&&layers[0][i-W].d<1.e6&&layers[0][i+W].d<1.e6;bool overlap=world&&bmasked;unsigned char *pix=&ppm[i*3];
 if(M.d<1.e6||B.d<1.e6){pix[0]=191;pix[1]=187;pix[2]=179;}if(B.d<M.d){pix[0]=160;pix[1]=82;pix[2]=52;}if(overlap){seen++;double deficit=B.d-M.d;if(deficit>.0004){if(repro.is_open()){repro<<xx<<","<<yy<<","<<M.q.x<<","<<M.q.y<<","<<M.q.z<<","<<B.q.x<<","<<B.q.y<<","<<B.q.z<<","<<deficit*1000<<"\n";}bad++;worst=max(worst,deficit);if(E.d<D.d)wb++;else txb++;pix[0]=255;pix[1]=26;pix[2]=37;}}}
ofstream o(dest,ios::binary);o<<"P6\n"<<W<<" "<<H<<"\n255\n";o.write((char*)ppm.data(),ppm.size());cout<<"{\"tier\":\""<<tier<<"\",\"view\":\""<<view<<"\",\"measured_overlay_pixels\":"<<seen<<",\"outer_skin_occlusion_deficit_pixels\":"<<bad<<",\"of_which_sewn_piping\":"<<wb<<",\"of_which_mattress\":"<<txb<<",\"max_ray_depth_deficit_mm\":"<<worst*1000<<",\"triangles_read\":"<<triangles<<"}\n";
}
