
"""阶段 0：答案已知的模拟数据，以及 H2 / H1 检验流程。"""
import ctypes, os, numpy as np, time
from scipy.stats import rankdata, norm
L, K, WK = 40, 6, 8                     # 每人 40 个事件，6 类，8 周
MEAN_P = np.array([.27,.23,.20,.16,.13,.01])   # 第 6 类（编号 5）是稀少事件，例如投诉
_lib = None
def load(path):
    global _lib; _lib = ctypes.CDLL(str(path)); _lib.fit.restype = ctypes.c_int
def z(a): return (a-a.mean())/a.std()
def gen_events(n, rng, bursty):
    """各类事件在时间上可互换（bursty=False）；bursty=True 时同类事件在一周内扎堆，但每周的次数不变。"""
    p = rng.dirichlet(MEAN_P*12, n)
    x = (rng.random((n,L,1)) > np.cumsum(p,1)[:,None,:-1]).sum(2).astype(np.uint8)
    w = rng.dirichlet(np.full(WK,4.), n)
    week = np.sort((rng.random((n,L,1)) > np.cumsum(w,1)[:,None,:-1]).sum(2),1).astype(np.uint8)
    t = np.sort(7*(week + rng.random((n,L))),1)          # 天，预测时点为第 56 天
    if bursty:
        key = rng.random((n,WK,K))[np.arange(n)[:,None], week, x] + week*10 + 0.15*rng.random((n,L))
        x = np.take_along_axis(x, np.argsort(key,1), 1)
    return x, week, t
def shuffle_within(x, week, rng):
    return np.take_along_axis(x, np.argsort(week + rng.random(x.shape)*.999,1), 1)
def shuffle_all(x, rng):
    return np.take_along_axis(x, np.argsort(rng.random(x.shape),1), 1)
def counts(x, mask=None):
    return np.stack([((x==k) if mask is None else (x==k)&mask).sum(1) for k in range(K)],1).astype(float)
def base_logit(x):
    c = counts(x)
    return z(.55*z(c[:,0]) - .45*z(c[:,2]) + .35*z(c[:,3]) + .5*z((c[:,1]>=11).astype(float)) + .4*z(((c[:,0]>=10)&(c[:,2]<=7)).astype(float)))
def signal(world, x, week, t):
    if world.startswith('A'):                              # 细顺序：0→1 比 1→0 多多少
        return ((x[:,:-1]==0)&(x[:,1:]==1)).sum(1) - ((x[:,:-1]==1)&(x[:,1:]==0)).sum(1).astype(float)
    if world=='B':                                         # 远近：最近两周里 0 类事件占比偏高多少
        rec = week>=6; nr = rec.sum(1); f = (x==0).mean(1)
        return (((x==0)&rec).sum(1) - nr*f)
    if world=='E': return -np.log(56.05 - t[:,-1])         # 时间间隔：最近一次事件离现在多近
    if world=='P2': return (x==5).any(1).astype(float)     # 稀少事件是否出现过
    return np.zeros(len(x))
GAIN = {'A2':.42,'A1':.29,'B':.42,'C':0,'D':0,'E':.42,'P1':0,'P2':.42}
def make(world, n, rng):
    x, week, t = gen_events(n, rng, world=='D')
    b = base_logit(x); s = signal(world, x, week, t); s = z(s) if s.std()>0 else s
    logit = -1.55 + 1.0*b + GAIN[world]*s
    y = (rng.random(n) < 1/(1+np.exp(-logit))).astype(np.uint8)
    return dict(x=x, week=week, t=t, y=y, b=b, s=s, logit=logit)
def tfeat(t):
    gap = np.diff(t,axis=1,prepend=t[:,:1]); return np.stack([np.log1p(gap*24)/2.5-1, np.log(56.05-t)/1.5-1.5],2).astype(np.float32)
def ptr(a,ty): return None if a is None else a.ctypes.data_as(ctypes.POINTER(ty))
def gru(x, y, week, ntr, nva, seed, kx=8, tf=None, st=None, extra=(), reshuffle=0, noseq=0, H=16, M=16, E=8, epochs=8, lr=8e-3, wd=1e-4):
    n = len(x); nte = n-ntr-nva; ex = np.concatenate(extra).copy() if len(extra) else None
    out = np.empty((1+len(extra))*nte, np.float32); vl = np.empty(epochs, np.float32); x = np.ascontiguousarray(x); week = np.ascontiguousarray(week)
    if st is not None: st = np.ascontiguousarray(st, np.float32)
    be = _lib.fit(ntr,nva,nte,len(extra),L,kx,0 if st is None else st.shape[1],ptr(x,ctypes.c_uint8),ptr(tf,ctypes.c_float),ptr(st,ctypes.c_float),ptr(y,ctypes.c_uint8),ptr(week,ctypes.c_uint8),ptr(ex,ctypes.c_uint8),
        reshuffle,noseq,E,H,M,epochs,ctypes.c_double(lr),ctypes.c_double(wd),ctypes.c_uint64(seed),ptr(out,ctypes.c_float),ptr(vl,ctypes.c_float))
    return out.reshape(1+len(extra),nte), be, vl
