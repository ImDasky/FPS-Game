/* Input: de-inflated, interleaved RGB16 rows (PNG type 2). Recover the exact original red words and report channel disagreement, without gamma or precision loss. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int pth(int a,int b,int c){int p=a+b-c,A=abs(p-a),B=abs(p-b),C=abs(p-c);return A<=B&&A<=C?a:B<=C?b:c;}
int main(int ac,char**av){if(ac!=5)return 1;int w=atoi(av[1]),h=atoi(av[2]),maxdiff=0;long n=(long)w*6;FILE*in=fopen(av[3],"rb"),*out=fopen(av[4],"wb");if(!in||!out||w<1||w>8192||h<1||h>8192)return 2;unsigned char *row=calloc(n,1),*last=calloc(n,1),*gray=malloc(w*2),*tmp;for(int y=0;y<h;y++){int f=fgetc(in);if(f<0||f>4||fread(row,1,n,in)!=n)return 3;for(long i=0;i<n;i++){int a=i<6?0:row[i-6],b=last[i],c=i<6?0:last[i-6];row[i]+=(f==0?0:f==1?a:f==2?b:f==3?((a+b)/2):pth(a,b,c));}
for(int x=0;x<w;x++){unsigned char*rr=row+x*6;gray[2*x]=rr[0];gray[2*x+1]=rr[1];int rv=(rr[0]<<8)|rr[1],gv=(rr[2]<<8)|rr[3],bv=(rr[4]<<8)|rr[5];if(abs(rv-gv)>maxdiff)maxdiff=abs(rv-gv);if(abs(rv-bv)>maxdiff)maxdiff=abs(rv-bv);}
if(fwrite(gray,1,w*2,out)!=(size_t)w*2)return 4;tmp=row;row=last;last=tmp;}printf("max_original_RGB16_channel_disagreement=%d\n",maxdiff);return fgetc(in)!=EOF||fclose(out);}
