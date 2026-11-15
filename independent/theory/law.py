import sys, json, numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as spl
D=[(0,1),(1,0),(0,-1),(-1,0)]
def cyc_runs(rule,letter):
    n=len(rule)
    if letter not in rule: return []
    if all(ch==letter for ch in rule): return [n]
    # rotate so that rule starts at a run boundary
    k=0
    while not (rule[k]==letter and rule[k-1]!=letter): k+=1
    r=rule[k:]+rule[:k]; runs=[]; cur=0
    for ch in r:
        if ch==letter: cur+=1
        else:
            if cur: runs.append(cur); cur=0
    if cur: runs.append(cur)
    return runs
def predict(a,b):
    kap=4*(a*a+a*b+b*b)/(b*(2*a+b)); c=kap/4
    lam=c+np.sqrt(max(c*c-1,0)); return kap,lam
_gcache={}
def green(kap,L=40):
    key=round(kap,6)
    if key in _gcache: return _gcache[key]
    n=2*L+1; idx=lambda p,q:(p+L)*n+(q+L)
    rows=[];cols=[];vals=[]
    for p in range(-L,L+1):
        for q in range(-L,L+1):
            i=idx(p,q); rows.append(i);cols.append(i);vals.append(kap)
            for dp,dq in((1,0),(-1,0),(0,1),(0,-1)):
                if abs(p+dp)<=L and abs(q+dq)<=L: rows.append(i);cols.append(idx(p+dp,q+dq));vals.append(-1.0)
    A=sp.csc_matrix((vals,(rows,cols)),shape=(n*n,n*n)); rhs=np.zeros(n*n); rhs[idx(0,0)]=1
    g=spl.spsolve(A,rhs).reshape(n,n)
    G={}
    for p in range(-L,L+1):
        for q in range(-L,L+1): G[(p+q,p-q)]=g[p+L,q+L]   # real-lattice node coords (i,j)=(p+q,p-q)
    _gcache[key]=G; return G
def analyse(rule,pre,verbose=False):
    n=len(rule); nR=rule.count('R'); piv='R' if 2*nR>=n else 'L'; cross='L' if piv=='R' else 'R'
    a=rule.count(piv); b=n-a
    nodes={}
    for line in open(pre+'.nodes'):
        v=[int(x) for x in line.split()]; nodes[(v[0],v[1])]=v[2:]
    home=min(nodes,key=lambda k:nodes[k][1])
    N={((x-home[0])//2,(y-home[1])//2):v for (x,y),v in nodes.items()}
    t=lambda p:N.get(p,[0])[0]
    js=json.loads(open(pre+'.json').read())
    kap,lam=predict(a,b)
    ks=[]
    for (i,j),v in N.items():
        if max(abs(i),abs(j))<3 or v[0]<2000: continue
        s=sum(t((i+di,j+dj)) for di in(-1,1) for dj in(-1,1)); ks.append(s/v[0])
    ks=np.array(ks)
    res=dict(rule=rule,piv=piv,a=a,b=b,runs_cross=cyc_runs(rule,cross),steps=js['steps'],bbox=js['bbox'],kap_pred=kap,lam_pred=lam,
             kap_med=float(np.median(ks)) if len(ks) else float('nan'),kap_q1=float(np.percentile(ks,25)) if len(ks) else 0,kap_q3=float(np.percentile(ks,75)) if len(ks) else 0,nk=len(ks),
             opp=js['pair_opp']/max(1,js['pair_opp']+js['pair_same']))
    # first arrival by direction (node rows)
    G=green(kap) if kap>4.0001 else None
    lam_dir={}; lamG_dir={}
    for name,(ax,sg) in dict(up=(1,1),down=(1,-1),right=(0,1),left=(0,-1)).items():
        T={}
        for (i,j),v in N.items():
            k=sg*(i,j)[ax]
            if k>0: T[k]=min(T.get(k,1e30),v[1])
        kk=sorted(T); 
        if len(kk)<6: continue
        kmax=kk[-1]; sel=[k for k in kk if k>=max(4,kmax//2)]
        sl=np.polyfit(sel,[np.log(T[k]) for k in sel],1)[0]; lam_dir[name]=float(np.exp(sl))
        if G:
            gk={k:max(G.get((i,k),0) if ax==1 else G.get((k,i),0) for i in range(-39,40)) for k in sel}
            lamG_dir[name]=float(np.exp(np.polyfit(sel,[-np.log(gk[k]) for k in sel],1)[0]))
        res['T_'+name]=T
    res['lam_dir']=lam_dir; res['lamG_dir']=lamG_dir
    # profile comparison
    if G:
        xs=[];ys=[]
        for (i,j),v in N.items():
            if v[0]>=200 and (i,j)!=(0,0) and (i,j) in G: xs.append(np.log(G[(i,j)]/G[(0,0)])); ys.append(np.log(v[0]/t((0,0))))
        if len(xs)>5:
            sl,ic=np.polyfit(xs,ys,1); res['prof_slope']=float(sl); res['prof_rms_dex']=float(np.std(np.array(ys)-(sl*np.array(xs)+ic))/np.log(10))
    return res
if __name__=='__main__':
    print('%-13s %2s %2s %-7s %6s %14s %5s | %5s %5s %5s %5s %5s | %5s | %5s %5s'%('rule','a','b','crossRn','k_pred','k_meas(q1-q3)','opp','lam_p','lam_G','up/dn','right','left','mean','slope','rms'))
    for ln in open(sys.argv[1]):
        rule=ln.split()[0]
        try: r=analyse(rule,'out/'+rule)
        except Exception as e: print(rule,'ERR',e); continue
        ld=r['lam_dir']; 
        if not ld: print('%-13s %2d %2d %-7s %6.3f  (escaped/too small) bbox %s steps %d'%(rule,r['a'],r['b'],r['runs_cross'],r['kap_pred'],r['bbox'],r['steps'])); continue
        ud=np.mean([ld.get('up',np.nan),ld.get('down',np.nan)]); mean=np.exp(np.mean([np.log(v) for v in ld.values()]))
        lg=np.mean(list(r['lamG_dir'].values())) if r['lamG_dir'] else float('nan')
        print('%-13s %2d %2d %-7s %6.3f %5.2f(%4.2f-%4.2f) %5.3f | %5.3f %5.3f %5.3f %5.3f %5.3f | %5.3f | %5.2f %5.2f'%(rule,r['a'],r['b'],str(r['runs_cross']),r['kap_pred'],r['kap_med'],r['kap_q1'],r['kap_q3'],r['opp'],r['lam_pred'],lg,ud,ld.get('right',0),ld.get('left',0),mean,r.get('prof_slope',0),r.get('prof_rms_dex',0)))
