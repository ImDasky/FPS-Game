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
int main(int ac,char**av){if(ac!=3)return 3;string dir=av[1];ofstream out(av[2]);out<<"{\n";bool both=true;for(int h=0;h<2;++h){string tier=h?"Far":"Near";auto u=readb<float>(dir+"/"+tier+".uv2");auto i=readb<int32_t>(dir+"/"+tier+".indices");map<int,vector<T>> cells;unsigned bad=0,over=0;double maxover=0,mind=1e20,best=0,challenge=0;uint64_t pairs=0;
 for(size_t j=0;j<i.size();j+=3){T face;int cell=-1;for(int k=0;k<3;k++){double x=u[2*i[j+k]],y=u[2*i[j+k]+1];int ax=floor(x*20),ay=floor(y*20),c=ax+ay*20;if(x<0||y<0||x>=1||y>=1||ax<0||ay<0||ax>19||ay>19||(cell>=0&&cell!=c))bad++;cell=c;face.p[k]={x*1024.,y*1024.};}
  face.area=fabs(side(face.p[0],face.p[1],face.p[2]))*.5;mind=min(mind,face.area);auto a=face.p[0],b=face.p[1],c=face.p[2];face.l=min({a.x,b.x,c.x});face.r=max({a.x,b.x,c.x});face.b=min({a.y,b.y,c.y});face.t=max({a.y,b.y,c.y});if(face.area>best){best=face.area;challenge=overlap(face,face);}cells[cell].push_back(face);}
 for(const auto& g:cells){const auto& faces=g.second;for(size_t a=0;a<faces.size();a++)for(size_t b=a+1;b<faces.size();b++){pairs++;double ar=overlap(faces[a],faces[b]);maxover=max(maxover,ar);if(ar>0.0002)over++;}}
 bool ok=bad==0&&cells.size()==391&&mind>0.0002&&over==0&&challenge>10;both=both&&ok;out<<"  \""<<tier<<"\":{\"native_triangles\":"<<i.size()/3<<",\"occupied_distinct_cells\":"<<cells.size()<<",\"face_out_of_bounds_or_mixed_cells\":"<<bad<<",\"within_cell_triangle_pairs_tested\":"<<pairs<<",\"overlaps_over_0_0002_sqpx\":"<<over<<",\"largest_pair_overlap_sqpx\":"<<maxover<<",\"smallest_triangle_sqpx\":"<<mind<<",\"maximum_positive_control_duplicate_area_sqpx\":"<<challenge<<",\"pass\":"<<(ok?"true":"false")<<"},\n";}
 out<<"  \"per_atlas_px\":[1024,1024],\"pass\":"<<(both?"true":"false")<<",\"scope\":\"native emitted UV2; no baked lighting assertion; 0.0002 sq px numerical tolerance\"\n}\n";return both?0:4;}
