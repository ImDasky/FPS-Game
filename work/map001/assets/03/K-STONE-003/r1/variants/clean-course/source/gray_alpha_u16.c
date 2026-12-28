/* Exact PNG unfilter for an opaque 16-bit YA (color type 4) supplier height.
   Input verified PNG already IDAT-inflated one scanline/filter at a time.
   Emits the original unsigned two-byte big-endian grayscale samples: no
   color conversion/gamma/roundtrip, and no interpretation of alpha as Z. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int paeth(int a,int b,int c) {
  int p=a+b-c,da=abs(p-a),db=abs(p-b),dc=abs(p-c);
  return da<=db && da<=dc?a:db<=dc?b:c;
}
int main(int argc,char **argv){
 if(argc!=5)return 1;
 size_t w=strtoul(argv[1],0,10),h=strtoul(argv[2],0,10),n=w*4;
 FILE *in=fopen(argv[3],"rb"),*out=fopen(argv[4],"wb");
 if(!in||!out||w>16384||h>16384)return 2;
 uint8_t *row=calloc(n,1),*old=calloc(n,1),*gray=malloc(w*2);
 unsigned amin=65535,amax=0;
 for(size_t y=0;y<h;++y){
  int type=fgetc(in);if(type<0||type>4||fread(row,1,n,in)!=n)return 3;
  for(size_t i=0;i<n;++i){
   int a=i>=4?row[i-4]:0,b=old[i],c=i>=4?old[i-4]:0;
   switch(type){case 0:break;case 1:row[i]+=a;break;case 2:row[i]+=b;break;case 3:row[i]+=(a+b)/2;break;case 4:row[i]+=paeth(a,b,c);break;}
  }
  for(size_t j=0;j<w;++j){gray[2*j]=row[4*j];gray[2*j+1]=row[4*j+1];unsigned a=((unsigned)row[4*j+2]<<8)|row[4*j+3];if(a<amin)amin=a;if(a>amax)amax=a;}
  if(fwrite(gray,1,w*2,out)!=w*2)return 4;
  uint8_t *sw=old;old=row;row=sw;
 }
 fprintf(stderr,"supplier exact alpha [%u,%u], excluded from height\n",amin,amax);return fgetc(in)!=EOF||fclose(out);
}
