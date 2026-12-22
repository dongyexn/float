#include <math.h>
#include <stdlib.h>
// P: screen x,y,z (z up = near) ; N normals (view) ; C colors per vertex ; F tris ; wire: E flags per tri edge
void ras(int W,int H,const float*P,const float*N,const float*C,const int*F,const unsigned char*E,int nf,int two,float wire,float*rgb,float*zb){
 for(int t=0;t<nf;t++){const int a=F[t*3],b=F[t*3+1],c=F[t*3+2];const float*A=P+a*3,*B=P+b*3,*D=P+c*3;
  float ar=(B[0]-A[0])*(D[1]-A[1])-(B[1]-A[1])*(D[0]-A[0]);if(fabsf(ar)<1e-9)continue;int back=ar>0;/* y down */
  if(back&&!two)continue;
  int x0=fmaxf(0,floorf(fminf(A[0],fminf(B[0],D[0])))),x1=fminf(W-1,ceilf(fmaxf(A[0],fmaxf(B[0],D[0]))));
  int y0=fmaxf(0,floorf(fminf(A[1],fminf(B[1],D[1])))),y1=fminf(H-1,ceilf(fmaxf(A[1],fmaxf(B[1],D[1]))));
  float la=hypotf(D[0]-B[0],D[1]-B[1]),lb=hypotf(D[0]-A[0],D[1]-A[1]),lc=hypotf(B[0]-A[0],B[1]-A[1]);
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
   float u=((B[0]-px)*(D[1]-py)-(B[1]-py)*(D[0]-px))/ar,v=((D[0]-px)*(A[1]-py)-(D[1]-py)*(A[0]-px))/ar,w=1-u-v;if(u<-1e-6||v<-1e-6||w<-1e-6)continue;
   float z=u*A[2]+v*B[2]+w*D[2];int i=y*W+x;if(z<=zb[i])continue;zb[i]=z;
   float n[3];for(int k=0;k<3;k++)n[k]=u*N[a*3+k]+v*N[b*3+k]+w*N[c*3+k];float l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-9f;for(int k=0;k<3;k++)n[k]/=l;if(back)for(int k=0;k<3;k++)n[k]=-n[k];
   float d=fmaxf(0,n[0]*-.28f+n[1]*.62f+n[2]*.73f),h=.5f+.5f*n[1];float rim=1-.42f*fminf(1,fmaxf(0,(1-fabsf(n[2])-.62f)/.35f));
   float s=(.30f+.30f*h+.52f*d)*rim*(back?.55f:1);
   for(int k=0;k<3;k++){float c0=u*C[a*3+k]+v*C[b*3+k]+w*C[c*3+k];rgb[i*3+k]=fminf(1,c0*s);}
   if(wire>0&&E){float ar2=fabsf(ar);float da=u*ar2/(la+1e-6f),db=v*ar2/(lb+1e-6f),dc=w*ar2/(lc+1e-6f);if(((E[t]&1)&&da<wire)||((E[t]&2)&&db<wire)||((E[t]&4)&&dc<wire)){rgb[i*3]=rgb[i*3]*.35f+.05f;rgb[i*3+1]=rgb[i*3+1]*.35f+.12f;rgb[i*3+2]=rgb[i*3+2]*.35f+.4f;}}
  }}}
