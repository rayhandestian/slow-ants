// gws.c : STOCHASTIC gate walk. Each edge is either in H (half-open) or not.
// Facing an edge in H: cross, remove it from H. Facing an edge not in H: with probability t cross and add it
// to H, otherwise turn to the next edge at the same vertex.
// usage: gws GRAPH t STEPS OUT SEED     (output format as gw with n=1)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint64_t sx[2];
static inline uint64_t rnd(void){uint64_t s1=sx[0],s0=sx[1],r=s0+s1;sx[0]=s0;s1^=s1<<23;sx[1]=s1^s0^(s1>>17)^(s0>>26);return r;}
int main(int argc,char**argv){
  if(argc<6){fprintf(stderr,"usage\n");return 2;}
  FILE*f=fopen(argv[1],"rb"); if(!f){perror(argv[1]);return 1;}
  int32_t hdr[3]; if(fread(hdr,4,3,f)!=3) return 1;
  int nd=hdr[0], nv=hdr[1], home=hdr[2];
  int32_t*nxt=malloc(4*(size_t)nd),*opp=malloc(4*(size_t)nd),*vert=malloc(4*(size_t)nd),*flag=malloc(4*(size_t)nv);
  if(fread(nxt,4,nd,f)!=(size_t)nd||fread(opp,4,nd,f)!=(size_t)nd||fread(vert,4,nd,f)!=(size_t)nd||fread(flag,4,nv,f)!=(size_t)nv) return 1;
  fclose(f);
  double t=atof(argv[2]); uint64_t N=(uint64_t)atof(argv[3]);
  sx[0]=0x9E3779B97F4A7C15ULL^(uint64_t)atoll(argv[5]); sx[1]=0xD1B54A32D192ED03ULL; for(int i=0;i<20;i++) rnd();
  uint64_t thr=(uint64_t)(t*18446744073709551615.0);
  int32_t*stepC=malloc(4*(size_t)nd),*stepO=malloc(4*(size_t)nd),*eid=malloc(4*(size_t)nd);
  for(int d=0;d<nd;d++){stepC[d]=nxt[d];stepO[d]=nxt[opp[d]];eid[d]=d<opp[d]?d:opp[d];}
  uint8_t*H=calloc(nd,1); uint64_t*KP=calloc(nd,8);
  int d=home; int hit=0;
  for(uint64_t k=0;k<N;k++){
    int e=eid[d]; KP[d]++;
    if(H[e]){H[e]=0; d=stepO[d];}
    else if(rnd()<thr){H[e]=1; d=stepO[d]; if(flag[vert[d]]) hit++;}
    else d=stepC[d];
  }
  f=fopen(argv[4],"wb");
  int32_t nt=0; for(int i=0;i<nd;i++) if(KP[i]) nt++;
  int32_t h2[4]={1,nt,d,hit}; fwrite(h2,4,4,f);
  uint64_t z[16]; memset(z,0,sizeof z);
  for(int i=0;i<nd;i++){ if(!KP[i]) continue; int32_t id=i; fwrite(&id,4,1,f); fwrite(KP+i,8,1,f); fwrite(z,8,1,f); fwrite(z,8,16,f);}
  fwrite(H,1,nd,f); fclose(f);
  return 0;
}
