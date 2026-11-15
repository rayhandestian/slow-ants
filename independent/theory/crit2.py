# general "out-and-back pairing" parse of a rule string
import numpy as np
def parse(rule):
    """For each choice of crossing letter X with an even number of occurrences per period, pair successive
    X's alternately (two ways).  I = pivot letters enclosed inside pairs (examined from the far side),
    O = pivot letters outside pairs.  s=(O+b/2)/(I+b/2).  Return best (s, X, O, I, b)."""
    n=len(rule); best=None
    for X in 'LR':
        pos=[i for i,ch in enumerate(rule) if ch==X]; b=len(pos)
        if b==0 or b==n or b%2: continue
        for off in (0,1):
            I=0
            for k in range(off,b+off,2):
                p,q=pos[k%b],pos[(k+1)%b]
                I+=((q-p)%n)-1
            O=n-b-I; s=(O+b/2)/(I+b/2)
            if best is None or s>best[0]: best=(s,X,O,I,b)
    return best
def kappa(s): return s+3/s
def lam(s):
    c=kappa(s)/4
    return c+np.sqrt(c*c-1) if c>1 else 1.0
if __name__=='__main__':
    import pickle
    from collections import Counter
    tab=pickle.load(open('cens.pkl','rb'))
    conf=Counter(); ex={}
    rows=[]
    for cls in tab:
        for rule,o,beta,d,a,b in tab[cls]:
            p=parse(rule)
            sb='none(odd counts)' if p is None else ('s>3' if p[0]>3+1e-9 else 's=3' if abs(p[0]-3)<1e-9 else 's<3')
            if o=='slow':
                R=d[30000000][0]
                ob='log-like(b<.14,R<=64)' if (beta<0.14 and R<=64) else ('pow~1/3(.22-.42)' if 0.22<=beta<=0.42 else 'intermediate/other')
            else: ob=o
            conf[(sb,ob)]+=1; ex.setdefault((sb,ob),[]).append(rule)
            rows.append((rule,p,o,beta,d))
    obs=sorted(set(k[1] for k in conf))
    print('%-18s'%'predicted\\observed',' '.join('%22s'%o for o in obs))
    for sb in ['s>3','s=3','s<3','none(odd counts)']:
        print('%-18s'%sb,' '.join('%22d'%conf[(sb,o)] for o in obs))
    for k in sorted(ex):
        if (k[0]=='s>3')!=(k[1].startswith('log')) and len(ex[k])<=40: print(k,ex[k])
    print('s=3 log-like:',ex.get(('s=3','log-like(b<.14,R<=64)')))
    print('s=3 pow:',ex.get(('s=3','pow~1/3(.22-.42)')))
    pickle.dump(rows,open('rows.pkl','wb'))
