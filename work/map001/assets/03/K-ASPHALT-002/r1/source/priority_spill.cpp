// Eight-neighbour minimum escape elevation on a measured height grid; outlets are its perimeter.
// Input/output: rows*cols little-endian IEEE float32 on stdin/stdout on a little-endian machine.
#include <vector>
#include <queue>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <utility>
#include <cmath>
int main(int argc,char** argv) {
 if(argc!=3)return 1;int ny=std::atoi(argv[1]),nx=std::atoi(argv[2]);if(ny<2||nx<2||ny>8192||nx>8192)return 2;
 size_t count=size_t(nx)*ny;std::vector<float> z(count);std::vector<unsigned char> seen(count,0);
 if(fread(z.data(),sizeof(float),count,stdin)!=count)return 3;
 using Node=std::pair<float,int>;std::priority_queue<Node,std::vector<Node>,std::greater<Node>> open;
 auto add=[&](int i){if(!seen[i]){seen[i]=1;open.emplace(z[i],i);}};
 for(int j=0;j<nx;j++){add(j);add((ny-1)*nx+j);}for(int i=0;i<ny;i++){add(i*nx);add(i*nx+nx-1);}
 while(!open.empty()){auto [level,k]=open.top();open.pop();
  int x=k%nx,y=k/nx;
  for(int v=-1;v<=1;v++)for(int u=-1;u<=1;u++){
   int xx=x+u,yy=y+v;if(!(u||v)||xx<0||yy<0||xx>=nx||yy>=ny)continue;
   int j=yy*nx+xx;if(seen[j])continue;seen[j]=1;z[j]=std::max(z[j],level);open.emplace(z[j],j);
  }}
 return fwrite(z.data(),sizeof(float),count,stdout)==count?0:4;
}
