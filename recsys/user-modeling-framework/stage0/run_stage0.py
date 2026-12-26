
"""阶段 0 正式运行：每次重复都重新生成训练集和测试集。用法：python run_stage0.py <起始编号> <重复次数> <so 路径> <结果目录>"""
import os, sys, time, numpy as np
os.environ.setdefault('OMP_NUM_THREADS','1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage0_core import *
from concurrent.futures import ThreadPoolExecutor
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
import stage0_core as C
NT, NV, NE = 12000, 4000, 20000; N = NT+NV+NE; T0 = NT+NV; SEEDS = 3
WEAK = dict(epochs=2, lr=1e-3)
def group(y, res):
    """res: [(名称, 测试集打分)]；返回名称、AUC、AUC 的协方差矩阵（测试集抽样误差，DeLong）。"""
    te = y[T0:].astype(bool); nm = [a for a,_ in res]; au, V = [], []
    for _,s in res: a,v = infl(te,s); au.append(a); V.append(v)
    V = np.asarray(V); cov = np.atleast_2d(np.cov(V[:,te]))/te.sum() + np.atleast_2d(np.cov(V[:,~te]))/(~te).sum()
    return np.array(nm), np.array(au), cov
def run(rep, out):
    ss = np.random.SeedSequence([20261226, rep]); rng = np.random.default_rng(ss); jobs = []; G = {}
    def add(g, arm, x, y, week, ex=(), **k):
        G.setdefault(g, dict(y=y, res=[]))
        for s in range(SEEDS): jobs.append((g, arm, s, x, y, week, ex, k))
    tab = []
    for w in ('A2','A1','B','C','D','E','F'):
        d = make('C' if w=='F' else w, N, rng); x, wk, y = d['x'], d['week'], d['y']
        if w=='F': x = order_shadow(x, wk, d['b'], rng)
        xs, xa = shuffle_within(x, wk, rng), shuffle_all(x, rng)
        add(w,'1',x,y,wk,tf=tfeat(d['t'])); add(w,'2',x,y,wk,ex=(xs[T0:],xa[T0:])); add(w,'3',xs,y,wk)
        if w in ('A2','B','C'): add(w,'4',xa,y,wk)
        if w in ('A2','D'): add(w,'3r',x,y,wk,ex=(xs[T0:],),reshuffle=1)
        tab.append((w, tab_feats(x,wk,d['t']), y))
        if w=='A2': add('A2w','2',x,y,wk,**WEAK); add('A2w','3',xs,y,wk,**WEAK)
        if w in ('A2','C'):
            xp, yp = plant_order(x,y,wk,rng); xps = shuffle_within(xp,wk,rng)
            if w=='C': add('C_plant','2',xp,yp,wk); add('C_plant','3',xps,yp,wk)
            else: add('A2w_plant','2',xp,yp,wk,**WEAK); add('A2w_plant','3',xps,yp,wk,**WEAK)
    for w in ('P1','P2'):
        d = make_h1(w, N, rng); x, wk, y, st = d['x'], d['week'], d['y'], d['st']; xp, yp = plant_rare(x,y,rng); s0 = drop(st,0)
        for g,k in ((w,{}),)+(((w+'w',WEAK),) if w=='P2' else ()):
            add(g,'s',x,y,wk,st=st,noseq=1); add(g,'sh',x,y,wk,st=st,**k); add(g,'d_s',x,y,wk,st=s0,noseq=1); add(g,'d_sh',x,y,wk,st=s0,**k)
            add(g+'_plant','s',xp,yp,wk,st=st,noseq=1); add(g+'_plant','sh',xp,yp,wk,st=st,**k)
    def do(j):
        g,arm,s,x,y,wk,ex,k = j; p,be,_ = gru(x,y,wk,NT,NV,1000*rep+s+1,extra=ex,**k); return g,arm,s,p
    def dot(j):
        w,F,y = j; m = HGB(max_iter=300,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=1,early_stopping=True,random_state=rep).fit(F[:NT],y[:NT],X_val=F[NT:T0],y_val=y[NT:T0])
        return w, m.decision_function(F[T0:])
    with ThreadPoolExecutor(2) as ex: R = list(ex.map(do, jobs)); Tb = dict(ex.map(dot, tab))
    for g,arm,s,p in R:
        r = G[g]['res']
        if arm=='3r': r.append((f'3r#{s}',p[1])); continue
        r.append((f'{arm}#{s}',p[0]))
        if arm=='2' and len(p)==3: r += [(f'2t3#{s}',p[1]),(f'2t4#{s}',p[2])]
        if arm=='1': r.append((f'15#{s}', p[0]+Tb[g].astype(np.float32)))
    for w,v in Tb.items(): G[w]['res'].append(('5#0',v))
    sv = {}
    for g,v in G.items(): nm,au,cov = group(v['y'],v['res']); sv[g+'|n'],sv[g+'|a'],sv[g+'|c'] = nm,au,cov.astype(np.float32); sv[g+'|pos'] = v['y'][T0:].sum()
    np.savez_compressed(os.path.join(out,f'rep_{rep:03d}.npz'), **sv); return len(jobs)
if __name__=='__main__':
    a, n, so, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]; os.makedirs(out, exist_ok=True); C.load(so)
    for rep in range(a, a+n):
        t = time.time(); k = run(rep, out); print(f'重复 {rep}：{k} 次训练，{time.time()-t:.0f} 秒', flush=True)
