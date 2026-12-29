// Verify every native-emitted secondary-UV triangle, per real atlas cell, with exact convex clipping in pixel-space.
// Supports the shipped or authored resource. An intentionally duplicated real face must be detected.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <vector>
#include <string>
using namespace std;
struct P{double x,y;}; struct T{array<P,3> p;double l,r,b,t,area;};
double side(P a,P b,P c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
double polyarea(const vector<P>&p){double a=0;if(p.size()<3)return 0;for(size_t i=0;i<p.size();i++)a+=p[i].x*p[(i+1)%p.size()].y-p[i].y*p[(i+1)%p.size()].x;return fabs(a)*.5;}
double overlap(const T&a,const T&b){
 if(min(a.r,b.r)<=max(a.l,b.l)+1e-10||min(a.t,b.t)<=max(a.b,b.b)+1e-10)return 0;
 vector<P> poly(a.p.begin(),a.p.end());auto clip=b.p;if(side(clip[0],clip[1],clip[2])<0)swap(clip[1],clip[2]);
 for(int e=0;e<3;++e){vector<P> n;if(poly.size()<3)return 0;const P u=clip[(e+2)%3],v=clip[e];P q=poly.back();double sq=side(u,v,q);
  for(P z:poly){double sz=side(u,v,z);bool iq=sq>=-1e-11,iz=sz>=-1e-11;if(iq!=iz){double t=sq/(sq-sz);n.push_back({q.x+(z.x-q.x)*t,q.y+(z.y-q.y)*t});} if(iz)n.push_back(z);q=z;sq=sz;}poly.swap(n);}
 return polyarea(poly);}
template<class X>vector<X> readb(string n){ifstream file(n,ios::binary|ios::ate);auto l=file.tellg();if(l<=0)throw invalid_argument(n);file.seekg(0);vector<X> out(size_t(l)/sizeof(X));file.read(reinterpret_cast<char*>(out.data()),l);return out;}

// Analyse every actual emitted UV triangle against its spatial neighbors across all islands,
// independent of the manufacturing chart IDs and idealized source. Real contact edges may meet.
int main(int ac,char**av){
 if(ac!=3)return 3;string dir=av[1];ofstream out(av[2]);out.precision(12);out<<"{\n";bool good=true;
 for(int h=0;h<2;++h){string role=h?"SegmentedStoneDoorReveals":"RakedHeadstoneCourse";double dim=512,high=h?384:256; int expected=h?8808:22452;
 auto u=readb<float>(dir+"/"+role+".uv2");auto i=readb<int32_t>(dir+"/"+role+".ids");
 vector<T> tris;vector<int> last(i.size()/3,-1);map<int,vector<int>> grid; unsigned over=0,outside=0;uint64_t pairs=0;double mn=1e30,mx=0,mxo=0,challenge=0;
 for(size_t k=0;k<i.size();k+=3){T f;for(int j=0;j<3;++j){double x=double(u[2*i[k+j]])*dim,y=double(u[2*i[k+j]+1])*high;
 f.p[j]={x,y};if(x<=0||y<=0||x>=dim||y>=high)outside++;}
 auto a=f.p[0],b=f.p[1],c=f.p[2];f.l=min({a.x,b.x,c.x});f.r=max({a.x,b.x,c.x});f.b=min({a.y,b.y,c.y});f.t=max({a.y,b.y,c.y});
 f.area=fabs(side(a,b,c))*.5;mn=min(mn,f.area);if(f.area>mx){mx=f.area;challenge=overlap(f,f);}
 vector<int> cells;int id=tris.size();for(int x=floor(f.l/8);x<=floor(f.r/8);++x)for(int y=floor(f.b/8);y<=floor(f.t/8);++y){int cell=y*512+x;cells.push_back(cell);auto p=grid.find(cell);
 if(p==grid.end())continue;for(int j:p->second)if(last[j]!=id){last[j]=id;++pairs;double z=overlap(f,tris[j]);mxo=max(mxo,z);if(z>0.0002)++over;}}
 for(int c:cells)grid[c].push_back(id);tris.push_back(f);}
 bool ok=tris.size()==size_t(expected)&&outside==0&&mn>0.0002&&over==0&&challenge>4;
 good=good&&ok;out<<"  \""<<role<<"\":{\"faces\":"<<tris.size()<<",\"atlas_px\":"<<"[512,"<<high<<"]"<<",\"broadphase_candidate_pairs\":"<<pairs<<",\"native_uv_corners_outside_atlas\":"<<outside<<",\"smallest_positive_area_sqpx\":"<<mn<<",\"largest_face_sqpx\":"<<mx<<",\"largest_competing_overlap_sqpx\":"<<mxo<<",\"duplicate_real_face_negative_control_sqpx\":"<<challenge<<",\"overlap_pairs_over_0_0002_sqpx\":"<<over<<",\"pass\":"<<(ok?"true":"false")<<"},\n";
 }out<<"  \"scope\":\"All actual output triangles from reread Godot resources. No GPU or baked-light claim.\",\n  \"pass\":"<<(good?"true":"false")<<"\n}\n";return good?0:4;}
