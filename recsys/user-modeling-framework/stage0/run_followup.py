
"""阶段 0 补充实验。用法：python run_followup.py <so 路径> <结果目录>"""
import os, sys, time, numpy as np
os.environ.setdefault('OMP_NUM_THREADS','1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_core as C
from stage0_core import *
from run_stage0 import group, SEEDS
import run_stage0 as M
from concurrent.futures import ThreadPoolExecutor
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
NV, NE = 4000, 20000
def trans(x, week):
    """相邻事件的转移次数（同一周内），K×K 个特征。"""
    same = week[:,1:]==week[:,:-1]; code = x[:,:-1].astype(int)*K + x[:,1:]
    return np.stack([((code==c)&same).sum(1) for c in range(K*K)],1).astype(float)
def save(path, y, res, nt):
    M.T0 = nt+NV; nm,au,cov = group(y,res); np.savez_compressed(path, **{'g|n':nm,'g|a':au,'g|c':cov.astype(np.float32),'g|pos':y[nt+NV:].sum()})
def part1(rep, out):
    rng = np.random.default_rng(np.random.SeedSequence([777, rep])); nt=12000; N=nt+NV+NE; T0=nt+NV; jobs=[]
    for w in ('A2','A1','B','C','D','E','F'):
        d = make('C' if w=='F' else w, N, rng); x = order_shadow(d['x'],d['week'],d['b'],rng) if w=='F' else d['x']
        F = tab_feats(x,d['week'],d['t']); jobs.append((w,d['y'],F,np.concatenate([F,trans(x,d['week'])],1)))
    def do(j):
        w,y,F,F2 = j; r=[]
        for nm,Z in (('5#0',F),('5o#0',F2)):
            m = HGB(max_iter=300,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=1,early_stopping=True,random_state=rep).fit(Z[:nt],y[:nt],X_val=Z[nt:T0],y_val=y[nt:T0]); r.append((nm,m.decision_function(Z[T0:])))
        return w,y,r
    with ThreadPoolExecutor(2) as ex: R=list(ex.map(do,jobs))
    for w,y,r in R: save(f'{out}/p1_{w}_{rep:03d}.npz',y,r,nt)
def pair(x, xs, y, wk, nt, rep, path):
    js=[(a,s,z) for a,z in (('2',x),('3',xs)) for s in range(SEEDS)]
    with ThreadPoolExecutor(2) as ex: P=list(ex.map(lambda j: gru(j[2],y,wk,nt,NV,5000*rep+j[1]+1)[0][0], js))
    save(path,y,[(f'{a}#{s}',p) for (a,s,_),p in zip(js,P)],nt)
def part2(rep, nt, out):
    rng = np.random.default_rng(np.random.SeedSequence([888, rep, nt])); d = make('A1',nt+NV+NE,rng)
    pair(d['x'],shuffle_within(d['x'],d['week'],rng),d['y'],d['week'],nt,rep,f'{out}/p2_{nt}_{rep:03d}.npz')
def part3(rep, q, out):
    nt=12000; rng = np.random.default_rng(np.random.SeedSequence([999, rep, int(q*1000)])); d = make('C',nt+NV+NE,rng)
    xp,yp = plant_order(d['x'],d['y'],d['week'],rng,q=q); pair(xp,shuffle_within(xp,d['week'],rng),yp,d['week'],nt,rep,f'{out}/p3_{int(q*1000)}_{rep:03d}.npz')
if __name__=='__main__':
    so,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True); C.load(so); t=time.time()
    for r in range(30): part1(r,out)
    print('补充 1 完成',round(time.time()-t),'秒',flush=True)
    for q in (.06,.09,.13):
        for r in range(10): part3(r,q,out)
    print('补充 3 完成',round(time.time()-t),'秒',flush=True)
    for nt in (48000,96000):
        for r in range(10): part2(r,nt,out)
        print('补充 2',nt,'完成',round(time.time()-t),'秒',flush=True)
