
"""阶段 1 分析：按用户聚类的误差 + 种子间波动，按写定的规则判定。"""
import numpy as np, pandas as pd
from arms import infl, auc
DELTA=.5
class Task:
    def __init__(s,path): s.f=dict(np.load(path)); s.g=np.unique(s.f['u'],return_inverse=True)[1]; s.G=s.g.max()+1; s.c={}
    def seeds(s,arm): return sorted(k for k in s.f if k.startswith(arm+'#'))
    def scores(s,arm):
        """'a+b' 表示两组打分（对数几率）相加的集成。"""
        P=[[s.f[k] for k in s.seeds(a)] for a in arm.split('+')]; m=max(map(len,P)); assert min(map(len,P))>0,arm; return [sum(p[i%len(p)] for p in P) for i in range(m)]
    def arm(s,arm,y='y'):
        if (arm,y) not in s.c:
            r=[infl(s.f[y],v) for v in s.scores(arm)]; s.c[arm,y]=(100*np.array([a for a,_ in r]),100*np.bincount(s.g,weights=np.mean([v for _,v in r],0),minlength=s.G))
        return s.c[arm,y]
    def auc(s,arm,y='y'): return s.arm(arm,y)[0].mean()
    def diff(s,a,b,y='y'):
        A,ia=s.arm(a,y); B_,ib=s.arm(b,y); d=A.mean()-B_.mean(); q=ia-ib; se=np.sqrt((q**2).sum()*s.G/(s.G-1)); sv=sum(x.var(ddof=1)/len(x) for x in (A,B_) if len(x)>1); return d,se,np.sqrt(se**2+sv)
def verdict(d,se): return ('有差异' if d>0 else '有差异(反向)') if abs(d)>1.96*se and abs(d)>=DELTA else ('等效' if abs(d)+1.645*se<DELTA else '未定')
def boot(t,a,b,y='y',B=300,seed=0):
    r=np.random.default_rng(seed); o=np.argsort(t.g,kind='stable'); st=np.searchsorted(t.g[o],np.arange(t.G+1)); sa,sb=t.scores(a),t.scores(b); Y=t.f[y]; out=[]
    for _ in range(B):
        k=r.integers(0,t.G,t.G); i=np.concatenate([o[st[j]:st[j+1]] for j in k]); out.append(100*(np.mean([auc(Y[i],v[i]) for v in sa])-np.mean([auc(Y[i],v[i]) for v in sb])))
    return np.std(out,ddof=1)
