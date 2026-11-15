// census.c : plain generalised ant, many rules. usage: census S1 RTHRESH S2 < rules
// runs each rule to S1 steps; continues to S2 if Chebyshev radius at S1 <= RTHRESH.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define S 2048
static uint8_t g[S*S];
int main(int argc,char**argv){
  uint64_t S1=(uint64_t)atof(argv[1]); int RT=atoi(argv[2]); uint64_t S2=(uint64_t)atof(argv[3]);
  char rule[128];
  static const uint64_t cps[]={10000,30000,100000,300000,1000000,3000000,10000000,30000000,100000000,300000000,1000000000ULL,0};
  while(scanf("%127s",rule)==1){
    int n=strlen(rule); int turn[130],nxt[130];
    for(int i=0;i<n;i++){turn[i]=(rule[i]=='R')?1:3; nxt[i]=(i+1)%n;}
    turn[n]=turn[0]; nxt[n]=1%n;
    memset(g,n,sizeof g);
    int pos=(S/2)*S+S/2, h=0; static const int dpos[4]={S,1,-S,-1};
    int bx0=S/2,bx1=S/2,by0=S/2,by1=S/2; uint64_t step=0,nvis=0; int esc=0; int ci=0;
    uint64_t lim=S1;
    printf("%s",rule);
    while(1){
      uint64_t target=cps[ci]; if(target==0||target>lim) target=lim;
      for(;step<target;step++){
        int c=g[pos];
        if(c==n){
          int x=pos&(S-1),y=pos>>11; nvis++;
          if(x<bx0)bx0=x; if(x>bx1)bx1=x; if(y<by0)by0=y; if(y>by1)by1=y;
          if(x<2||x>S-3||y<2||y>S-3){esc=1;break;}
        }
        g[pos]=nxt[c]; h=(h+turn[c])&3; pos+=dpos[h];
      }
      int r=S/2-bx0; if(bx1-S/2>r)r=bx1-S/2; if(S/2-by0>r)r=S/2-by0; if(by1-S/2>r)r=by1-S/2;
      if(esc){printf(" ESC@%llu",(unsigned long long)step);break;}
      printf(" %llu:%d:%d:%d:%llu",(unsigned long long)step,r,bx1-bx0+1,by1-by0+1,(unsigned long long)nvis);
      if(step>=lim){ if(lim==S1 && S2>S1 && r<=RT){lim=S2;} else break; }
      if(cps[ci] && step>=cps[ci]) ci++;
    }
    printf("\n"); fflush(stdout);
  }
  return 0;
}
