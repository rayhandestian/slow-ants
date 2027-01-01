/* own minimal ant; no repository code. usage: ant RULE STEPS | ant @random ARCS SEED */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 4001
#define O 2000
#define M 2000000
static unsigned char g[W][W]; static int stamp[W][W],sgn_[W][W];
static int X[M],Y[M],T[M],HD[M]; /* arc reads: cell, turn(+1 right), heading on entry (0 up,1 right,2 down,3 left) */
static int dx[]={0,1,0,-1},dy[]={-1,0,1,0};
static long hist[41],tab[5][5][41],bad,mism,nexc,sidetwice,third,lettermix,arcs,maxarc,noprev,thm;static int maxd;
static long A[O+2];
static int dist(int x,int y){int a=x<=0?-x:x-1,b=-y;return a>b?a:b;}
/* position on the boundary of Q: segment 0 line left,1 left side (upward),2 top (rightward),3 right side (downward),4 line right; linear coordinate */
static int seg,lin;
static void pos(int r,int ix,int iy,int ox,int oy,int line){
  int n=2*r+2,h=r+1;
  if(line){ if(ox<-r){seg=0;lin=ox+r;}else{seg=4;lin=2*h+n+ox;} return;}
  if(ox<ix){seg=1;lin=1-iy;} else if(ox>ix){seg=3;lin=1+h+n+(iy+r);} else {seg=2;lin=1+h+(ix+r);} (void)oy; }
static void arc(int n,long id){
  static int P[5]={0,1,0,-1,0}; int md=0; arcs++; if(n>maxarc)maxarc=n;
  static int D[M];
  for(int i=0;i<n;i++){D[i]=dist(X[i],Y[i]); if(D[i]>md)md=D[i];
    int a=X[i]+O,b=Y[i]+O; if(stamp[a][b]!=0&&abs(stamp[a][b])>=1&&sgn_[a][b]==(int)id){ 
       if(stamp[a][b]==3) third++; if(((stamp[a][b]>>4)&1)!=(T[i]>0)) lettermix++;
       if(stamp[a][b]&(1<<(6+HD[i]))) sidetwice++; stamp[a][b]|=1<<(6+HD[i]); stamp[a][b]++; if((stamp[a][b]&15)>2)third++; }
    else {sgn_[a][b]=(int)id; stamp[a][b]=1|((T[i]>0)<<4)|(1<<(6+HD[i]));}}
  if(md>maxd)maxd=md;
  for(int i=0;i<n;i++)for(int r=0;r<D[i];r++)A[r]++;
  for(int r=0;r<md;r++){int i=0; while(i<n){ if(D[i]<=r){i++;continue;}
     int j=i,s=0; while(j<n&&D[j]>r)s+=T[j++];
     nexc++; if(i==0||D[i-1]!=r){noprev++;}
     pos(r,X[i-1],Y[i-1],X[i],Y[i],0); int s0=seg,l0=lin;
     if(j<n)pos(r,X[j],Y[j],X[j-1],Y[j-1],0); else pos(r,0,0,X[j-1],Y[j-1],1);
     int s1=seg,l1=lin; if(l0==l1)mism++;
     int pred = l1<l0 ? -(2-(P[s0]-P[s1])) : 2-(P[s1]-P[s0]);
     if(pred!=s)mism++;
     if(s==0||abs(s)>4){ if(bad++<3){printf("COUNTEREXAMPLE arc %ld r %d turn %d:",id,r,s);for(int k=i;k<j;k++)printf(" (%d,%d)%c",X[k],Y[k],T[k]>0?'R':'L');puts("");}}
     int q=s<-20?-20:s>20?20:s; hist[q+20]++; tab[s0][s1][q+20]++; i=j; }}
}
static void rep(void){printf(" arcs %ld longest %ld farthest %d excursions %ld\n multiset:",arcs,maxarc,maxd,nexc);
 for(int i=0;i<41;i++)if(hist[i])printf(" %+d:%ld",i-20,hist[i]);
 printf("\n bad %ld, turning!=value predicted from its two ends (or ends equal) %ld, side crossed twice %ld, cell read>2 %ld, letter differs %ld, not preceded by edge read %ld\n by (start,end) segment [Lline,Lside,top,Rside,Rline]:\n",bad,mism,sidetwice,third,lettermix,noprev);
 char*nm[]={"Lline","Lside","top","Rside","Rline"};
 for(int a=0;a<5;a++)for(int b=0;b<5;b++){int f=0;for(int i=0;i<41;i++)if(tab[a][b][i]){if(!f++)printf("  %s->%s:",nm[a],nm[b]);printf(" %+d:%ld",i-20,tab[a][b][i]);}if(f)puts("");}}
int main(int c,char**v){
 if(v[1][0]=='@'){long N=atol(v[2]);srand48(atol(v[3]));long cut=0,id=0;static int lst[W][W];
  while(id<N){id++;int x=0,y=0,h=0,n=0,ok=1;while(y<=0){int a=x+O,b=y+O;if(lst[a][b]!=id){lst[a][b]=id;g[a][b]=drand48()<.5;}
    if(n>=20000||abs(x)>O-3||-y>O-3){ok=0;break;} X[n]=x;Y[n]=y;HD[n]=h;T[n]=g[a][b]?1:-1;h=(h+(g[a][b]?1:3))&3;n++;x+=dx[h];y+=dy[h];}
   if(ok)arc(n,id);else cut++;}
  printf("random letter boards, %ld arcs (%ld cut off at 20000 reads)\n",N,cut);rep();return 0;}
 char*R=v[1];int m=strlen(R);long S=atol(v[2]),t=0,id=0,badcross=0,badturn=0,viol=0;
 int s=0;double del=9;int pos_=1;for(int k=1;k<=m;k++){s+=R[k-1]=='R'?1:-1;if(s<=0)pos_=0;if((double)s/k<del)del=(double)s/k;}
 int x=0,y=0,h=0;double mr=0;long tot=0;
 while(t<S){int n=0,cross=0,tt=0;id++;
  do{int a=x+O,b=y+O,k=g[a][b],u=R[k]=='R';if(a<2||b<2||a>W-3||b>W-3){puts("edge");return 1;}
   if(y<=0){ if(cross)badcross++; X[n]=x;Y[n]=y;T[n]=u?1:-1;HD[n]=h;tt+=T[n];n++;}
   g[a][b]=(k+1)%m;h=(h+(u?1:3))&3;int oy=y;x+=dx[h];y+=dy[h];t++;if(oy==0&&y==1)cross++;
  }while(!(x==0&&y==0&&h==0)); /* heading up into (0,0) means across e0 */
  if(cross!=1)badcross++; if(tt!=(X[n-1]>0?2:-2))badturn++;
  arc(n,id);tot+=n; if(2*tot!=t)badcross++;
  if(pos_)for(int r=0;r<=maxd&&A[r];r++){double p=r?A[r-1]:tot;double q=A[r]/p;if(q>mr)mr=q;if(A[r]>4/(4+del)*p*(1+1e-12))viol++;}}
 printf("%s: %ld steps, loops bad %ld, arc turning != +-2 by side %ld",R,t,badcross,badturn);
 if(pos_)printf("; delta %.6f theta4 %.6f, largest A_r/A_(r-1) at any return %.6f, violations %ld",del,4/(4+del),mr,viol);puts("");rep();}
