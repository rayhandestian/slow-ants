import sys, numpy as np, crit2
def load(rule,pre=None):
    pre=pre or 'out/'+rule
    nodes={}
    for line in open(pre+'.nodes'):
        v=line.split(); nodes[(int(v[0]),int(v[1]))]=(int(v[2]),int(v[3]))
    home=min(nodes,key=lambda k:nodes[k][1])
    return {((x-home[0])//2,(y-home[1])//2):v[0] for (x,y),v in nodes.items()}
def sums(N,axis):
    S={}
    for p,t in N.items(): S[p[axis]]=S.get(p[axis],0)+t
    return S
def ratios(S,sign,minsum=3e4,start=1):
    out=[]; k=start
    while S.get(sign*(k+1),0)>=minsum:
        out.append((k,S[sign*k]/S[sign*(k+1)],S[sign*(k+1)])); k+=1
    return out
def summary(rule,pre=None,minsum=3e4):
    N=load(rule,pre); R=sums(N,1); C=sums(N,0)
    res={}
    for name,S,sg in (('rows+',R,1),('rows-',R,-1),('cols+ (right)',C,1),('cols- (left)',C,-1)):
        r=ratios(S,sg,minsum); res[name]=r
    return res
if __name__=='__main__':
    for rule in sys.argv[1:]:
        s=crit2.parse(rule)[0]; res=summary(rule)
        print(rule,'s=%.4f generic lam=%.5f even lam=%.5f'%(s,(s-1/s)/2,(1+np.sqrt(max((s-1)**2-3,0)))/2))
        for k,r in res.items(): print('   %-14s'%k,' '.join('%.4f'%x[1] for x in r))
