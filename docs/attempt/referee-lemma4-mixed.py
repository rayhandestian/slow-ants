R="RRRRLL";g={};x=y=h=0;t=0;best=None;mix=n=0;loop=0
d=lambda x,y:max(-x if x<=0 else x-1,-y)
while t<200000:
    a=[];loop+=1
    while 1:
        k=g.get((x,y),0);u=1 if R[k]=="R" else -1
        if y<=0:a.append((x,y,u))
        g[x,y]=(k+1)%6;h=(h+u)%4;x+=(0,1,0,-1)[h];y+=(-1,0,1,0)[h];t+=1
        if (x,y,h)==(0,0,0):break
    for r in range(max(d(p,q) for p,q,_ in a)):
        run=[]
        for p in a+[(0,0,0)]:
            if d(p[0],p[1])>r:run.append(p)
            elif run:
                n+=1
                if len({q[2] for q in run})>1:
                    mix+=1
                    if best is None or len(run)<len(best[2]):best=(loop,r,run)
                run=[]
print("RRRRLL 200000 steps: excursions",n,"with both left and right turns",mix);print("shortest: loop %d, r=%d, net %d:"%(best[0],best[1],sum(q[2] for q in best[2])),best[2])
