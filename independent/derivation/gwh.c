// gwh.c : gate walk with half-open bookkeeping (patterns with exactly two OPEN letters).
// usage: gwh GRAPH PATTERN STEPS OUT
// A gate is "half-open" (in H) when it has been crossed at the first OPEN letter and not yet at the second.
// For each vertex we histogram its sojourns (maximal runs of knocks between an entry and the next exit) by
//   entry type (0 = entered by a first-open crossing, 1 = by a second-open crossing),
//   hb = number of half-open gates at the vertex other than the entry edge at entry time (capped at 3),
//   length (1..8, capped), exit type (0 first-open, 1 second-open).
// Also per dart: K_c (knocks by phase), SM_c (same-side-as-previous-knock by phase).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage\n");return 2;}
  FILE*f=fopen(argv[1],"rb"); if(!f){perror(argv[1]);return 1;}
  int32_t hdr[3]; if(fread(hdr,4,3,f)!=3) return 1;
  int nd=hdr[0], nv=hdr[1], home=hdr[2];
  int32_t*nxt=malloc(4*(size_t)nd),*opp=malloc(4*(size_t)nd),*vert=malloc(4*(size_t)nd),*flag=malloc(4*(size_t)nv);
  if(fread(nxt,4,nd,f)!=(size_t)nd||fread(opp,4,nd,f)!=(size_t)nd||fread(vert,4,nd,f)!=(size_t)nd||fread(flag,4,nv,f)!=(size_t)nv) return 1;
  fclose(f);
  const char*pat=argv[2]; int n=strlen(pat); int isopen[64]; int o1=-1,o2=-1;
  for(int i=0;i<n;i++){isopen[i]=(pat[i]=='O'||pat[i]=='L'); if(isopen[i]){ if(o1<0)o1=i; else if(o2<0)o2=i; else {fprintf(stderr,"need exactly two opens\n");return 2;}}}
  uint64_t N=(uint64_t)atof(argv[3]);
  int32_t*stepC=malloc(4*(size_t)nd),*stepO=malloc(4*(size_t)nd),*eid=malloc(4*(size_t)nd);
  for(int d=0;d<nd;d++){stepC[d]=nxt[d];stepO[d]=nxt[opp[d]];eid[d]=d<opp[d]?d:opp[d];}
  uint8_t*cnt=calloc(nd,1); int32_t*last=malloc(4*(size_t)nd); memset(last,0xff,4*(size_t)nd);
  uint64_t*KP=calloc((size_t)nd*n,8),*SM=calloc((size_t)nd*n,8);
  uint32_t*HS=calloc((size_t)nv*128,4); int8_t*h=calloc(nv,1);
  int d=home; uint64_t t; int etype=1, hb=0, len=0;  // initial sojourn at home: treat as entry type 1, hb 0
  for(t=0;t<N;t++){
    int e=eid[d]; int c=cnt[e];
    KP[(size_t)d*n+c]++;
    SM[(size_t)d*n+c]+=(last[e]==d); last[e]=d;
    cnt[e]=(uint8_t)(c+1==n?0:c+1);
    len++;
    if(isopen[c]){
      int v=vert[d], w=vert[opp[d]];
      int xt=(c==o2);
      int L=len>8?8:len;
      HS[(size_t)v*128+((etype*4+hb)*8+(L-1))*2+xt]++;
      if(!xt){ hb=h[w]>3?3:h[w]; h[v]++; h[w]++; etype=0; }
      else { h[v]--; h[w]--; hb=h[w]>3?3:h[w]; etype=1; }
      len=0;
      d=stepO[d];
    } else d=stepC[d];
  }
  f=fopen(argv[4],"wb"); if(!f){perror(argv[4]);return 1;}
  int32_t h2[4]={n,nv,o1,o2}; fwrite(h2,4,4,f);
  fwrite(KP,8,(size_t)nd*n,f); fwrite(SM,8,(size_t)nd*n,f); fwrite(HS,4,(size_t)nv*128,f); fwrite(h,1,nv,f);
  fclose(f);
  return 0;
}