def infl(y, s):
    """AUC 与每个样本的影响值（DeLong）。"""
    y = y.astype(bool); m, n = y.sum(), (~y).sum(); r = rankdata(s); v = np.empty(len(s))
    v[y] = (r[y]-rankdata(s[y]))/n; v[~y] = 1-(r[~y]-rankdata(s[~y]))/m
    return v[y].mean(), v
def auc(y,s): return infl(y,s)[0]
def se_from(y, d):
    y = y.astype(bool); return np.sqrt(d[y].var(ddof=1)/y.sum() + d[~y].var(ddof=1)/(~y).sum())
def tab_feats(x, week, t):
    f = [counts(x)] + [counts(x, week>=WK-k) for k in (1,2,4)]
    last = np.stack([np.where((x==k).any(1), 56-np.where(x==k,t,-1).max(1), 99) for k in range(K)],1)
    return np.concatenate(f+[last, (56-t[:,-1:])],1)

def levels(c):                                     # 每列按五分位分成 0–4 档
    q = np.quantile(c, [.2,.4,.6,.8], axis=0); return (c[:,None,:] > q[None]).sum(1).astype(float)
def make_h1(world, n, rng):
    """P1：标签只取决于状态（5 类事件总次数的档位）；P2：另外取决于稀少事件是否出现过，而状态里没有这一项。"""
    x, week, t = gen_events(n, rng, False); lt = levels(counts(x)[:,:5]); lr_ = levels(counts(x, week>=4)[:,:5])
    l = lt; b = z(.60*z(l[:,0]) - .5*z(l[:,2]) + CTRL_W*z(l[:,3]) + .5*z((l[:,1]>=4).astype(float)) + .4*z(((l[:,0]>=3)&(l[:,2]<=1)).astype(float)))
    s = z((x==5).any(1).astype(float)); logit = -1.55 + b + (.42*s if world!='P1' else 0)
    y = (rng.random(n) < 1/(1+np.exp(-logit))).astype(np.uint8); st = np.concatenate([lt,lr_],1); st = (st-st.mean(0))/st.std(0)
    return dict(x=x, week=week, t=t, y=y, st=st.astype(np.float32), logit=logit, b=b)
CTRL_W = .30
def drop(st, k): return np.delete(st, [k,k+5], 1)

def plant_rare(x, y, rng, q=.10, frac=.30):
    """植入对照（H1）：给随机 30% 的人在前半段历史里换入一个新标记事件（编号 6），并把其中 q 比例的负例改为正例。"""
    x = x.copy(); y = y.copy(); n = len(x); m = rng.random(n) < frac; pos = rng.integers(0, L//2, n)
    x[np.where(m)[0], pos[m]] = 6; y[m & (y==0) & (rng.random(n) < q)] = 1; return x, y
def plant_order(x, y, week, rng, q=.17, frac=.60):
    """植入对照（H2）：给随机 60% 的人在同一周内换入一对标记（编号 6、7），先后随机；6 在 7 之前的人，q 比例的负例改为正例。"""
    x = x.copy(); y = y.copy(); n = len(x); a = rng.integers(0, L-1, n); m = (rng.random(n) < frac) & (week[np.arange(n),a]==week[np.arange(n),a+1])
    first = rng.random(n) < .5; i = np.where(m)[0]; x[i,a[i]] = np.where(first[i],6,7); x[i,a[i]+1] = np.where(first[i],7,6)
    y[m & first & (y==0) & (rng.random(n) < q)] = 1; return x, y
def order_shadow(x, week, b, rng, k=4.0):
    """F：标签只取决于次数；但 b 越高的人，每周内的事件越常按类别升序出现，否则降序。顺序只是次数信号的影子。"""
    up = rng.random(len(x)) < 1/(1+np.exp(-k*b)); r = (x + 1.5*rng.random(x.shape))/8.0; r = np.where(up[:,None], r, .99-r)
    return np.take_along_axis(x, np.argsort(week + r,1), 1)
