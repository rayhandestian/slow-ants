// gw.c : gate walk on an arbitrary graph with cyclic orders (rotation system).
// usage: gw GRAPH PATTERN STEPS OUT
//   GRAPH  : binary int32 file: nd, nv, home_dart, then nxt[nd], opp[nd], vert[nd], flag[nv]
//            nxt[d] = next dart in the cyclic order at the same vertex, opp[d] = other end of the edge.
//   PATTERN: string over {C,O} (or R=C, L=O): gate is CLOSED/OPEN when its counter is c mod n.
// One step: dart d (vertex facing edge); c = counter of edge; counter++;
//   CLOSED -> d = nxt[d] ; OPEN -> d = nxt[opp[d]].
// Output (binary): n, ntouched, then for each touched dart: id, K_c (n x u64), SM_c (n x u64), RUN (16 x u64)
//   K_c  = knocks from this dart at phase c
//   SM_c = knocks from this dart at phase c for which the previous knock on the edge was from the same dart
//   RUN[k] = number of maximal runs of k consecutive OPEN knocks starting at this dart (k capped at 15)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage: gw GRAPH PATTERN STEPS OUT\n");return 2;}
  FILE*f=fopen(argv[1],"rb"); if(!f){perror(argv[1]);return 1;}
  int32_t hdr[3]; if(fread(hdr,4,3,f)!=3) return 1;
  int nd=hdr[0], nv=hdr[1], home=hdr[2];
  int32_t*nxt=malloc(4*(size_t)nd),*opp=malloc(4*(size_t)nd),*vert=malloc(4*(size_t)nd),*flag=malloc(4*(size_t)nv);
  if(fread(nxt,4,nd,f)!=(size_t)nd||fread(opp,4,nd,f)!=(size_t)nd||fread(vert,4,nd,f)!=(size_t)nd||fread(flag,4,nv,f)!=(size_t)nv) return 1;
  fclose(f);
  const char*pat=argv[2]; int n=strlen(pat); int isopen[64];
  for(int i=0;i<n;i++) isopen[i]=(pat[i]=='O'||pat[i]=='L');
  uint64_t N=(uint64_t)atof(argv[3]);
  int32_t*stepC=malloc(4*(size_t)nd),*stepO=malloc(4*(size_t)nd),*eid=malloc(4*(size_t)nd);
  for(int d=0;d<nd;d++){stepC[d]=nxt[d];stepO[d]=nxt[opp[d]];eid[d]=d<opp[d]?d:opp[d];}
  uint8_t*cnt=calloc(nd,1); int32_t*last=malloc(4*(size_t)nd); memset(last,0xff,4*(size_t)nd);
  uint64_t*KP=calloc((size_t)nd*n,8);
#ifdef INSTR
  uint64_t*SM=calloc((size_t)nd*n,8),*RUN=calloc((size_t)nd*16,8);
  int run=0,start=0;
#endif
  int d=home; uint64_t t; int hitflag=0;
  for(t=0;t<N;t++){
    int e=eid[d]; int c=cnt[e];
    KP[(size_t)d*n+c]++;
#ifdef INSTR
    SM[(size_t)d*n+c]+=(last[e]==d); last[e]=d;
#endif
    cnt[e]=(uint8_t)(c+1==n?0:c+1);
    if(isopen[c]){
#ifdef INSTR
      if(!run) start=d; run++;
#endif
      d=stepO[d];
      if(flag[vert[d]]) hitflag++;
    } else {
#ifdef INSTR
      if(run){RUN[(size_t)start*16+(run>15?15:run)]++;run=0;}
#endif
      d=stepC[d];
    }
  }
  f=fopen(argv[4],"wb"); if(!f){perror(argv[4]);return 1;}
  int32_t nt=0; for(int i=0;i<nd;i++){uint64_t s=0; for(int c=0;c<n;c++) s+=KP[(size_t)i*n+c]; if(s) nt++;}
  int32_t h2[4]={n,nt,d,hitflag}; fwrite(h2,4,4,f);
  uint64_t z[16]; memset(z,0,sizeof z);
  for(int i=0;i<nd;i++){uint64_t s=0; for(int c=0;c<n;c++) s+=KP[(size_t)i*n+c]; if(!s) continue;
    int32_t id=i; fwrite(&id,4,1,f); fwrite(KP+(size_t)i*n,8,n,f);
#ifdef INSTR
    fwrite(SM+(size_t)i*n,8,n,f); fwrite(RUN+(size_t)i*16,8,16,f);
#else
    fwrite(z,8,n,f); fwrite(z,8,16,f);
#endif
  }
  fwrite(cnt,1,nd,f);
  fclose(f);
  fprintf(stderr,"steps %llu touched darts %d flagged-hits %d\n",(unsigned long long)t,nt,hitflag);
  return 0;
}
