// antx.c : instrumented generalised Langton ant.
// usage: antx RULE STEPS PIVOT(R|L|auto) OUTPREFIX
// Plain ant dynamics plus a "pivot-vertex" bookkeeping:
//   while the ant keeps turning the pivot letter it circles one lattice vertex
//   (the "node"); a turn of the other letter transfers it to the diagonally
//   opposite corner of the current cell (it "crosses" the cell).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define S 1024
#define NS (S+1)
#define MAXD 100000
static uint8_t  col[S*S];
static uint64_t vis[S*S];
static uint64_t tnode[NS*NS];
static uint64_t firstn[NS*NS];
static uint64_t xout[(size_t)NS*NS*4];
static uint64_t tex[(size_t)NS*NS*4];
static uint64_t xtrig[(size_t)NS*NS*4];
static uint8_t trigside[S*S];
static uint32_t psame[S*S], popp[S*S];
static int stack[MAXD];
static uint64_t depthtime[4096];
static uint64_t stayhist[256];

int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage: antx RULE STEPS PIVOT OUT\n");return 1;}
  const char*rule=argv[1]; int n=strlen(rule);
  uint64_t N=(uint64_t)atof(argv[2]);
  int nR=0; for(int i=0;i<n;i++) if(rule[i]=='R') nR++;
  char pl=argv[3][0];
  if(pl=='a') pl=(2*nR>=n)?'R':'L';
  int P=(pl=='R')?1:3;
  int turn[64], openpar[64];
  for(int i=0;i<n;i++) turn[i]=(rule[i]=='R')?1:3;
  // parity of offset within cyclic run of the cross letter
  for(int i=0;i<n;i++){
    openpar[i]=0;
    if(turn[i]!=P){
      int k=0,j=i;
      while(k<n && turn[(j-1+n)%n]!=P){j=(j-1+n)%n;k++;}
      openpar[i]=k&1;
    }
  }
  static const int dx[4]={0,1,0,-1}, dy[4]={1,0,-1,0};
  int offx[4],offy[4];
  for(int h=0;h<4;h++){
    int p=(h+P)&3;
    offx[h]=(dx[p]-dx[h]+1)/2; offy[h]=(dy[p]-dy[h]+1)/2;
  }
  int x=S/2,y=S/2,h=0;
  int bx0=x,bx1=x,by0=y,by1=y;
  uint64_t nvis=0, step;
  uint64_t gsame=0,gopp=0;
  uint64_t ncross=0,pushes=0,pops=0,push_odd=0,pop_even=0,overflow=0;
  int depth=0,maxdepth=0; uint64_t staylen=0; uint64_t nhome=0;
  char fn[512];
  snprintf(fn,sizeof fn,"%s.ev",argv[4]); FILE*fev=fopen(fn,"w");
  int nev=0; uint64_t nextsample=10; int sub=0;
  static const double mult[10]={1.2589254,1.5848932,1.9952623,2.5118864,3.1622777,3.9810717,5.0118723,6.3095734,7.9432823,10.0};
  uint64_t decade=10;
  int stopped=0;
  for(step=0;step<N;step++){
    int idx=y*S+x;
    int c=col[idx];
    int node=(y+offy[h])*NS+x+offx[h];
    if(vis[idx]==0){
      nvis++;
      int ch=0;
      if(x<bx0){bx0=x;ch=1;} if(x>bx1){bx1=x;ch=1;}
      if(y<by0){by0=y;ch=1;} if(y>by1){by1=y;ch=1;}
      if(ch && nev<20000){fprintf(fev,"B %llu %d %d %d %d %llu %d\n",(unsigned long long)step,bx0-S/2,by0-S/2,bx1-S/2,by1-S/2,(unsigned long long)nvis,depth);nev++;}
      if(x<2||x>S-3||y<2||y>S-3){stopped=1;break;}
    }
    if(step==nextsample){
      fprintf(fev,"S %llu %d %d %d %d %llu %d\n",(unsigned long long)step,bx0-S/2,by0-S/2,bx1-S/2,by1-S/2,(unsigned long long)nvis,depth);
      nextsample=(uint64_t)(decade*mult[sub]+0.5); sub++; if(sub==10){sub=0;decade*=10;}
    }
    vis[idx]++;
    if(tnode[node]==0) firstn[node]=step+1;
    tnode[node]++;
    tex[(size_t)node*4+h]++;
    staylen++;
    int t=turn[c];
    if(t!=P){
      ncross++;
      xout[(size_t)node*4+h]++;
      if(openpar[c]==0){trigside[idx]=h; xtrig[(size_t)node*4+h]++;} else { if(trigside[idx]==h) {psame[idx]++;gsame++;} else {popp[idx]++;gopp++;} }
      stayhist[staylen>255?255:staylen]++;
      depthtime[depth>4095?4095:depth]+=staylen; staylen=0;
      if(depth>0 && stack[depth-1]==idx){depth--;pops++; if(openpar[c]==0)pop_even++; if(depth==0)nhome++;}
      else { if(depth<MAXD){stack[depth++]=idx;} else overflow++; pushes++; if(openpar[c]==1)push_odd++; if(depth>maxdepth)maxdepth=depth;}
    }
    c++; if(c==n)c=0; col[idx]=c;
    h=(h+t)&3;
    x+=dx[h]; y+=dy[h];
  }
  depthtime[depth>4095?4095:depth]+=staylen;
  fprintf(fev,"S %llu %d %d %d %d %llu %d\n",(unsigned long long)step,bx0-S/2,by0-S/2,bx1-S/2,by1-S/2,(unsigned long long)nvis,depth);
  fclose(fev);
  printf("{\"rule\":\"%s\",\"pivot\":\"%c\",\"steps\":%llu,\"stopped\":%d,\"bbox\":[%d,%d,%d,%d],\"visited\":%llu,"
         "\"ncross\":%llu,\"pushes\":%llu,\"pops\":%llu,\"push_odd\":%llu,\"pop_even\":%llu,\"maxdepth\":%d,\"enddepth\":%d,\"overflow\":%llu,\"nhome\":%llu,\"pair_same\":%llu,\"pair_opp\":%llu}\n",
         rule,pl,(unsigned long long)step,stopped,bx0-S/2,by0-S/2,bx1-S/2,by1-S/2,(unsigned long long)nvis,
         (unsigned long long)ncross,(unsigned long long)pushes,(unsigned long long)pops,(unsigned long long)push_odd,(unsigned long long)pop_even,maxdepth,depth,(unsigned long long)overflow,(unsigned long long)nhome,(unsigned long long)gsame,(unsigned long long)gopp);
  // dumps
  snprintf(fn,sizeof fn,"%s.cells",argv[4]); FILE*f=fopen(fn,"w");
  for(int yy=by0;yy<=by1;yy++)for(int xx=bx0;xx<=bx1;xx++){int i=yy*S+xx; if(vis[i]) fprintf(f,"%d %d %llu %d %u %u\n",xx-S/2,yy-S/2,(unsigned long long)vis[i],col[i],psame[i],popp[i]);}
  fclose(f);
  snprintf(fn,sizeof fn,"%s.nodes",argv[4]); f=fopen(fn,"w");
  // node (nx,ny) is the vertex at cell-coordinates (nx-1/2, ny-1/2); printed doubled: (2nx-1, 2ny-1)
  for(int yy=by0;yy<=by1+1;yy++)for(int xx=bx0;xx<=bx1+1;xx++){size_t i=(size_t)yy*NS+xx; if(tnode[i]){ fprintf(f,"%d %d %llu %llu %llu %llu %llu %llu",2*(xx-S/2)-1,2*(yy-S/2)-1,(unsigned long long)tnode[i],(unsigned long long)firstn[i],
     (unsigned long long)xout[i*4],(unsigned long long)xout[i*4+1],(unsigned long long)xout[i*4+2],(unsigned long long)xout[i*4+3]);
     for(int q=0;q<4;q++) fprintf(f," %llu",(unsigned long long)tex[i*4+q]); for(int q=0;q<4;q++) fprintf(f," %llu",(unsigned long long)xtrig[i*4+q]); fprintf(f,"\n");}}
  fclose(f);
  snprintf(fn,sizeof fn,"%s.hist",argv[4]); f=fopen(fn,"w");
  for(int i=0;i<4096;i++) if(depthtime[i]) fprintf(f,"D %d %llu\n",i,(unsigned long long)depthtime[i]);
  for(int i=0;i<256;i++) if(stayhist[i]) fprintf(f,"L %d %llu\n",i,(unsigned long long)stayhist[i]);
  fclose(f);
  return 0;
}
